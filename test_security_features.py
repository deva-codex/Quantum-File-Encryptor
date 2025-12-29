"""
Test script for Advanced Security Features
Tests: Split Key, Security Question Recovery, Self-Destruct
"""

import sys
import os
from pathlib import Path

# Add parent directory
sys.path.insert(0, str(Path(__file__).parent))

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
    get_destruct_file
)

TEST_DIR = Path(__file__).parent
TEST_FILE = TEST_DIR / "test_security_features.txt"
ENCRYPTED_FILE = TEST_DIR / "test_security_features.txt.qenc"

def setup():
    """Create test file"""
    print("\n" + "="*60)
    print(" ADVANCED SECURITY FEATURES TEST")
    print("="*60 + "\n")
    
    with open(TEST_FILE, 'w') as f:
        f.write("This is test content for encryption testing.\n")
        f.write("Secret data: 12345-ABCDE-67890\n")
    print(f"[+] Created test file: {TEST_FILE}")

def cleanup():
    """Remove test files"""
    for f in [TEST_FILE, ENCRYPTED_FILE, 
              ENCRYPTED_FILE.with_suffix('.qenc.lock'),
              ENCRYPTED_FILE.with_suffix('.qenc.destruct')]:
        if f.exists():
            try:
                f.unlink()
            except:
                pass

def test_basic_encryption():
    """Test 1: Basic encryption/decryption"""
    print("\n" + "-"*50)
    print("TEST 1: Basic Encryption/Decryption")
    print("-"*50)
    
    cleanup()
    setup()
    
    # Generate key
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    print(f"[+] Generated key: {key_str[:20]}...")
    
    # Encrypt
    success, result = encrypt_file_with_key(TEST_FILE, key_bytes, ENCRYPTED_FILE)
    if not success:
        print(f"[FAIL] Encryption failed: {result}")
        return False
    print(f"[+] Encrypted to: {result}")
    
    # Decrypt
    output_path = TEST_DIR / "decrypted_test.txt"
    success, result, name = decrypt_file_with_key(ENCRYPTED_FILE, key_bytes, output_path)
    if not success:
        print(f"[FAIL] Decryption failed: {result}")
        return False
    print(f"[+] Decrypted to: {result}")
    
    # Verify content
    with open(output_path, 'r') as f:
        content = f.read()
    if "Secret data: 12345-ABCDE-67890" in content:
        print("[PASS] Content matches!")
        output_path.unlink()
        return True
    else:
        print("[FAIL] Content mismatch!")
        return False

