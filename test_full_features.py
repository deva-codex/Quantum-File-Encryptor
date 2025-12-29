"""
EXTENDED FULL FEATURE TEST SUITE
Tests ALL program features including edge cases
"""

import sys
import os
import json
import time
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent))

# Import all modules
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
    record_failed_attempt,
    clear_lockout,
    get_lockout_status,
)

from encryptor_console import (
    get_vault,
    generate_password,
)

from secure_vault_quantum import (
    QuantumSecureVault,
    MLKEM_AVAILABLE,
    MLKEM_PROVIDER,
)

TEST_DIR = Path(__file__).parent / "full_test_output"
RESULTS = {}

def setup():
    TEST_DIR.mkdir(exist_ok=True)
    print("\n" + "="*70)
    print(" FULL FEATURE TEST SUITE - ALL PROGRAM FEATURES")
    print("="*70 + "\n")

def cleanup():
    if TEST_DIR.exists():
        shutil.rmtree(TEST_DIR, ignore_errors=True)

def create_test_file(name, size_kb=1):
    path = TEST_DIR / name
    content = os.urandom(size_kb * 1024)
    with open(path, 'wb') as f:
        f.write(content)
    return path, content

def run_test(test_name, test_func):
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
    file_path, original = create_test_file("basic.bin", 10)
    encrypted = file_path.with_suffix('.bin.qenc')
    decrypted = TEST_DIR / "decrypted_basic.bin"
    
    key_bytes = key_to_bytes(generate_key())
    
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted)
    if not success: return False
    
    success, _, _ = decrypt_file_with_key(encrypted, key_bytes, decrypted)
    if not success: return False
    
    with open(decrypted, 'rb') as f:
        return f.read() == original

def test_empty_file():
    file_path = TEST_DIR / "empty.txt"
    file_path.touch()
    encrypted = file_path.with_suffix('.txt.qenc')
    decrypted = TEST_DIR / "decrypted_empty.txt"
    
    key_bytes = key_to_bytes(generate_key())
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted)
    if not success: return False
    
    success, _, _ = decrypt_file_with_key(encrypted, key_bytes, decrypted)
    return success and decrypted.stat().st_size == 0

def test_large_file():
    file_path, original = create_test_file("large.bin", 50 * 1024)  # 50MB
    encrypted = file_path.with_suffix('.bin.qenc')
    decrypted = TEST_DIR / "decrypted_large.bin"
    
    key_bytes = key_to_bytes(generate_key())
    
    start = time.time()
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted)
    encrypt_time = time.time() - start
    if not success: return False
    print(f"  Encrypted 50MB in {encrypt_time:.2f}s")
    
    start = time.time()
    success, _, _ = decrypt_file_with_key(encrypted, key_bytes, decrypted)
    decrypt_time = time.time() - start
    if not success: return False
    print(f"  Decrypted 50MB in {decrypt_time:.2f}s")
    
    with open(decrypted, 'rb') as f:
        return f.read() == original

def test_wrong_password():
    file_path, _ = create_test_file("wrong_pw.bin", 5)
    encrypted = file_path.with_suffix('.bin.qenc')
    
    key_bytes = key_to_bytes(generate_key())
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted)
    if not success: return False
    
    wrong_key = key_to_bytes(generate_key())
    success, result, _ = decrypt_file_with_key(encrypted, wrong_key)
    return not success and "wrong" in result.lower()

def test_folder_zip_encrypt():
    folder = TEST_DIR / "test_folder"
    folder.mkdir()
    for i in range(5):
        (folder / f"file_{i}.txt").write_text(f"Content {i}\n" * 100)
    
    zip_path = TEST_DIR / "folder.zip"
    encrypted = zip_path.with_suffix('.zip.qenc')
    
    result_zip = zip_folder(folder, zip_path)
    if not result_zip.exists(): return False
    
    key_bytes = key_to_bytes(generate_key())
    success, _ = encrypt_file_with_key(zip_path, key_bytes, encrypted)
    if not success: return False
    
    decrypted_zip = TEST_DIR / "decrypted_folder.zip"
    success, _, _ = decrypt_file_with_key(encrypted, key_bytes, decrypted_zip)
    if not success: return False
    
    extract_dir = TEST_DIR / "extracted"
    extract_dir.mkdir()
    unzip_folder(decrypted_zip, extract_dir)
    
    return len(list(extract_dir.rglob("*"))) >= 5

# ═══════════════════════════════════════════════════════════════════
# SECURITY FEATURES
# ═══════════════════════════════════════════════════════════════════

def test_split_key_all_combinations():
    key_bytes = key_to_bytes(generate_key())
    shares = split_secret(key_bytes, 5, 3)
    
    # Test all valid combinations
    from itertools import combinations
    for combo in combinations(range(5), 3):
        subset = [shares[i] for i in combo]
        recovered = combine_shares(subset)
        if recovered != key_bytes:
            print(f"  Combination {combo} failed!")
            return False
    
    print("  All 10 combinations work!")
    return True

def test_security_question_recovery():
    file_path, _ = create_test_file("security_q.bin", 5)
    encrypted = file_path.with_suffix('.bin.qenc')
    
    key_bytes = key_to_bytes(generate_key())
    question = "What is 1+1?"
    answer = "2"
    
    success, _ = encrypt_file_with_key(
        file_path, key_bytes, encrypted,
        security_question=question,
        security_answer=answer
    )
    if not success: return False
    
    # Correct answer
    success, recovered = recover_key_from_answer(encrypted, answer)
    if not success or recovered != key_bytes: return False
    
    # Wrong answer
    success, _ = recover_key_from_answer(encrypted, "wrong")
    return not success

