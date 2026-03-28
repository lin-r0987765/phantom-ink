"""文字隱寫術引擎 — 零寬字元編碼"""

from phantom_ink.utils import text_to_bits, bits_to_text


# 零寬字元定義
ZERO_WIDTH_SPACE = "\u200b"       # 代表 '0'
ZERO_WIDTH_NON_JOINER = "\u200c"  # 代表 '1'
ZERO_WIDTH_JOINER = "\u200d"      # 分隔符號
ZERO_WIDTH_NO_BREAK = "\ufeff"    # 結束標記

BIT_MAP = {
    "0": ZERO_WIDTH_SPACE,
    "1": ZERO_WIDTH_NON_JOINER,
}

REVERSE_BIT_MAP = {v: k for k, v in BIT_MAP.items()}

ZERO_WIDTH_CHARS = {ZERO_WIDTH_SPACE, ZERO_WIDTH_NON_JOINER, ZERO_WIDTH_JOINER, ZERO_WIDTH_NO_BREAK}


class TextStego:
    """
    文字隱寫術類別

    使用 Unicode 零寬字元將訊息隱藏在普通文字中。
    零寬字元在螢幕上不會顯示，因此隱藏後的文字看起來與原文完全相同。
    """

    def encode(self, cover_text: str, secret_message: str) -> str:
        """
        將秘密訊息隱藏在掩護文字中

        訊息以零寬字元的形式插入到掩護文字的第一個字元之後。

        參數:
            cover_text: 掩護文字（用來偽裝的正常文字）
            secret_message: 要隱藏的秘密訊息

        回傳:
            包含隱藏訊息的文字（外觀與掩護文字相同）

        例外:
            ValueError: 掩護文字為空
        """
        if not cover_text:
            raise ValueError("掩護文字不能為空")

        if not secret_message:
            return cover_text

        # 將秘密訊息轉換為位元
        bits = text_to_bits(secret_message)

        # 將位元轉換為零寬字元
        hidden_chars = []
        for bit in bits:
            hidden_chars.append(BIT_MAP[bit])

        # 加上結束標記
        hidden_chars.append(ZERO_WIDTH_NO_BREAK)

        # 將零寬字元插入掩護文字的第一個字元之後
        hidden_string = "".join(hidden_chars)
        result = cover_text[0] + hidden_string + cover_text[1:]

        return result

    def decode(self, stego_text: str) -> str:
        """
        從文字中提取隱藏訊息

        參數:
            stego_text: 包含隱藏訊息的文字

        回傳:
            提取出的秘密訊息

        例外:
            ValueError: 文字中未發現隱藏訊息
        """
        # 提取所有零寬字元
        bits = []
        found_any = False

        for char in stego_text:
            if char == ZERO_WIDTH_NO_BREAK:
                found_any = True
                break
            elif char in REVERSE_BIT_MAP:
                found_any = True
                bits.append(REVERSE_BIT_MAP[char])

        if not found_any or not bits:
            raise ValueError("文字中未發現隱藏訊息")

        bit_string = "".join(bits)
        return bits_to_text(bit_string)

    def extract_visible_text(self, stego_text: str) -> str:
        """
        移除所有零寬字元，取得可見文字

        參數:
            stego_text: 可能包含零寬字元的文字

        回傳:
            僅包含可見字元的文字
        """
        return "".join(ch for ch in stego_text if ch not in ZERO_WIDTH_CHARS)

    def has_hidden_content(self, text: str) -> bool:
        """
        檢查文字是否包含零寬字元（可能有隱藏訊息）

        參數:
            text: 要檢查的文字

        回傳:
            是否包含零寬字元
        """
        return any(ch in ZERO_WIDTH_CHARS for ch in text)

    def count_hidden_chars(self, text: str) -> dict:
        """
        統計文字中的零寬字元數量

        參數:
            text: 要分析的文字

        回傳:
            包含各類零寬字元數量的字典
        """
        counts = {
            "零寬空格 (U+200B)": 0,
            "零寬非連接符 (U+200C)": 0,
            "零寬連接符 (U+200D)": 0,
            "零寬非斷行空格 (U+FEFF)": 0,
        }

        char_to_name = {
            ZERO_WIDTH_SPACE: "零寬空格 (U+200B)",
            ZERO_WIDTH_NON_JOINER: "零寬非連接符 (U+200C)",
            ZERO_WIDTH_JOINER: "零寬連接符 (U+200D)",
            ZERO_WIDTH_NO_BREAK: "零寬非斷行空格 (U+FEFF)",
        }

        for ch in text:
            if ch in char_to_name:
                counts[char_to_name[ch]] += 1

        counts["總計"] = sum(counts.values())
        return counts
