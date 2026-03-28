"""文字隱寫術測試"""

import pytest

from phantom_ink.text_stego import TextStego


@pytest.fixture
def stego():
    return TextStego()


class TestTextStego:
    def test_encode_decode_ascii(self, stego):
        """測試 ASCII 訊息的編碼和解碼"""
        cover = "這是一段正常的文字"
        secret = "Hello!"
        hidden = stego.encode(cover, secret)
        decoded = stego.decode(hidden)
        assert decoded == secret

    def test_encode_decode_chinese(self, stego):
        """測試中文秘密訊息"""
        cover = "今天天氣真好"
        secret = "秘密"
        hidden = stego.encode(cover, secret)
        decoded = stego.decode(hidden)
        assert decoded == secret

    def test_visible_text_unchanged(self, stego):
        """測試可見文字不變"""
        cover = "看起來很正常的文字"
        secret = "hidden message"
        hidden = stego.encode(cover, secret)
        visible = stego.extract_visible_text(hidden)
        assert visible == cover

    def test_has_hidden_content(self, stego):
        """測試隱藏內容偵測"""
        cover = "正常文字"
        assert not stego.has_hidden_content(cover)

        hidden = stego.encode(cover, "secret")
        assert stego.has_hidden_content(hidden)

    def test_empty_cover_raises(self, stego):
        """測試空掩護文字應拋出例外"""
        with pytest.raises(ValueError, match="掩護文字不能為空"):
            stego.encode("", "secret")

    def test_empty_message(self, stego):
        """測試空訊息回傳原文"""
        cover = "正常文字"
        result = stego.encode(cover, "")
        assert result == cover

    def test_decode_no_hidden(self, stego):
        """測試解碼不含隱藏訊息的文字"""
        with pytest.raises(ValueError, match="未發現隱藏訊息"):
            stego.decode("這是普通文字")

    def test_count_hidden_chars(self, stego):
        """測試零寬字元計數"""
        cover = "測試文字"
        hidden = stego.encode(cover, "ab")
        counts = stego.count_hidden_chars(hidden)
        assert counts["總計"] > 0
