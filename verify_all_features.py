"""
INDEPENDENT MANUAL VERIFICATION SCRIPT
Tests each feature of Quantum File Encryptor independently
NOT using any of the existing test files
"""

import sys
import os
import tempfile
import base64
import secrets
from pathlib import Path
from datetime import datetime, timedelta

# Fix UTF-8 encoding for Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, OSError):
        pass

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 70)
print(" INDEPENDENT MANUAL VERIFICATION")
print(" Testing all features without using existing test files")
print("=" * 70)
print()

# Track results
results = {}

def test_passed(name):
    results[name] = "PASS"
    print(f"  [PASS] {name}")

def test_failed(name, error):
    results[name] = f"FAIL: {error}"
    print(f"  [FAIL] {name}: {error}")

# =============================================================================
# TEST 1: Import all core modules
# =============================================================================
print("\n[1/8] TESTING IMPORTS...")

try:
    from secure_vault_quantum import QuantumSecureVault, SecureVault
    test_passed("Import QuantumSecureVault")
except ImportError as e:
    test_failed("Import QuantumSecureVault", str(e))

try:
    from encryptor_app import (
        split_secret, combine_shares, format_share, parse_share,
        create_destruct_tracker, check_self_destruct, increment_destruct_counter,
        get_lockout_status, record_failed_attempt, clear_lockout,
        encrypt_file_with_key, decrypt_file_with_key, generate_key
    )
    test_passed("Import encryptor_app functions")
except ImportError as e:
    test_failed("Import encryptor_app functions", str(e))

# =============================================================================
# TEST 2: Basic Encryption/Decryption with QuantumSecureVault
# =============================================================================
print("\n[2/8] TESTING BASIC ENCRYPTION...")

try:
    vault = QuantumSecureVault()
    original_data = b"This is a secret message for testing encryption!"
    password = "MySecretPassword123!"
    
    # Encrypt
    encrypted = vault.encrypt(original_data, password)
    if not encrypted or len(encrypted) < len(original_data):
        raise ValueError("Encryption returned invalid data")
    
    # Decrypt
    decrypted = vault.decrypt(encrypted, password)
    if decrypted != original_data:
        raise ValueError("Decrypted data doesn't match original")
    
    test_passed("Basic vault encryption/decryption")
except Exception as e:
    test_failed("Basic vault encryption/decryption", str(e))

# Test wrong password rejection
try:
    vault = QuantumSecureVault()
    data = b"Secret data"
    encrypted = vault.encrypt(data, "correct_password")
    
    try:
        vault.decrypt(encrypted, "wrong_password")
        test_failed("Wrong password rejection", "Should have raised error")
    except (ValueError, Exception):
        test_passed("Wrong password rejection")
except Exception as e:
    test_failed("Wrong password rejection", str(e))

# =============================================================================
# TEST 3: Split Key (Shamir's Secret Sharing)
# =============================================================================
print("\n[3/8] TESTING SPLIT KEY...")

try:
    # Create a 32-byte key
    secret_key = secrets.token_bytes(32)
    
    # Split into 5 parts, need 3 to reconstruct
    shares = split_secret(secret_key, num_shares=5, threshold=3)
    
    if len(shares) != 5:
        raise ValueError(f"Expected 5 shares, got {len(shares)}")
    
    # Test reconstruction with exactly 3 shares
    subset = shares[:3]
    reconstructed = combine_shares(subset)
    
    if reconstructed != secret_key:
        raise ValueError("Reconstructed key doesn't match original")
    
    test_passed("Split key generation (5 shares)")
    
    # Test with different 3-share combinations
    import itertools
    all_combos = list(itertools.combinations(shares, 3))
    all_work = True
    for combo in all_combos:
        r = combine_shares(list(combo))
        if r != secret_key:
            all_work = False
            break
    
    if all_work:
        test_passed(f"All {len(all_combos)} combinations work")
    else:
        test_failed("Some combinations fail", "Reconstruction error")
    
    # Test format_share and parse_share
    idx, share_bytes = shares[0]
    formatted = format_share(idx, share_bytes, 5, 3)
    parsed = parse_share(formatted)
    if parsed and parsed[0] == idx and parsed[1] == share_bytes:
        test_passed("Share formatting/parsing")
    else:
        test_failed("Share formatting/parsing", "Mismatch")
        
