"""Test Hybrid Encryption"""
import os, secrets
from pathlib import Path
from parallel_crypto import encrypt_hybrid, decrypt_hybrid, detect_hardware

# Show hardware
print("Hardware:", detect_hardware())

# Create test file
test_file = Path('hybrid_test.bin')
test_file.write_bytes(os.urandom(10 * 1024 * 1024))  # 10MB

# Generate key and salt
key = secrets.token_bytes(32)
salt = secrets.token_bytes(16)

# Encrypt
enc_path = Path('hybrid_test.enc')
result = encrypt_hybrid(test_file, enc_path, key, salt)
print(f"Encrypt: {result['speed_mbps']:.1f} MB/s, mode: {result['mode']}")
print(f"  GPU chunks: {result['gpu_chunks']}, CPU chunks: {result['cpu_chunks']}")

# Decrypt
dec_path = Path('hybrid_test_dec.bin')
result = decrypt_hybrid(enc_path, dec_path, key)
print(f"Decrypt: {result['speed_mbps']:.1f} MB/s")

# Verify
original = test_file.read_bytes()
decrypted = dec_path.read_bytes()
print(f"Verified: {original == decrypted}")

# Cleanup
test_file.unlink()
enc_path.unlink()
dec_path.unlink()
print("Test complete!")
