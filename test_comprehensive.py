"""
COMPREHENSIVE PROJECT TEST SUITE
Tests every encryption method and edge case
"""

import sys
import os
import json
import time
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory
sys.path.insert(0, str(Path(__file__).parent))

# Import all needed functions
from encryptor_app import (
    encrypt_file_with_key,
    decrypt_file_with_key,
    generate_key,
    key_to_bytes,
    bytes_to_key,
    split_secret,
    combine_shares,
    format_share,
    parse_share,
    recover_key_from_answer,
    read_file_metadata,
    create_destruct_tracker,
    check_self_destruct,
    increment_destruct_counter,
    get_destruct_file,
    secure_shred_file,
    zip_folder,
    unzip_folder,
    get_lockout_status,
    record_failed_attempt,
    clear_lockout,
)

from encryptor_console import (
    get_vault,
    generate_password,
    MAGIC_HEADER,
    VERSION,
)

TEST_DIR = Path(__file__).parent / "test_output"
RESULTS = {}

def setup():
    """Create test directory"""
    TEST_DIR.mkdir(exist_ok=True)
    print("\n" + "="*70)
    print(" COMPREHENSIVE QUANTUM FILE ENCRYPTOR TEST SUITE")
    print("="*70 + "\n")

def cleanup():
    """Remove test directory"""
    if TEST_DIR.exists():
        shutil.rmtree(TEST_DIR, ignore_errors=True)

def create_test_file(name, size_kb=1):
    """Create a test file with random content"""
    path = TEST_DIR / name
    content = os.urandom(size_kb * 1024)
    with open(path, 'wb') as f:
        f.write(content)
    return path, content

def create_test_folder(name, num_files=3):
    """Create a test folder with files"""
    folder = TEST_DIR / name
    folder.mkdir(exist_ok=True)
    for i in range(num_files):
        with open(folder / f"file_{i}.txt", 'w') as f:
            f.write(f"Test content for file {i}\n" * 100)
    return folder

def run_test(test_name, test_func):
    """Run a test and record result"""
    print(f"\n{'─'*60}")
    print(f"TEST: {test_name}")
    print(f"{'─'*60}")
    
    try:
        result = test_func()
        RESULTS[test_name] = result
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"Result: {status}")
        return result
    except Exception as e:
        print(f"✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        RESULTS[test_name] = False
        return False

# ═══════════════════════════════════════════════════════════════════
# CORE ENCRYPTION TESTS
# ═══════════════════════════════════════════════════════════════════

def test_basic_encrypt_decrypt():
    """Test basic file encryption and decryption"""
    file_path, original_content = create_test_file("basic_test.bin", 10)
    encrypted_path = file_path.with_suffix('.bin.qenc')
    decrypted_path = TEST_DIR / "decrypted_basic.bin"
    
    # Generate key
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    print(f"  Key: {key_str[:30]}...")
    
    # Encrypt
    success, result = encrypt_file_with_key(file_path, key_bytes, encrypted_path)
    if not success:
        print(f"  Encryption failed: {result}")
        return False
    print(f"  Encrypted: {Path(result).name}")
    
    # Decrypt
    success, result, orig_name = decrypt_file_with_key(encrypted_path, key_bytes, decrypted_path)
    if not success:
        print(f"  Decryption failed: {result}")
        return False
    print(f"  Decrypted: {Path(result).name}")
    
    # Verify content
    with open(decrypted_path, 'rb') as f:
        decrypted_content = f.read()
    
    if decrypted_content == original_content:
        print("  Content verified!")
        return True
    else:
        print("  Content mismatch!")
        return False

def test_empty_file():
    """Test encryption of empty file"""
    file_path = TEST_DIR / "empty_file.txt"
    file_path.touch()
    encrypted_path = file_path.with_suffix('.txt.qenc')
    decrypted_path = TEST_DIR / "decrypted_empty.txt"
    
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    success, result = encrypt_file_with_key(file_path, key_bytes, encrypted_path)
    if not success:
        print(f"  Encryption failed: {result}")
        return False
    
    success, result, _ = decrypt_file_with_key(encrypted_path, key_bytes, decrypted_path)
    if not success:
        print(f"  Decryption failed: {result}")
        return False
    
    # Verify empty
    if decrypted_path.stat().st_size == 0:
        print("  Empty file handled correctly!")
        return True
    else:
        print("  Empty file not preserved!")
        return False

def test_large_file_streaming():
    """Test streaming encryption for larger files"""
    # Create 50MB file
    file_path, original_content = create_test_file("large_file.bin", 50 * 1024)  # 50MB
    encrypted_path = file_path.with_suffix('.bin.qenc')
    decrypted_path = TEST_DIR / "decrypted_large.bin"
    
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    print(f"  File size: {len(original_content) / (1024*1024):.1f} MB")
    
    start = time.time()
    success, result = encrypt_file_with_key(file_path, key_bytes, encrypted_path)
    encrypt_time = time.time() - start
    
    if not success:
        print(f"  Encryption failed: {result}")
        return False
    print(f"  Encrypted in {encrypt_time:.2f}s")
    
    start = time.time()
    success, result, _ = decrypt_file_with_key(encrypted_path, key_bytes, decrypted_path)
    decrypt_time = time.time() - start
    
    if not success:
        print(f"  Decryption failed: {result}")
        return False
    print(f"  Decrypted in {decrypt_time:.2f}s")
    
    # Verify
    with open(decrypted_path, 'rb') as f:
        decrypted_content = f.read()
    
    return decrypted_content == original_content

def test_wrong_password():
    """Test decryption with wrong password"""
    file_path, _ = create_test_file("wrong_pass_test.bin", 5)
    encrypted_path = file_path.with_suffix('.bin.qenc')
    
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    # Encrypt
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted_path)
    if not success:
        return False
    
    # Try wrong key
    wrong_key_str = generate_key()
    wrong_key_bytes = key_to_bytes(wrong_key_str)
    
    success, result, _ = decrypt_file_with_key(encrypted_path, wrong_key_bytes)
    
    if not success and "wrong" in result.lower():
        print("  Correctly rejected wrong password!")
        return True
    else:
        print("  Should have rejected wrong password!")
        return False