def test_split_key():
    """Test 2: Split Key (Shamir's Secret Sharing)"""
    print("\n" + "-"*50)
    print("TEST 2: Split Key (Shamir's Secret Sharing)")
    print("-"*50)
    
    cleanup()
    setup()
    
    # Generate key
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    print(f"[+] Generated key: {key_str[:20]}...")
    
    # Split key into 5 parts, 3 required
    num_shares = 5
    threshold = 3
    
    try:
        shares = split_secret(key_bytes, num_shares, threshold)
        print(f"[+] Split key into {num_shares} parts, {threshold} needed")
        
        # Show shares
        for idx, share in shares:
            share_str = format_share(idx, share, num_shares, threshold)
            print(f"    Part {idx}: {share_str[:40]}...")
    except Exception as e:
        print(f"[FAIL] Split key failed: {e}")
        return False
    
    # Encrypt with original key
    success, result = encrypt_file_with_key(
        TEST_FILE, key_bytes, ENCRYPTED_FILE,
        extra_metadata={'is_split': True}
    )
    if not success:
        print(f"[FAIL] Encryption failed: {result}")
        return False
    print(f"[+] Encrypted file")
    
    # Try to combine with 3 of 5 shares (indices 1, 3, 5)
    subset = [shares[0], shares[2], shares[4]]  # First, third, fifth
    print(f"[+] Using shares: {[s[0] for s in subset]}")
    
    try:
        recovered_key = combine_shares(subset)
        print(f"[+] Recovered key length: {len(recovered_key)} bytes")
        
        if recovered_key != key_bytes:
            print(f"[FAIL] Recovered key doesn't match original!")
            print(f"    Original: {key_bytes[:10]}...")
            print(f"    Recovered: {recovered_key[:10]}...")
            return False
        print(f"[+] Recovered key matches!")
    except Exception as e:
        print(f"[FAIL] Key recovery failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Decrypt with recovered key
    output_path = TEST_DIR / "decrypted_split_test.txt"
    success, result, name = decrypt_file_with_key(ENCRYPTED_FILE, recovered_key, output_path)
    if not success:
        print(f"[FAIL] Decryption with recovered key failed: {result}")
        return False
    print(f"[+] Decryption successful!")
    
    # Verify
    with open(output_path, 'r') as f:
        content = f.read()
    if "Secret data: 12345-ABCDE-67890" in content:
        print("[PASS] Split key encryption/decryption works!")
        output_path.unlink()
        return True
    else:
        print("[FAIL] Content mismatch!")
        return False

def test_security_question():
    """Test 3: Security Question Recovery"""
    print("\n" + "-"*50)
    print("TEST 3: Security Question Recovery")
    print("-"*50)
    
    cleanup()
    setup()
    
    # Generate key
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    print(f"[+] Generated key: {key_str[:20]}...")
    
    # Security question/answer
    question = "What is your pet's name?"
    answer = "fluffy"
    
    print(f"[+] Security question: {question}")
    print(f"[+] Security answer: {answer}")
    
    # Encrypt with security question
    success, result = encrypt_file_with_key(
        TEST_FILE, key_bytes, ENCRYPTED_FILE,
        security_question=question,
        security_answer=answer,
        extra_metadata={'has_recovery': True}
    )
    if not success:
        print(f"[FAIL] Encryption failed: {result}")
        return False
    print(f"[+] Encrypted with security question")
    
    # Check metadata
    metadata = read_file_metadata(ENCRYPTED_FILE)
    if metadata:
        print(f"[+] Metadata: has_recovery={metadata.get('has_recovery')}")
        if 'recovery' in metadata:
            print(f"[+] Recovery question stored: {metadata['recovery'].get('question', 'N/A')}")
    else:
        print("[WARN] Could not read metadata")
    
    # Try to recover key with correct answer
    print("\n[*] Testing key recovery with CORRECT answer...")
    success, recovered_key = recover_key_from_answer(ENCRYPTED_FILE, answer)
    if not success:
        print(f"[FAIL] Key recovery with correct answer failed: {recovered_key}")
        return False
    print(f"[+] Key recovered successfully!")
    
    if recovered_key != key_bytes:
        print(f"[FAIL] Recovered key doesn't match!")
        return False
    print(f"[+] Recovered key matches original!")
    
    # Try with wrong answer  
    print("\n[*] Testing key recovery with WRONG answer...")
    success, result = recover_key_from_answer(ENCRYPTED_FILE, "wronganswer")
    if success:
        print("[FAIL] Wrong answer should have failed!")
        return False
    print(f"[+] Correctly rejected wrong answer: {result}")
    
    # Decrypt with recovered key
    output_path = TEST_DIR / "decrypted_recovery_test.txt"
    success, result, name = decrypt_file_with_key(ENCRYPTED_FILE, recovered_key, output_path)
    if not success:
        print(f"[FAIL] Decryption failed: {result}")
        return False
    
    # Verify
    with open(output_path, 'r') as f:
        content = f.read()
    if "Secret data: 12345-ABCDE-67890" in content:
        print("[PASS] Security question recovery works!")
        output_path.unlink()
        return True
    else:
        print("[FAIL] Content mismatch!")
        return False

def test_self_destruct():
    """Test 4: Self-Destruct Feature"""
    print("\n" + "-"*50)
    print("TEST 4: Self-Destruct Feature")
    print("-"*50)
    
    cleanup()
    setup()
    
    # Generate key
    key_str = generate_key()
    key_bytes = key_to_bytes(key_str)
    
    # Encrypt
    success, result = encrypt_file_with_key(TEST_FILE, key_bytes, ENCRYPTED_FILE)
    if not success:
        print(f"[FAIL] Encryption failed: {result}")
        return False
    print(f"[+] Encrypted file")
    
    # Create self-destruct tracker (3 uses)
    max_uses = 3
    create_destruct_tracker(ENCRYPTED_FILE, max_uses=max_uses)
    print(f"[+] Created self-destruct tracker: {max_uses} uses")
    
    # Check initial state
    should_destruct, reason, remaining = check_self_destruct(ENCRYPTED_FILE)
    print(f"[+] Initial: should_destruct={should_destruct}, remaining={remaining}")
    
    if remaining != max_uses:
        print(f"[FAIL] Expected {max_uses} remaining, got {remaining}")
        return False
    
    # Simulate decryptions
    for i in range(max_uses):
        should_destroy, remaining_after = increment_destruct_counter(ENCRYPTED_FILE)
        print(f"[+] Decryption {i+1}: remaining={remaining_after}, should_destroy={should_destroy}")
        
        if i < max_uses - 1:
            if should_destroy:
                print(f"[FAIL] Should not destroy yet!")
                return False
        else:
            if not should_destroy:
                print(f"[FAIL] Should destroy on last use!")
                return False
    
    print("[PASS] Self-destruct counter works correctly!")
    return True

def main():
    """Run all tests"""
    results = {}
    
    try:
        results['Basic Encryption'] = test_basic_encryption()
    except Exception as e:
        print(f"[ERROR] Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        results['Basic Encryption'] = False
    
    try:
        results['Split Key'] = test_split_key()
    except Exception as e:
        print(f"[ERROR] Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        results['Split Key'] = False
    
    try:
        results['Security Question'] = test_security_question()
    except Exception as e:
        print(f"[ERROR] Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        results['Security Question'] = False
    
    try:
        results['Self-Destruct'] = test_self_destruct()
    except Exception as e:
        print(f"[ERROR] Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        results['Self-Destruct'] = False
    
    cleanup()
    
    # Summary
    print("\n" + "="*60)
    print(" TEST RESULTS SUMMARY")
    print("="*60)
    
    all_passed = True
    for test, passed in results.items():
        status = "PASS" if passed else "FAIL"
        symbol = "✓" if passed else "✗"
        print(f"  {symbol} {test}: {status}")
        if not passed:
            all_passed = False
    
    print("="*60)
    if all_passed:
        print(" ALL TESTS PASSED!")
    else:
        print(" SOME TESTS FAILED!")
    print("="*60 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
