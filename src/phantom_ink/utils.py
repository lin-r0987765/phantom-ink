"""共用工具函式"""


def text_to_bits(text: str) -> str:
    """將文字轉換為位元字串（UTF-8 編碼）"""
    encoded = text.encode("utf-8")
    return "".join(format(byte, "08b") for byte in encoded)


def bits_to_text(bits: str) -> str:
    """將位元字串轉換回文字（UTF-8 解碼）"""
    if len(bits) % 8 != 0:
        bits = bits[: len(bits) - (len(bits) % 8)]

    byte_list = []
    for i in range(0, len(bits), 8):
        byte_val = int(bits[i : i + 8], 2)
        byte_list.append(byte_val)

    return bytes(byte_list).decode("utf-8", errors="replace")


def calculate_capacity_bits(width: int, height: int, channels: int = 3) -> int:
    """計算圖片可隱藏的最大位元數"""
    return width * height * channels


def encode_length_prefix(message_bits: str) -> str:
    """在訊息位元前加上 32 位元的長度前綴"""
    length = len(message_bits)
    length_bits = format(length, "032b")
    return length_bits + message_bits


def decode_length_prefix(bits: str) -> tuple:
    """從位元串中讀取長度前綴，回傳 (訊息長度, 訊息起始位置)"""
    if len(bits) < 32:
        return 0, 0
    length = int(bits[:32], 2)
    return length, 32


# 長度前綴佔用的位元數
LENGTH_PREFIX_BITS = 32