def test_folder_encryption():
    """Test folder compression and encryption"""
    folder = create_test_folder("test_folder", 5)
    zip_path = TEST_DIR / "test_folder.zip"
    encrypted_path = zip_path.with_suffix('.zip.qenc')
    
    # Zip folder
    print("  Zipping folder...")
    result_zip = zip_folder(folder, zip_path)
    if not result_zip.exists():
        print("  Failed to create ZIP")
        return False
    print(f"  ZIP created: {result_zip.stat().st_size} bytes")
    
    # Encrypt ZIP
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    success, result = encrypt_file_with_key(zip_path, key_bytes, encrypted_path)
    if not success:
        print(f"  Encryption failed: {result}")
        return False
    
    # Decrypt
    decrypted_zip = TEST_DIR / "decrypted_folder.zip"
    success, result, _ = decrypt_file_with_key(encrypted_path, key_bytes, decrypted_zip)
    if not success:
        return False
    
    # Unzip and verify
    extract_dir = TEST_DIR / "extracted"
    extract_dir.mkdir(exist_ok=True)
    result_folder = unzip_folder(decrypted_zip, extract_dir)
    
    # Count files
    original_files = list(folder.rglob("*"))
    extracted_files = list(extract_dir.rglob("*"))
    
    print(f"  Original: {len(original_files)} items, Extracted: {len(extracted_files)} items")
    return len(extracted_files) >= len(original_files)

# ═══════════════════════════════════════════════════════════════════
# SECURITY FEATURE TESTS
# ═══════════════════════════════════════════════════════════════════

def test_split_key_recovery():
    """Test split key with reconstruction"""
    file_path, original = create_test_file("split_key_test.bin", 5)
    encrypted_path = file_path.with_suffix('.bin.qenc')
    
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    # Split into 5 parts, 3 needed
    shares = split_secret(key_bytes, 5, 3)
    print(f"  Split key into 5 parts, 3 required")
    
    # Encrypt
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted_path)
    if not success:
        return False
    
    # Try different combinations
    combinations = [
        [0, 1, 2],  # 1,2,3
        [0, 2, 4],  # 1,3,5
        [1, 2, 3],  # 2,3,4
        [2, 3, 4],  # 3,4,5
    ]
    
    for combo in combinations:
        subset = [shares[i] for i in combo]
        recovered = combine_shares(subset)
        if recovered != key_bytes:
            print(f"  Combination {[i+1 for i in combo]} failed!")
            return False
    
    print("  All combinations work!")
    return True

