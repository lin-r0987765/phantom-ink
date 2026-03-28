"""加密模組測試"""

import pytest

from phantom_ink.crypto import encrypt_message, decrypt_message


class TestCrypto:
    def test_encrypt_decrypt_ascii(self):
        """測試 ASCII 訊息的加密和解密"""
        original = "Hello, World!"
        password = "test_password_123"
        encrypted = encrypt_message(original, password)
        decrypted = decrypt_message(encrypted, password)
        assert decrypted == original

    def test_encrypt_decrypt_chinese(self):
        """測試中文訊息的加密和解密"""
        original = "這是一個秘密訊息，包含中文字元！"
        password = "密碼測試"
        encrypted = encrypt_message(original, password)
        decrypted = decrypt_message(encrypted, password)
        assert decrypted == original

    def test_wrong_password(self):
        """測試錯誤密碼應拋出例外"""
        encrypted = encrypt_message("secret", "correct_password")
        with pytest.raises(ValueError, match="解密失敗"):
            decrypt_message(encrypted, "wrong_password")

    def test_different_encryptions(self):
        """測試相同訊息和密碼產生不同密文（因為隨機 salt）"""
        message = "test message"
        password = "password"
        enc1 = encrypt_message(message, password)
        enc2 = encrypt_message(message, password)
        assert enc1 != enc2  # 隨機 salt 確保每次不同

    def test_invalid_encrypted_data(self):
        """測試無效加密資料應拋出例外"""
        with pytest.raises(ValueError):
            decrypt_message("not_valid_base64!!!", "password")

    def test_empty_message(self):
        """測試空訊息"""
        encrypted = encrypt_message("", "password")
        decrypted = decrypt_message(encrypted, "password")
        assert decrypted == ""