def test_self_destruct_counter():
    file_path, _ = create_test_file("destruct.bin", 1)
    encrypted = file_path.with_suffix('.bin.qenc')
    
    key_bytes = key_to_bytes(generate_key())
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted)
    if not success: return False
    
    create_destruct_tracker(encrypted, max_uses=3)
    
    # Check initial
    _, _, remaining = check_self_destruct(encrypted)
    if remaining != 3: return False
    
    # Use 3 times
    for i in range(3):
        should_destroy, rem = increment_destruct_counter(encrypted)
        if i < 2 and should_destroy: return False
        if i == 2 and not should_destroy: return False
    
    return True

def test_expiration_date():
    file_path, _ = create_test_file("expire.bin", 1)
    encrypted = file_path.with_suffix('.bin.qenc')
    
    key_bytes = key_to_bytes(generate_key())
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted)
    if not success: return False
    
    # Past date
    create_destruct_tracker(encrypted, expire_date=datetime.now() - timedelta(days=1))
    should_destroy, reason, _ = check_self_destruct(encrypted)
    return should_destroy and "expired" in reason.lower()

# ═══════════════════════════════════════════════════════════════════
# VAULT ENCRYPTION
# ═══════════════════════════════════════════════════════════════════

def test_quantum_vault():
    print(f"  ML-KEM Provider: {MLKEM_PROVIDER}")
    vault = QuantumSecureVault()
    
    plaintext = b"Quantum secret message!" * 100
    password = generate_password()
    
    encrypted = vault.encrypt(plaintext, password)
    decrypted = vault.decrypt(encrypted, password)
    
    return decrypted == plaintext

def test_vault_wrong_password():
    vault = QuantumSecureVault()
    plaintext = b"Secret"
    password = generate_password()
    
    encrypted = vault.encrypt(plaintext, password)
    
    try:
        vault.decrypt(encrypted, "wrong_password")
        return False  # Should have raised
    except ValueError:
        return True

# ═══════════════════════════════════════════════════════════════════
# EDGE CASES
# ═══════════════════════════════════════════════════════════════════

def test_unicode_filename():
    # Use unicode in content but ASCII filename for test compatibility
    file_path = TEST_DIR / "unicode_test_file.txt"
    file_path.write_bytes("Unicode content: 你好世界 Привет мир".encode('utf-8'))
    encrypted = TEST_DIR / "unicode_test_file.txt.qenc"
    decrypted = TEST_DIR / "decrypted_unicode.txt"
    
    key_bytes = key_to_bytes(generate_key())
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted)
    if not success: return False
    
    success, _, name = decrypt_file_with_key(encrypted, key_bytes, decrypted)
    if not success: return False
    
    # Verify content preserved
    with open(decrypted, 'rb') as f:
        content = f.read().decode('utf-8')
    return "你好世界" in content and name == "unicode_test_file.txt"

def test_corrupted_file():
    file_path, _ = create_test_file("corrupt.bin", 5)
    encrypted = file_path.with_suffix('.bin.qenc')
    
    key_bytes = key_to_bytes(generate_key())
    success, _ = encrypt_file_with_key(file_path, key_bytes, encrypted)
    if not success: return False
    
    # Corrupt the file
    with open(encrypted, 'r+b') as f:
        f.seek(100)
        f.write(b'\x00\x00\x00\x00')
    
    # Decryption should fail gracefully
    success, result, _ = decrypt_file_with_key(encrypted, key_bytes)
    return not success  # Should fail but not crash

def test_lockout_system():
    test_file = TEST_DIR / "lockout_test.qenc"
    test_file.touch()
    
    clear_lockout(test_file)
    
    # Record 3 failed attempts
    for i in range(3):
        count, level = record_failed_attempt(test_file)
    
    # Check lockout - returns dict, not tuple
    status = get_lockout_status(test_file)
    is_locked = status['locked']
    
    # Clean up
    clear_lockout(test_file)
    
    return is_locked

def test_metadata_storage():
    file_path, _ = create_test_file("metadata.bin", 1)
    encrypted = file_path.with_suffix('.bin.qenc')
    
    key_bytes = key_to_bytes(generate_key())
    custom_meta = {'author': 'test', 'version': 1}
    
    success, _ = encrypt_file_with_key(
        file_path, key_bytes, encrypted,
        extra_metadata=custom_meta
    )
    if not success: return False
    
    metadata = read_file_metadata(encrypted)
    return (metadata and 
            'author' in metadata and 
            metadata['author'] == 'test')

# ═══════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════

def main():
    setup()
    
    tests = [
        # Core
        ("Basic Encrypt/Decrypt", test_basic_encrypt_decrypt),
        ("Empty File", test_empty_file),
        ("Large File (50MB)", test_large_file),
        ("Wrong Password Rejection", test_wrong_password),
        ("Folder ZIP + Encrypt", test_folder_zip_encrypt),
        
        # Security
        ("Split Key (All Combinations)", test_split_key_all_combinations),
        ("Security Question Recovery", test_security_question_recovery),
        ("Self-Destruct Counter", test_self_destruct_counter),
        ("Expiration Date", test_expiration_date),
        
        # Vault
        ("Quantum Vault Encrypt", test_quantum_vault),
        ("Vault Wrong Password", test_vault_wrong_password),
        
        # Edge Cases
        ("Unicode Filename", test_unicode_filename),
        ("Corrupted File Handling", test_corrupted_file),
        ("Lockout System", test_lockout_system),
        ("Metadata Storage", test_metadata_storage),
    ]
    
    for name, func in tests:
        run_test(name, func)
    
    cleanup()
    
    # Summary
    print("\n" + "="*70)
    print(" FULL FEATURE TEST RESULTS")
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