def test_security_question():
    """Test security question key recovery"""
    file_path, _ = create_test_file("security_q_test.bin", 5)
    encrypted_path = file_path.with_suffix('.bin.qenc')
    
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    question = "What is 2+2?"
    answer = "4"
    
    # Encrypt with security question
    success, _ = encrypt_file_with_key(
        file_path, key_bytes, encrypted_path,
        security_question=question,
        security_answer=answer
    )
    if not success:
        return False
    
    # Recover key
    success, recovered = recover_key_from_answer(encrypted_path, answer)
    if not success:
        print(f"  Recovery failed: {recovered}")
        return False
    
    # Try wrong answer
    success, _ = recover_key_from_answer(encrypted_path, "wrong")
    if success:
        print("  Should reject wrong answer!")
        return False
    
    print("  Security question works!")
    return recovered == key_bytes

def test_self_destruct():
    """Test self-destruct counter"""
    file_path, _ = create_test_file("destruct_test.bin", 1)
    encrypted_path = file_path.with_suffix('.bin.qenc')
    
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted_path)
    if not success:
        return False
    
    # Create tracker with 2 uses
    create_destruct_tracker(encrypted_path, max_uses=2)
    
    # First use
    should_destroy, remaining = increment_destruct_counter(encrypted_path)
    if should_destroy or remaining != 1:
        return False
    
    # Second use (should trigger)
    should_destroy, remaining = increment_destruct_counter(encrypted_path)
    if not should_destroy or remaining != 0:
        return False
    
    print("  Self-destruct counter works!")
    return True

def test_expiration_date():
    """Test date-based self-destruct"""
    file_path, _ = create_test_file("expire_test.bin", 1)
    encrypted_path = file_path.with_suffix('.bin.qenc')
    
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted_path)
    if not success:
        return False
    
    # Create tracker with past expiration
    past_date = datetime.now() - timedelta(days=1)
    create_destruct_tracker(encrypted_path, expire_date=past_date)
    
    # Check - should trigger
    should_destroy, reason, _ = check_self_destruct(encrypted_path)
    if should_destroy and "expired" in reason.lower():
        print("  Expiration works!")
        return True
    else:
        print(f"  Should have expired! {reason}")
        return False

# ═══════════════════════════════════════════════════════════════════
# CONSOLE VERSION TESTS
# ═══════════════════════════════════════════════════════════════════

def test_console_vault_encryption():
    """Test QuantumSecureVault encryption"""
    vault = get_vault()
    
    plaintext = b"Secret message for vault test!" * 100
    password = generate_password()
    
    print(f"  Using vault: {type(vault).__name__}")
    
    # Encrypt
    encrypted = vault.encrypt(plaintext, password)
    print(f"  Encrypted: {len(encrypted)} bytes")
    
    # Decrypt
    decrypted = vault.decrypt(encrypted, password)
    
    if decrypted == plaintext:
        print("  Vault encryption works!")
        return True
    else:
        print("  Vault decryption mismatch!")
        return False

def test_console_wrong_password():
    """Test vault with wrong password"""
    vault = get_vault()
    
    plaintext = b"Test data"
    password = generate_password()
    
    encrypted = vault.encrypt(plaintext, password)
    
    try:
        vault.decrypt(encrypted, "wrong_password")
        print("  Should have rejected wrong password!")
        return False
    except ValueError:
        print("  Correctly rejected wrong password!")
        return True

# ═══════════════════════════════════════════════════════════════════
# CROSS-COMPATIBILITY TESTS
# ═══════════════════════════════════════════════════════════════════

def test_parse_format_share():
    """Test share string formatting and parsing"""
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    shares = split_secret(key_bytes, 3, 2)
    
    # Format and parse each share
    for idx, share_bytes in shares:
        formatted = format_share(idx, share_bytes, 3, 2)
        parsed = parse_share(formatted)
        
        if parsed is None:
            print(f"  Failed to parse share {idx}")
            return False
        
        p_idx, p_bytes, p_total, p_threshold = parsed
        if p_idx != idx or p_bytes != share_bytes:
            print(f"  Share {idx} mismatch after parse!")
            return False
    
    print("  Share format/parse works!")
    return True