except Exception as e:
    test_failed("Split key", str(e))

# =============================================================================
# TEST 4: Self-Destruct Tracking
# =============================================================================
print("\n[4/8] TESTING SELF-DESTRUCT...")

try:
    # Create a temp file
    with tempfile.NamedTemporaryFile(suffix='.qenc', delete=False) as f:
        f.write(b"fake encrypted data")
        temp_file = Path(f.name)
    
    try:
        # Create destruct tracker with 3 uses
        create_destruct_tracker(temp_file, max_uses=3)
        
        # Check initial state
        should_destruct, reason, remaining = check_self_destruct(temp_file)
        if should_destruct:
            raise ValueError("Should not destruct initially")
        if remaining != 3:
            raise ValueError(f"Expected 3 remaining, got {remaining}")
        
        # Simulate 3 decryptions
        for i in range(3):
            should_destroy, r = increment_destruct_counter(temp_file)
            expected_remaining = 2 - i
            if i < 2:
                if should_destroy:
                    raise ValueError(f"Shouldn't destruct at use {i+1}")
            else:
                if not should_destroy:
                    raise ValueError("Should destruct at use 3")
        
        test_passed("Self-destruct counter")
        
    finally:
        # Cleanup
        temp_file.unlink(missing_ok=True)
        destruct_file = temp_file.with_suffix(temp_file.suffix + '.destruct')
        destruct_file.unlink(missing_ok=True)
        
except Exception as e:
    test_failed("Self-destruct", str(e))

# =============================================================================
# TEST 5: Expiration Date Tracking
# =============================================================================
print("\n[5/8] TESTING EXPIRATION DATE...")

try:
    with tempfile.NamedTemporaryFile(suffix='.qenc', delete=False) as f:
        f.write(b"fake encrypted data")
        temp_file = Path(f.name)
    
    try:
        # Create tracker with past expiration
        past_date = datetime.now() - timedelta(days=1)
        create_destruct_tracker(temp_file, expire_date=past_date)
        
        # Check - should be expired
        should_destruct, reason, remaining = check_self_destruct(temp_file)
        if not should_destruct:
            raise ValueError("Should be expired (past date)")
        if "Expired" not in str(reason):
            raise ValueError(f"Wrong reason: {reason}")
        
        test_passed("Expiration date (past)")
        
    finally:
        temp_file.unlink(missing_ok=True)
        destruct_file = temp_file.with_suffix(temp_file.suffix + '.destruct')
        destruct_file.unlink(missing_ok=True)
    
    # Test future date (should not be expired)
    with tempfile.NamedTemporaryFile(suffix='.qenc', delete=False) as f:
        f.write(b"fake encrypted data")
        temp_file = Path(f.name)
    
    try:
        future_date = datetime.now() + timedelta(days=30)
        create_destruct_tracker(temp_file, expire_date=future_date)
        
        should_destruct, reason, remaining = check_self_destruct(temp_file)
        if should_destruct:
            raise ValueError("Should NOT be expired (future date)")
        
        test_passed("Expiration date (future)")
        
    finally:
        temp_file.unlink(missing_ok=True)
        destruct_file = temp_file.with_suffix(temp_file.suffix + '.destruct')
        destruct_file.unlink(missing_ok=True)
        
except Exception as e:
    test_failed("Expiration date", str(e))

# =============================================================================
# TEST 6: Lockout System
# =============================================================================
print("\n[6/8] TESTING LOCKOUT SYSTEM...")

