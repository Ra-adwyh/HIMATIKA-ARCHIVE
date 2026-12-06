"""
stream_xor.py - Simulasi kriptografi simetris Stream XOR (untuk pembelajaran).

Konsep:
    Ciphertext = Plaintext XOR Keystream
    Plaintext  = Ciphertext XOR Keystream   (XOR dua kali = kembali ke awal)

Keystream dibangkitkan dari: kunci rahasia + nonce + label kolom + counter,
memakai HMAC-SHA256 sebagai pembangkit blok (32 byte per blok).

Catatan keamanan:
- Ini simulasi untuk tugas kuliah, BUKAN enkripsi tingkat produksi
  (tidak ada autentikasi/integritas data). Untuk sistem nyata pakai AES-GCM.
- Nonce harus unik per enkripsi. Label kolom ("nim", "name", "email") ikut
  dalam keystream agar tiap kolom memakai keystream berbeda
  (mencegah serangan "two-time pad" bila nonce yang sama dipakai di banyak kolom).
"""
import hashlib
import hmac
import os

VERSION = "SXOR-HMAC256-v1"
BLOCK_SIZE = 32  # panjang output SHA-256 dalam byte


def generate_nonce() -> str:
    """Nonce acak 16 byte (disimpan sebagai 32 karakter hex)."""
    return os.urandom(16).hex()


def keystream(key: str, nonce_hex: str, label: str, length: int) -> bytes:
    """Bangkitkan keystream sepanjang `length` byte."""
    key_bytes = key.encode("utf-8")
    nonce = bytes.fromhex(nonce_hex)
    stream = bytearray()
    counter = 0
    while len(stream) < length:
        message = nonce + label.encode("utf-8") + b"|" + counter.to_bytes(8, "big")
        stream += hmac.new(key_bytes, message, hashlib.sha256).digest()
        counter += 1
    return bytes(stream[:length])


def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def encrypt(plaintext: str, key: str, nonce_hex: str, label: str) -> str:
    """Teks biasa -> ciphertext (hex)."""
    data = plaintext.encode("utf-8")
    ks = keystream(key, nonce_hex, label, len(data))
    return xor_bytes(data, ks).hex()


def decrypt(cipher_hex: str, key: str, nonce_hex: str, label: str) -> str:
    """Ciphertext (hex) -> teks biasa."""
    data = bytes.fromhex(cipher_hex)
    ks = keystream(key, nonce_hex, label, len(data))
    return xor_bytes(data, ks).decode("utf-8")


def explain(plaintext: str, key: str, nonce_hex: str, label: str = "demo", max_rows: int = 12):
    """Rincian langkah XOR per byte, untuk halaman demo."""
    data = plaintext.encode("utf-8")
    ks = keystream(key, nonce_hex, label, len(data))
    cipher = xor_bytes(data, ks)
    rows = []
    for i in range(min(len(data), max_rows)):
        rows.append({
            "index": i + 1,
            "char": bytes([data[i]]).decode("utf-8", errors="replace") if data[i] < 128 else "·",
            "plain_bin": format(data[i], "08b"),
            "key_bin": format(ks[i], "08b"),
            "cipher_bin": format(cipher[i], "08b"),
            "cipher_hex": format(cipher[i], "02x"),
        })
    return {
        "plain_hex": data.hex(),
        "keystream_hex": ks.hex(),
        "cipher_hex": cipher.hex(),
        "decrypted": decrypt(cipher.hex(), key, nonce_hex, label),
        "rows": rows,
        "truncated": len(data) > max_rows,
        "length": len(data),
    }