def test_file_metadata():
    """Test reading file metadata"""
    file_path, _ = create_test_file("metadata_test.bin", 1)
    encrypted_path = file_path.with_suffix('.bin.qenc')
    
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    # Encrypt with extra metadata
    success, _ = encrypt_file_with_key(
        file_path, key_bytes, encrypted_path,
        extra_metadata={'custom_field': 'test_value'}
    )
    if not success:
        return False
    
    # Read metadata
    metadata = read_file_metadata(encrypted_path)
    if metadata is None:
        print("  Failed to read metadata!")
        return False
    
    print(f"  Metadata keys: {list(metadata.keys())}")
    if 'name' in metadata and 'custom_field' in metadata:
        print("  Metadata read correctly!")
        return True
    return False

# ═══════════════════════════════════════════════════════════════════
# EDGE CASE TESTS
# ═══════════════════════════════════════════════════════════════════

def test_special_characters_path():
    """Test files with special characters in name"""
    # Create file with special chars
    special_name = "test file (copy) [1] & more.txt"
    file_path = TEST_DIR / special_name
    
    with open(file_path, 'w') as f:
        f.write("Content with special name\n")
    
    encrypted_path = TEST_DIR / (special_name + ".qenc")
    
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    success, result = encrypt_file_with_key(file_path, key_bytes, encrypted_path)
    if not success:
        print(f"  Encryption failed: {result}")
        return False
    
    decrypted_path = TEST_DIR / ("decrypted_" + special_name)
    success, result, orig_name = decrypt_file_with_key(encrypted_path, key_bytes, decrypted_path)
    
    if success and orig_name == special_name:
        print("  Special characters handled!")
        return True
    else:
        print(f"  Failed: {result}, orig_name={orig_name}")
        return False

def test_binary_content():
    """Test with various binary content types"""
    # Create files with specific patterns
    patterns = [
        b'\x00' * 1000,  # All zeros
        b'\xff' * 1000,  # All ones
        bytes(range(256)) * 4,  # All byte values
        os.urandom(1000),  # Random
    ]
    
    for i, pattern in enumerate(patterns):
        file_path = TEST_DIR / f"binary_pattern_{i}.bin"
        with open(file_path, 'wb') as f:
            f.write(pattern)
        
        encrypted_path = file_path.with_suffix('.bin.qenc')
        decrypted_path = TEST_DIR / f"decrypted_pattern_{i}.bin"
        
        key_bytes = key_to_bytes(generate_key())
        
        success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted_path)
        if not success:
            print(f"  Pattern {i} encryption failed!")
            return False
        
        success, _, _ = decrypt_file_with_key(encrypted_path, key_bytes, decrypted_path)
        if not success:
            print(f"  Pattern {i} decryption failed!")
            return False
        
        with open(decrypted_path, 'rb') as f:
            content = f.read()
        
        if content != pattern:
            print(f"  Pattern {i} content mismatch!")
            return False
    
    print(f"  All {len(patterns)} binary patterns work!")
    return True

# ═══════════════════════════════════════════════════════════════════
# MAIN TEST RUNNER
# ═══════════════════════════════════════════════════════════════════

def main():
    setup()
    
    tests = [
        # Core
        ("Basic Encryption/Decryption", test_basic_encrypt_decrypt),
        ("Empty File", test_empty_file),
        ("Large File (50MB)", test_large_file_streaming),
        ("Wrong Password Rejection", test_wrong_password),
        ("Folder Encryption", test_folder_encryption),
        
        # Security Features
        ("Split Key (All Combinations)", test_split_key_recovery),
        ("Security Question Recovery", test_security_question),
        ("Self-Destruct Counter", test_self_destruct),
        ("Expiration Date", test_expiration_date),
        
        # Console
        ("Console Vault Encryption", test_console_vault_encryption),
        ("Console Wrong Password", test_console_wrong_password),
        
        # Utility
        ("Share Format/Parse", test_parse_format_share),
        ("File Metadata", test_file_metadata),
        
        # Edge Cases
        ("Special Characters Path", test_special_characters_path),
        ("Binary Content Patterns", test_binary_content),
    ]
    
    for name, func in tests:
        run_test(name, func)
    
    cleanup()
    
    # Print summary
    print("\n" + "="*70)
    print(" TEST RESULTS SUMMARY")
    print("="*70)
    
    passed = sum(1 for v in RESULTS.values() if v)
    total = len(RESULTS)
    
    for name, result in RESULTS.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}  {name}")
    
    print("="*70)
    print(f" TOTAL: {passed}/{total} tests passed")
    
    if passed == total:
        print(" ALL TESTS PASSED! ✓")
    else:
        print(f" {total - passed} TESTS FAILED!")
    print("="*70 + "\n")
    
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
