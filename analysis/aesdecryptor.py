#!/usr/bin/env python3
"""
Config decryptor: Python port of Stub.AlgorithmAES.Decrypt from the analyzed sample.

Original (C#, decompiled):
    key = new byte[32]
    md5 = MD5(UTF8(Settings.Mutex))          # 16 bytes
    Array.Copy(md5, 0, key, 0,  16)          # key[0..15]  = md5[0..15]
    Array.Copy(md5, 0, key, 15, 16)          # key[15..30] = md5[0..15]  (overlaps byte 15)
    AES (Rijndael, 128-bit block), mode ECB, default padding PKCS7
    plaintext = UTF8(decrypt(base64decode(input)))

Quirk: the second copy starts at offset 15, not 16, so:
    key = md5[0:15] + md5[0:16] + b"\x00"      (byte 31 stays zero)

Requires: pip install pycryptodome
Run only on decrypted TEXT. Never connect to any decrypted host or IP.
"""

import base64
import hashlib
import sys

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

# Settings.Mutex from the sample (stored in plaintext).
MUTEX = "nnjHIsA0ns7ywN4B"

# Encrypted values from the FLOSS output.
# IMPORTANT: copy-paste these from your saved FLOSS file. Transcribing by hand
# introduced errors earlier (e.g. "sp1h" vs "splh", stray spaces).
ENCRYPTED = [
    "ksshE7yCpYFX5splhHPWdA==",
    "OcMHHmJiaimoQKLdGA2XWA==",
    "mgScpUrTI8U65jsSKK/AEEgbWPZRYgxiVzDF1ViQVSo=",
    "vum6UtDYV/iLlinbNPgpCw==",
    "xeQEWpCGzSKNOvtY8B15kg==",
    "2hVdxqv86tJTI7gZZjTLvQ==",
    
]


def derive_key(mutex: str) -> bytes:
    """Reproduce the sample's key derivation, including the offset-15 overlap."""
    md5 = hashlib.md5(mutex.encode("utf-8")).digest()  # 16 bytes
    key = bytearray(32)
    key[0:16] = md5            # Array.Copy(md5, 0, key, 0, 16)
    key[15:31] = md5           # Array.Copy(md5, 0, key, 15, 16)  overwrites key[15]
    return bytes(key)          # key[31] remains 0x00


def decrypt(b64_value: str, key: bytes) -> str:
    """AES-256-ECB decrypt of a base64 string, PKCS7 unpad, UTF-8 decode."""
    raw = base64.b64decode("".join(b64_value.split()))  # strip stray whitespace
    cipher = AES.new(key, AES.MODE_ECB)
    padded = cipher.decrypt(raw)
    try:
        padded = unpad(padded, AES.block_size)
    except ValueError:
        pass  # wrong key or non-PKCS7 data; fall through and show what we have
    return padded.decode("utf-8", errors="replace")


def defang(text: str) -> str:
    """Make hosts/URLs safe to paste into notes or the repo."""
    return (text.replace("http://", "hxxp://")
                .replace("https://", "hxxps://")
                .replace(".", "[.]"))


def main(argv):
    values = argv[1:] or ENCRYPTED
    key = derive_key(MUTEX)
    print(f"Mutex : {MUTEX}")
    print(f"Key   : {key.hex()}")
    print("-" * 60)
    for i, value in enumerate(values, 1):
        try:
            plain = decrypt(value, key)
        except Exception as exc:  # bad base64, bad length, etc.
            plain = f"<error: {exc}>"
        print(f"[{i}] {value}")
        print(f"    plain   : {plain!r}")
        print(f"    defanged: {defang(plain)}")


if __name__ == "__main__":
    main(sys.argv)