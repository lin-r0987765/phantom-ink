"""加密/解密模組 — 使用 AES-256-GCM"""

import os
import base64
import hashlib

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def _derive_key(password: str, salt: bytes) -> bytes:
    """從密碼衍生 256 位元金鑰（使用 PBKDF2）"""
    key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations=100_000,
        dklen=32,
    )
    return key


def encrypt_message(plaintext: str, password: str) -> str:
    """
    使用 AES-256-GCM 加密訊息

    參數:
        plaintext: 要加密的明文
        password: 加密密碼

    回傳:
        Base64 編碼的密文（包含 salt 和 nonce）
    """
    salt = os.urandom(16)
    key = _derive_key(password, salt)
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)

    # 格式: salt (16) + nonce (12) + ciphertext
    payload = salt + nonce + ciphertext
    return base64.b64encode(payload).decode("ascii")


def decrypt_message(encrypted: str, password: str) -> str:
    """
    使用 AES-256-GCM 解密訊息

    參數:
        encrypted: Base64 編碼的密文
        password: 解密密碼

    回傳:
        解密後的明文

    例外:
        ValueError: 密碼錯誤或資料損壞
    """
    try:
        payload = base64.b64decode(encrypted)
    except Exception as e:
        raise ValueError(f"無效的加密資料格式: {e}")

    if len(payload) < 28:  # 16 (salt) + 12 (nonce) = 28 最小長度
        raise ValueError("加密資料太短，可能已損壞")

    salt = payload[:16]
    nonce = payload[16:28]
    ciphertext = payload[28:]

    key = _derive_key(password, salt)
    aesgcm = AESGCM(key)

    try:
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    except Exception:
        raise ValueError("解密失敗：密碼錯誤或資料已損壞")

    return plaintext.decode("utf-8")
