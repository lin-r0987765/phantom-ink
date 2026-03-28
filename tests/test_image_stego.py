"""圖片隱寫術測試"""

import os
import tempfile
import pytest
from PIL import Image

from phantom_ink.image_stego import ImageStego


@pytest.fixture
def stego():
    return ImageStego()


@pytest.fixture
def sample_image():
    """建立一個簡單的測試用圖片"""
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        img = Image.new("RGB", (100, 100), color=(128, 128, 128))
        img.save(f.name, "PNG")
        yield f.name
    os.unlink(f.name)


class TestImageStego:
    def test_encode_decode_ascii(self, stego, sample_image):
        """測試 ASCII 訊息的編碼和解碼"""
        message = "Hello, World!"
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as out:
            output_path = out.name

        try:
            stego.encode(sample_image, message, output_path)
            decoded = stego.decode(output_path)
            assert decoded == message
        finally:
            os.unlink(output_path)

    def test_encode_decode_chinese(self, stego, sample_image):
        """測試中文訊息的編碼和解碼"""
        message = "這是一個秘密訊息！"
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as out:
            output_path = out.name

        try:
            stego.encode(sample_image, message, output_path)
            decoded = stego.decode(output_path)
            assert decoded == message
        finally:
            os.unlink(output_path)

    def test_encode_decode_mixed(self, stego, sample_image):
        """測試混合語言訊息"""
        message = "秘密 Secret 123 測試"
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as out:
            output_path = out.name

        try:
            stego.encode(sample_image, message, output_path)
            decoded = stego.decode(output_path)
            assert decoded == message
        finally:
            os.unlink(output_path)

    def test_encode_returns_stats(self, stego, sample_image):
        """測試編碼回傳統計資訊"""
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as out:
            output_path = out.name

        try:
            result = stego.encode(sample_image, "test", output_path)
            assert "訊息長度" in result
            assert "使用位元數" in result
            assert "圖片容量" in result
            assert "使用率" in result
        finally:
            os.unlink(output_path)

    def test_message_too_long(self, stego):
        """測試訊息過長時應拋出例外"""
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            img = Image.new("RGB", (2, 2), color=(0, 0, 0))
            img.save(f.name, "PNG")
            small_image = f.name

        try:
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as out:
                with pytest.raises(ValueError, match="訊息過長"):
                    stego.encode(small_image, "A" * 100, out.name)
        finally:
            os.unlink(small_image)

    def test_decode_no_message(self, stego):
        """測試解碼不含訊息的圖片時應拋出例外"""
        # 使用隨機像素的圖片，避免均勻像素意外匹配結束標記
        import random
        random.seed(42)
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            img = Image.new("RGB", (10, 10))
            pixels = [(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)) for _ in range(100)]
            img.putdata(pixels)
            img.save(f.name, "PNG")
            noisy_image = f.name

        try:
            with pytest.raises(ValueError, match="未在圖片中發現隱藏訊息"):
                stego.decode(noisy_image)
        finally:
            os.unlink(noisy_image)

    def test_file_not_found(self, stego):
        """測試找不到檔案時應拋出例外"""
        with pytest.raises(FileNotFoundError):
            stego.encode("nonexistent.png", "test", "out.png")

        with pytest.raises(FileNotFoundError):
            stego.decode("nonexistent.png")

    def test_get_capacity(self, stego, sample_image):
        """測試容量計算"""
        capacity = stego.get_capacity(sample_image)
        assert capacity["可用位元數"] == 100 * 100 * 3
        assert "約可隱藏字元數（ASCII）" in capacity