try:
    with tempfile.NamedTemporaryFile(suffix='.qenc', delete=False) as f:
        f.write(b"fake encrypted data")
        temp_file = Path(f.name)
    
    try:
        # Initial - should not be locked
        status = get_lockout_status(temp_file)
        if status['locked']:
            raise ValueError("Should not be locked initially")
        if status['failed_attempts'] != 0:
            raise ValueError("Failed attempts should be 0")
        
        # Record 2 failed attempts (should not lock yet)
        record_failed_attempt(temp_file)
        record_failed_attempt(temp_file)
        
        status = get_lockout_status(temp_file)
        if status['locked']:
            raise ValueError("Should not lock after 2 attempts")
        if status['failed_attempts'] != 2:
            raise ValueError(f"Expected 2 attempts, got {status['failed_attempts']}")
        
        # 3rd attempt should trigger lock
        record_failed_attempt(temp_file)
        status = get_lockout_status(temp_file)
        if not status['locked']:
            raise ValueError("Should be locked after 3 attempts")
        
        test_passed("Lockout after 3 failures")
        
        # Clear lockout
        clear_lockout(temp_file)
        status = get_lockout_status(temp_file)
        if status['locked']:
            raise ValueError("Should be unlocked after clear")
        
        test_passed("Lockout clear")
        
    finally:
        temp_file.unlink(missing_ok=True)
        lock_file = temp_file.with_suffix(temp_file.suffix + '.lock')
        lock_file.unlink(missing_ok=True)
        
except Exception as e:
    test_failed("Lockout system", str(e))

# =============================================================================
# TEST 7: File Encryption/Decryption (Streaming)
# =============================================================================
print("\n[7/8] TESTING FILE ENCRYPTION...")

try:
    # Create a test file
    test_content = b"This is test file content for encryption!" * 100
    
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
        f.write(test_content)
        input_file = Path(f.name)
    
    output_file = input_file.with_suffix('.txt.qenc')
    
    try:
        # Generate key
        key = secrets.token_bytes(32)
        
        # Encrypt
        success, result = encrypt_file_with_key(input_file, key, output_file)
        if not success:
            raise ValueError(f"Encryption failed: {result}")
        
        test_passed("File encryption")
        
        # Decrypt
        success, result, original_name = decrypt_file_with_key(output_file, key)
        if not success:
            raise ValueError(f"Decryption failed: {result}")
        
        # Verify content
        with open(result, 'rb') as f:
            decrypted_content = f.read()
        
        if decrypted_content != test_content:
            raise ValueError("Decrypted content doesn't match")
        
        test_passed("File decryption")
        
        # Cleanup decrypted file
        Path(result).unlink(missing_ok=True)
        
    finally:
        input_file.unlink(missing_ok=True)
        output_file.unlink(missing_ok=True)
        
except Exception as e:
    test_failed("File encryption", str(e))

# =============================================================================
# TEST 8: Console Module Imports (syntax check)
# =============================================================================
print("\n[8/8] TESTING CONSOLE MODULE...")

try:
    # Test that console module can be imported without errors
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "encryptor_console",
        Path(__file__).parent / "encryptor_console.py"
    )
    module = importlib.util.module_from_spec(spec)
    # Don't actually execute it (would show menu), just check it loads
    
    # Check key functions exist
    from encryptor_console import (
        select_expiration_date,
        print_header,
        print_menu,
        format_size,
        get_vault
    )
    test_passed("Console module imports")
    
    # Check SPLIT_KEY_AVAILABLE and ADVANCED_SECURITY_AVAILABLE flags
    from encryptor_console import SPLIT_KEY_AVAILABLE, ADVANCED_SECURITY_AVAILABLE
    if SPLIT_KEY_AVAILABLE:
        test_passed("Split key available in console")
    else:
        test_failed("Split key in console", "SPLIT_KEY_AVAILABLE is False")
    
    if ADVANCED_SECURITY_AVAILABLE:
        test_passed("Advanced security available in console")
    else:
        test_failed("Advanced security in console", "ADVANCED_SECURITY_AVAILABLE is False")
        
except Exception as e:
    test_failed("Console module", str(e))

# =============================================================================
# SUMMARY
# =============================================================================
print("\n" + "=" * 70)
print(" VERIFICATION SUMMARY")
print("=" * 70)

passed = sum(1 for v in results.values() if v == "PASS")
failed = sum(1 for v in results.values() if v != "PASS")

for name, result in results.items():
    if result == "PASS":
        print(f"  [OK] {name}")
    else:
        print(f"  [!!] {name}: {result}")

print()
print(f"  TOTAL: {passed}/{passed + failed} tests passed")
if failed == 0:
    print("  ** ALL INDEPENDENT TESTS PASSED! **")
else:
    print(f"  !! {failed} test(s) FAILED!")
print("=" * 70)
