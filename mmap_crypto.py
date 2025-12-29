"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║   📁 MEMORY-MAPPED ENCRYPTION - For Huge Files                              ║
║                                                                              ║
║   Uses mmap to encrypt files larger than available RAM                      ║
║   without loading the entire file into memory.                              ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import mmap
import os
import struct
import secrets
import hashlib
from pathlib import Path
from typing import Callable, Optional
import time

try:
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
    from argon2.low_level import hash_secret_raw, Type
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False


# Constants
MMAP_CHUNK_SIZE = 64 * 1024 * 1024  # 64 MB chunks
MMAP_THRESHOLD = 2 * 1024 * 1024 * 1024  # Use mmap for files > 2GB
SALT_SIZE = 16
NONCE_SIZE = 12


def should_use_mmap(file_size: int) -> bool:
    """Determine if mmap should be used based on file size"""
    return file_size > MMAP_THRESHOLD


def get_nonce_for_chunk(salt: bytes, chunk_index: int) -> bytes:
    """Generate unique 12-byte nonce for each chunk"""
    import hmac
    data = struct.pack('>Q', chunk_index)
    return hmac.new(salt, data, hashlib.sha256).digest()[:12]


class MmapEncryptor:
    """
    Memory-mapped file encryption for huge files.
    
    Uses mmap to process files in chunks without loading
    the entire file into memory.
    """
    
    def __init__(self, chunk_size: int = MMAP_CHUNK_SIZE):
        if not CRYPTO_AVAILABLE:
            raise ImportError("cryptography and argon2-cffi required")
        self.chunk_size = chunk_size
    
    def encrypt_file(self, input_path: Path, output_path: Path,
                    key_bytes: bytes, 
                    progress_callback: Callable = None) -> dict:
        """
        Encrypt a file using memory-mapped I/O.
        
        Args:
            input_path: Path to input file
            output_path: Path for output file
            key_bytes: Encryption key bytes
            progress_callback: Optional callback(pct, bytes, total, eta, msg)
        
        Returns:
            dict with stats
        """
        input_path = Path(input_path)
        output_path = Path(output_path)
        
        file_size = input_path.stat().st_size
        
        if file_size == 0:
            # Handle empty files
            return self._encrypt_empty_file(input_path, output_path, key_bytes)
        
        # Generate salt
        salt = secrets.token_bytes(SALT_SIZE)
        
        # Derive key using Argon2id
        derived_key = hash_secret_raw(
            secret=key_bytes,
            salt=salt,
            time_cost=4,
            memory_cost=32768,
            parallelism=4,
            hash_len=32,
            type=Type.ID
        )
        
        cipher = ChaCha20Poly1305(derived_key)
        
        # Calculate chunks
        num_chunks = (file_size + self.chunk_size - 1) // self.chunk_size
        
        start_time = time.perf_counter()
        bytes_processed = 0
        
        with open(input_path, 'rb') as infile:
            # Memory-map the input file
            with mmap.mmap(infile.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                
                with open(output_path, 'wb') as outfile:
                    # Write header
                    outfile.write(b'MMAP')  # Magic
                    outfile.write(struct.pack('>H', 1))  # Version
                    outfile.write(struct.pack('>Q', file_size))
                    outfile.write(struct.pack('>I', self.chunk_size))
                    outfile.write(struct.pack('>I', num_chunks))
                    outfile.write(salt)
                    
                    # Encrypt each chunk
                    for chunk_idx in range(num_chunks):
                        start = chunk_idx * self.chunk_size
                        end = min(start + self.chunk_size, file_size)
                        
                        # Read chunk from mmap (no memory copy until access)
                        chunk_data = mm[start:end]
                        
                        # Generate nonce
                        nonce = get_nonce_for_chunk(salt, chunk_idx)
                        
                        # Encrypt
                        encrypted = cipher.encrypt(nonce, bytes(chunk_data), None)
                        
                        # Write encrypted chunk
                        outfile.write(struct.pack('>I', len(nonce)))
                        outfile.write(nonce)
                        outfile.write(struct.pack('>I', len(encrypted)))
                        outfile.write(encrypted)
                        
                        bytes_processed += (end - start)
                        
                        if progress_callback:
                            pct = int((bytes_processed / file_size) * 100)
                            elapsed = time.perf_counter() - start_time
                            eta = (elapsed / bytes_processed) * (file_size - bytes_processed) if bytes_processed > 0 else 0
                            progress_callback(pct, bytes_processed, file_size, eta,
                                            f"Chunk {chunk_idx + 1}/{num_chunks}")
        
        elapsed = time.perf_counter() - start_time
        speed = (file_size / (1024 * 1024)) / elapsed if elapsed > 0 else 0
        
        return {
            'success': True,
            'time': elapsed,
            'speed_mbps': speed,
            'file_size': file_size,
            'chunks': num_chunks,
            'method': 'mmap'
        }
    
    def _encrypt_empty_file(self, input_path: Path, output_path: Path, 
                           key_bytes: bytes) -> dict:
        """Handle empty file encryption"""
        salt = secrets.token_bytes(SALT_SIZE)
        
        derived_key = hash_secret_raw(
            secret=key_bytes, salt=salt,
            time_cost=4, memory_cost=32768,
            parallelism=4, hash_len=32, type=Type.ID
        )
        
        cipher = ChaCha20Poly1305(derived_key)
        nonce = get_nonce_for_chunk(salt, 0)
        encrypted = cipher.encrypt(nonce, b'', None)
        
        with open(output_path, 'wb') as f:
            f.write(b'MMAP')
            f.write(struct.pack('>H', 1))
            f.write(struct.pack('>Q', 0))
            f.write(struct.pack('>I', self.chunk_size))
            f.write(struct.pack('>I', 1))
            f.write(salt)
            f.write(struct.pack('>I', len(nonce)))
            f.write(nonce)
            f.write(struct.pack('>I', len(encrypted)))
            f.write(encrypted)
        
        return {'success': True, 'time': 0, 'speed_mbps': 0, 
                'file_size': 0, 'chunks': 1, 'method': 'mmap'}
    
    def decrypt_file(self, input_path: Path, output_path: Path,
                    key_bytes: bytes,
                    progress_callback: Callable = None) -> dict:
        """
        Decrypt a memory-mapped encrypted file.
        """
        input_path = Path(input_path)
        output_path = Path(output_path)
        
        start_time = time.perf_counter()
        
        with open(input_path, 'rb') as f:
            # Read header
            magic = f.read(4)
            if magic != b'MMAP':
                raise ValueError("Not a memory-mapped encrypted file")
            
            version = struct.unpack('>H', f.read(2))[0]
            original_size = struct.unpack('>Q', f.read(8))[0]
            chunk_size = struct.unpack('>I', f.read(4))[0]
            num_chunks = struct.unpack('>I', f.read(4))[0]
            salt = f.read(SALT_SIZE)
            
            # Derive key
            derived_key = hash_secret_raw(
                secret=key_bytes, salt=salt,
                time_cost=4, memory_cost=32768,
                parallelism=4, hash_len=32, type=Type.ID
            )
            
            cipher = ChaCha20Poly1305(derived_key)
            bytes_written = 0
            
            with open(output_path, 'wb') as outfile:
                for chunk_idx in range(num_chunks):
                    nonce_len = struct.unpack('>I', f.read(4))[0]
                    nonce = f.read(nonce_len)
                    enc_len = struct.unpack('>I', f.read(4))[0]
                    encrypted = f.read(enc_len)
                    
                    try:
                        decrypted = cipher.decrypt(nonce, encrypted, None)
                    except Exception:
                        return {'success': False, 'error': 'Wrong key or corrupted'}
                    
                    outfile.write(decrypted)
                    bytes_written += len(decrypted)
                    
                    if progress_callback:
                        pct = int((chunk_idx + 1) / num_chunks * 100)
                        progress_callback(pct, bytes_written, original_size, 0,
                                        f"Chunk {chunk_idx + 1}/{num_chunks}")
        
        # Truncate to original size
        if original_size > 0:
            with open(output_path, 'r+b') as f:
                f.truncate(original_size)
        
        elapsed = time.perf_counter() - start_time
        speed = (original_size / (1024 * 1024)) / elapsed if elapsed > 0 else 0
        
        return {
            'success': True,
            'time': elapsed,
            'speed_mbps': speed,
            'file_size': original_size,
            'chunks': num_chunks,
            'method': 'mmap'
        }


# Convenience functions
def encrypt_mmap(input_path: Path, output_path: Path, 
                key_bytes: bytes, progress_callback: Callable = None) -> dict:
    """Encrypt using memory-mapped I/O"""
    enc = MmapEncryptor()
    return enc.encrypt_file(input_path, output_path, key_bytes, progress_callback)


def decrypt_mmap(input_path: Path, output_path: Path,
                key_bytes: bytes, progress_callback: Callable = None) -> dict:
    """Decrypt memory-mapped encrypted file"""
    enc = MmapEncryptor()
    return enc.decrypt_file(input_path, output_path, key_bytes, progress_callback)


def auto_encrypt(input_path: Path, output_path: Path,
                key_bytes: bytes, progress_callback: Callable = None) -> dict:
    """
    Automatically choose best encryption method based on file size.
    
    - Files > 2GB: Use mmap
    - Files < 2GB: Use standard chunked encryption
    """
    file_size = Path(input_path).stat().st_size
    
    if should_use_mmap(file_size):
        return encrypt_mmap(input_path, output_path, key_bytes, progress_callback)
    else:
        # Fall back to standard encryption
        from encryptor_app import encrypt_file_with_key
        success, result = encrypt_file_with_key(input_path, key_bytes, output_path,
                                                progress_callback=progress_callback)
        return {'success': success, 'result': result, 'method': 'standard'}
