"""
Phantom Ink（幻影墨水）— Python 隱寫術工具組

將秘密訊息隱藏在圖片、文字等載體中。
"""

__version__ = "0.1.0"

from phantom_ink.image_stego import ImageStego
from phantom_ink.text_stego import TextStego
from phantom_ink.analyzer import StegoAnalyzer
from phantom_ink.crypto import encrypt_message, decrypt_message

__all__ = [
    "ImageStego",
    "TextStego",
    "StegoAnalyzer",
    "encrypt_message",
    "decrypt_message",
]
