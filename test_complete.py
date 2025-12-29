"""
COMPLETE PROJECT TEST - Tests ALL features with ALL options
"""

import sys
import os
import secrets
import time
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent))

print("="*70)
print(" COMPLETE PROJECT TEST - TESTING EVERY FEATURE")
print("="*70)

RESULTS = {}
TEST_DIR = Path(__file__).parent / "complete_test_output"
TEST_DIR.mkdir(exist_ok=True)

def test(name, func):
    print(f"\n{'─'*60}")
    print(f"TEST: {name}")
    print(f"{'─'*60}")
    try:
        result = func()
        RESULTS[name] = result
        print(f"Result: {'✓ PASS' if result else '✗ FAIL'}")
        return result
    except Exception as e:
        print(f"✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        RESULTS[name] = False
        return False

# Import all modules
from encryptor_app import (
    encrypt_file_with_key, decrypt_file_with_key,
    generate_key, key_to_bytes, bytes_to_key,
    split_secret, combine_shares, format_share, parse_share,
    recover_key_from_answer, read_file_metadata,
    create_destruct_tracker, check_self_destruct, increment_destruct_counter,
    zip_folder, unzip_folder, secure_shred_file,
    record_failed_attempt, clear_lockout, get_lockout_status
)

from parallel_crypto import (
    encrypt_parallel, decrypt_parallel,
    encrypt_hybrid, decrypt_hybrid,
    detect_hardware, HybridEncryptor
)

from mmap_crypto import encrypt_mmap, decrypt_mmap, MmapEncryptor

from secure_vault_quantum import QuantumSecureVault, MLKEM_PROVIDER

from encryptor_console import get_vault, generate_password

# ═══════════════════════════════════════════════════════════════
# CORE ENCRYPTION
# ═══════════════════════════════════════════════════════════════

def test_basic_encryption():
    f = TEST_DIR / "basic.bin"
    f.write_bytes(os.urandom(1024 * 100))  # 100KB
    enc = f.with_suffix('.enc')
    dec = TEST_DIR / "basic_dec.bin"
    
    key = key_to_bytes(generate_key())
    ok, _ = encrypt_file_with_key(f, key, enc)
    if not ok: return False
    
    ok, _, _ = decrypt_file_with_key(enc, key, dec)
    if not ok: return False
    
    return f.read_bytes() == dec.read_bytes()

def test_empty_file():
    f = TEST_DIR / "empty.txt"
    f.touch()
    enc = f.with_suffix('.enc')
    dec = TEST_DIR / "empty_dec.txt"
    
    key = key_to_bytes(generate_key())
    ok, _ = encrypt_file_with_key(f, key, enc)
    if not ok: return False
    
    ok, _, _ = decrypt_file_with_key(enc, key, dec)
    return ok and dec.stat().st_size == 0

def test_large_file():
    f = TEST_DIR / "large.bin"
    data = os.urandom(50 * 1024 * 1024)  # 50MB
    f.write_bytes(data)
    enc = f.with_suffix('.enc')
    dec = TEST_DIR / "large_dec.bin"
    
    key = key_to_bytes(generate_key())
    start = time.time()
    ok, _ = encrypt_file_with_key(f, key, enc)
    print(f"  Encrypt 50MB: {time.time()-start:.2f}s")
    if not ok: return False
    
    start = time.time()
    ok, _, _ = decrypt_file_with_key(enc, key, dec)
    print(f"  Decrypt 50MB: {time.time()-start:.2f}s")
    if not ok: return False
    
    return f.read_bytes() == dec.read_bytes()

def test_wrong_password():
    f = TEST_DIR / "wrong.bin"
    f.write_bytes(os.urandom(1000))
    enc = f.with_suffix('.enc')
    
    key = key_to_bytes(generate_key())
    ok, _ = encrypt_file_with_key(f, key, enc)
    if not ok: return False
    
    wrong_key = key_to_bytes(generate_key())
    ok, msg, _ = decrypt_file_with_key(enc, wrong_key)
    return not ok  # Should fail

# ═══════════════════════════════════════════════════════════════
# SECURITY FEATURES
# ═══════════════════════════════════════════════════════════════

def test_split_key():
    key = key_to_bytes(generate_key())
    shares = split_secret(key, 5, 3)
    print(f"  Generated {len(shares)} shares")
    
    from itertools import combinations
    for combo in combinations(range(5), 3):
        subset = [shares[i] for i in combo]
        recovered = combine_shares(subset)
        if recovered != key:
            print(f"  Combo {combo} failed!")
            return False
    print("  All 10 combinations work!")
    return True

def test_security_question():
    f = TEST_DIR / "secq.bin"
    f.write_bytes(os.urandom(1000))
    enc = f.with_suffix('.enc')
    
    key = key_to_bytes(generate_key())
    question = "Test question"
    answer = "test_answer"
    
    ok, _ = encrypt_file_with_key(f, key, enc, 
        security_question=question, security_answer=answer)
    if not ok: return False
    
    # Correct answer
    ok, recovered = recover_key_from_answer(enc, answer)
    if not ok or recovered != key: return False
    
    # Wrong answer
    ok, _ = recover_key_from_answer(enc, "wrong")
    return not ok

def test_self_destruct():
    f = TEST_DIR / "destruct.bin"
    f.write_bytes(os.urandom(1000))
    enc = f.with_suffix('.enc')
    
    key = key_to_bytes(generate_key())
    ok, _ = encrypt_file_with_key(f, key, enc)
    if not ok: return False
    
    create_destruct_tracker(enc, max_uses=3)
    
    for i in range(3):
        should_destroy, rem = increment_destruct_counter(enc)
        if i < 2 and should_destroy: return False
        if i == 2 and not should_destroy: return False
    
    return True

def test_expiration():
    f = TEST_DIR / "expire.bin"
    f.write_bytes(os.urandom(1000))
    enc = f.with_suffix('.enc')
    
    key = key_to_bytes(generate_key())
    ok, _ = encrypt_file_with_key(f, key, enc)
    if not ok: return False
    
    create_destruct_tracker(enc, expire_date=datetime.now() - timedelta(days=1))
    destroy, reason, _ = check_self_destruct(enc)
    return destroy and "expired" in reason.lower()

def test_lockout():
    f = TEST_DIR / "lockout.enc"
    f.touch()
    clear_lockout(f)
    
    for _ in range(3):
        record_failed_attempt(f)
    
    status = get_lockout_status(f)
    result = status['locked']
    clear_lockout(f)
    return result

# ═══════════════════════════════════════════════════════════════
# FOLDER ENCRYPTION
# ═══════════════════════════════════════════════════════════════

def test_folder_encryption():
    folder = TEST_DIR / "test_folder"
    folder.mkdir(exist_ok=True)
    for i in range(3):
        (folder / f"file_{i}.txt").write_text(f"Content {i}")
    
    zip_path = TEST_DIR / "folder.zip"
    enc = zip_path.with_suffix('.enc')
    
    zip_folder(folder, zip_path)
    
    key = key_to_bytes(generate_key())
    ok, _ = encrypt_file_with_key(zip_path, key, enc)
    if not ok: return False
    
    dec_zip = TEST_DIR / "dec_folder.zip"
    ok, _, _ = decrypt_file_with_key(enc, key, dec_zip)
    if not ok: return False
    
    extract = TEST_DIR / "extracted"
    extract.mkdir(exist_ok=True)
    unzip_folder(dec_zip, extract)
    
    return len(list(extract.rglob("*"))) >= 3

# ═══════════════════════════════════════════════════════════════
# PARALLEL ENCRYPTION
# ═══════════════════════════════════════════════════════════════

def test_parallel_encryption():
    f = TEST_DIR / "parallel.bin"
    f.write_bytes(os.urandom(10 * 1024 * 1024))  # 10MB
    enc = TEST_DIR / "parallel.penc"
    dec = TEST_DIR / "parallel_dec.bin"
    
    key = secrets.token_bytes(32)
    salt = secrets.token_bytes(16)
    
    result = encrypt_parallel(f, enc, key, salt)
    print(f"  Parallel encrypt: {result['speed_mbps']:.1f} MB/s")
    
    result = decrypt_parallel(enc, dec, key)
    print(f"  Parallel decrypt: {result['speed_mbps']:.1f} MB/s")
    
    return f.read_bytes() == dec.read_bytes()

def test_hybrid_encryption():
    hw = detect_hardware()
    print(f"  CPU cores: {hw['cpu_cores']}, GPU: {hw['gpu_available']}")
    
    f = TEST_DIR / "hybrid.bin"
    f.write_bytes(os.urandom(10 * 1024 * 1024))  # 10MB
    enc = TEST_DIR / "hybrid.henc"
    dec = TEST_DIR / "hybrid_dec.bin"
    
    key = secrets.token_bytes(32)
    salt = secrets.token_bytes(16)
    
    result = encrypt_hybrid(f, enc, key, salt)
    print(f"  Hybrid encrypt: {result['speed_mbps']:.1f} MB/s ({result['mode']})")
    
    result = decrypt_hybrid(enc, dec, key)
    print(f"  Hybrid decrypt: {result['speed_mbps']:.1f} MB/s")
    
    return f.read_bytes() == dec.read_bytes()

# ═══════════════════════════════════════════════════════════════
# MMAP ENCRYPTION
# ═══════════════════════════════════════════════════════════════

def test_mmap_encryption():
    f = TEST_DIR / "mmap.bin"
    f.write_bytes(os.urandom(5 * 1024 * 1024))  # 5MB
    enc = TEST_DIR / "mmap.menc"
    dec = TEST_DIR / "mmap_dec.bin"
    
    key = secrets.token_bytes(32)
    
    result = encrypt_mmap(f, enc, key)
    if not result['success']: return False
    print(f"  Mmap encrypt: {result['speed_mbps']:.1f} MB/s")
    
    result = decrypt_mmap(enc, dec, key)
    if not result['success']: return False
    print(f"  Mmap decrypt: {result['speed_mbps']:.1f} MB/s")
    
    return f.read_bytes() == dec.read_bytes()

# ═══════════════════════════════════════════════════════════════
# VAULT ENCRYPTION
# ═══════════════════════════════════════════════════════════════

def test_quantum_vault():
    print(f"  ML-KEM Provider: {MLKEM_PROVIDER}")
    vault = QuantumSecureVault()
    
    data = b"Quantum secure data!" * 100
    password = generate_password()
    
    encrypted = vault.encrypt(data, password)
    decrypted = vault.decrypt(encrypted, password)
    
    return decrypted == data

def test_vault_wrong_password():
    vault = QuantumSecureVault()
    data = b"Secret"
    password = generate_password()
    
    encrypted = vault.encrypt(data, password)
    
    try:
        vault.decrypt(encrypted, "wrong")
        return False
    except:
        return True

# ═══════════════════════════════════════════════════════════════
# METADATA
# ═══════════════════════════════════════════════════════════════

def test_metadata():
    f = TEST_DIR / "meta.bin"
    f.write_bytes(os.urandom(1000))
    enc = f.with_suffix('.enc')
    
    key = key_to_bytes(generate_key())
    ok, _ = encrypt_file_with_key(f, key, enc, 
        extra_metadata={'custom': 'value'})
    if not ok: return False
    
    meta = read_file_metadata(enc)
    return meta and 'custom' in meta and meta['custom'] == 'value'

# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

def main():
    tests = [
        # Core
        ("Basic Encryption", test_basic_encryption),
        ("Empty File", test_empty_file),
        ("Large File (50MB)", test_large_file),
        ("Wrong Password", test_wrong_password),
        
        # Security
        ("Split Key (Shamir)", test_split_key),
        ("Security Question", test_security_question),
        ("Self-Destruct", test_self_destruct),
        ("Expiration Date", test_expiration),
        ("Lockout System", test_lockout),
        
        # Folder
        ("Folder Encryption", test_folder_encryption),
        
        # Parallel
        ("Parallel Encryption", test_parallel_encryption),
        ("Hybrid CPU+GPU", test_hybrid_encryption),
        
        # Mmap
        ("Memory-Mapped I/O", test_mmap_encryption),
        
        # Vault
        ("Quantum Vault", test_quantum_vault),
        ("Vault Wrong Password", test_vault_wrong_password),
        
        # Metadata
        ("Custom Metadata", test_metadata),
    ]
    
    for name, func in tests:
        test(name, func)
    
    # Cleanup
    import shutil
    shutil.rmtree(TEST_DIR, ignore_errors=True)
    
    # Summary
    print("\n" + "="*70)
    print(" COMPLETE TEST RESULTS")
    print("="*70)
    
    passed = sum(1 for v in RESULTS.values() if v)
    total = len(RESULTS)
    
    for name, result in RESULTS.items():
        print(f"  {'✓ PASS' if result else '✗ FAIL'}  {name}")
    
    print("="*70)
    print(f" TOTAL: {passed}/{total} tests passed")
    
    if passed == total:
        print(" ALL TESTS PASSED! ✓")
    else:
        print(f" {total - passed} TESTS FAILED!")
    print("="*70)
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
