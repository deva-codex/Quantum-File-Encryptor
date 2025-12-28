"""
RECOVERY SCRIPT - Decrypt files encrypted with the old (buggy) console encoding

This script uses the OLD encoding method (password.encode('utf-8') on base64 key)
to decrypt files that were encrypted before the fix.

Usage:
    python recover_old_encryption.py <encrypted_file.qenc> <your_key>

After decryption, you can re-encrypt with the fixed version for compatibility.
"""

import sys
import os
import json
import struct
from pathlib import Path

# Add parent folder
sys.path.insert(0, str(Path(__file__).parent))

def decrypt_with_old_encoding(encrypted_file: Path, key_string: str, output_path: Path = None):
    """
    Decrypt using the OLD buggy encoding (UTF-8 of base64 string instead of decoded bytes)
    """
    try:
        from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
        from argon2.low_level import hash_secret_raw, Type
    except ImportError:
        print("Error: Required libraries not installed!")
        print("Run: pip install cryptography argon2-cffi")
        return False, "Missing libraries"
    
    # Constants (must match encryptor_app.py)
    STREAM_MAGIC = b"SVLS"
    SALT_SIZE = 16
    KEY_DERIVATION_TIME_COST = 3
    KEY_DERIVATION_MEMORY_COST = 65536
    KEY_DERIVATION_PARALLELISM = 4
    DERIVED_KEY_LENGTH = 32
    
    def get_nonce_for_chunk(salt: bytes, chunk_index: int) -> bytes:
        import hashlib
        combined = salt + chunk_index.to_bytes(8, 'big')
        return hashlib.sha256(combined).digest()[:12]
    
    # THE KEY FIX: Use the OLD buggy encoding
    # Instead of base64.b64decode(key_string), use key_string.encode('utf-8')
    key_bytes = key_string.encode('utf-8')
    
    print(f"[*] Using OLD encoding method (UTF-8 of key string)")
    print(f"[*] Key length: {len(key_bytes)} bytes")
    
    file_path = Path(encrypted_file)
    
    with open(file_path, 'rb') as infile:
        # Read header
        magic = infile.read(4)
        
        if magic != STREAM_MAGIC:
            return False, f"Not a streaming encrypted file (got magic: {magic})"
        
        version = struct.unpack('>H', infile.read(2))[0]
        original_size = struct.unpack('>Q', infile.read(8))[0]
        chunk_size = struct.unpack('>Q', infile.read(8))[0]
        total_chunks = struct.unpack('>Q', infile.read(8))[0]
        meta_len = struct.unpack('>I', infile.read(4))[0]
        meta_bytes = infile.read(meta_len)
        salt = infile.read(SALT_SIZE)
        
        metadata = json.loads(meta_bytes.decode())
        original_name = metadata.get('name', 'decrypted_file')
        
        print(f"[*] Original name: {original_name}")
        print(f"[*] Original size: {original_size / (1024*1024):.2f} MB")
        print(f"[*] Total chunks: {total_chunks}")
        
        # Derive key using Argon2id (same as original)
        print("[*] Deriving key with Argon2id...")
        derived_key = hash_secret_raw(
            secret=key_bytes,
            salt=salt,
            time_cost=KEY_DERIVATION_TIME_COST,
            memory_cost=KEY_DERIVATION_MEMORY_COST,
            parallelism=KEY_DERIVATION_PARALLELISM,
            hash_len=DERIVED_KEY_LENGTH,
            type=Type.ID
        )
        
        cipher = ChaCha20Poly1305(derived_key)
        
        # Output path
        if output_path is None:
            output_path = file_path.parent / f"recovered_{original_name}"
        
        print(f"[*] Output: {output_path}")
        print("[*] Decrypting...")
        
        bytes_processed = 0
        
        with open(output_path, 'wb') as outfile:
            for chunk_idx in range(total_chunks):
                # Read encrypted chunk
                enc_chunk_len = struct.unpack('>Q', infile.read(8))[0]
                encrypted_chunk = infile.read(enc_chunk_len)
                
                # Generate nonce for this chunk
                nonce = get_nonce_for_chunk(salt, chunk_idx)
                
                # Decrypt
                try:
                    decrypted_chunk = cipher.decrypt(nonce, encrypted_chunk, None)
                except Exception as e:
                    return False, f"Decryption failed at chunk {chunk_idx}: {e}\nThis usually means the key is wrong."
                
                outfile.write(decrypted_chunk)
                bytes_processed += len(decrypted_chunk)
                
                # Progress
                pct = (bytes_processed / original_size) * 100
                print(f"\r  [{pct:5.1f}%] {bytes_processed / (1024*1024):.1f} MB", end="", flush=True)
        
        print()
        print(f"[✓] Decryption successful!")
        print(f"[✓] Output file: {output_path}")
        return True, str(output_path)


def main():
    print("=" * 60)
    print(" RECOVERY SCRIPT - For files encrypted with old console version")
    print("=" * 60)
    print()
    
    if len(sys.argv) < 3:
        print("Usage: python recover_old_encryption.py <encrypted_file.qenc> <your_key>")
        print()
        encrypted_file = input("Enter encrypted file path: ").strip().strip('"')
        key_string = input("Enter your encryption key: ").strip()
    else:
        encrypted_file = sys.argv[1]
        key_string = sys.argv[2]
    
    if not encrypted_file or not key_string:
        print("Error: Both file path and key are required!")
        return 1
    
    encrypted_path = Path(encrypted_file)
    if not encrypted_path.exists():
        print(f"Error: File not found: {encrypted_path}")
        return 1
    
    print()
    success, result = decrypt_with_old_encoding(encrypted_path, key_string)
    
    if success:
        print()
        print("=" * 60)
        print(" SUCCESS! Your file has been recovered.")
        print("=" * 60)
        print()
        print(" TIP: You can now re-encrypt with the fixed version for")
        print("      compatibility with both console and app.")
        return 0
    else:
        print()
        print(f"ERROR: {result}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
