"""圖片隱寫術引擎 — LSB（最低有效位元）編碼"""

from pathlib import Path
from typing import Union

from PIL import Image

from phantom_ink.utils import (
    text_to_bits,
    bits_to_text,
    encode_length_prefix,
    LENGTH_PREFIX_BITS,
)


class ImageStego:
    """
    圖片隱寫術類別

    使用 LSB（Least Significant Bit）技術將訊息嵌入圖片像素中。
    僅修改每個色彩通道的最低位元，肉眼無法察覺變化。
    """

    def encode(
        self,
        input_path: Union[str, Path],
        message: str,
        output_path: Union[str, Path],
    ) -> dict:
        """
        將訊息隱藏在圖片中

        參數:
            input_path: 原始圖片路徑（支援 PNG、BMP）
            message: 要隱藏的訊息
            output_path: 輸出圖片路徑（建議使用 PNG）

        回傳:
            包含編碼統計資訊的字典

        例外:
            ValueError: 訊息過長，超出圖片容量
            FileNotFoundError: 找不到輸入圖片
        """
        input_path = Path(input_path)
        output_path = Path(output_path)

        if not input_path.exists():
            raise FileNotFoundError(f"找不到圖片: {input_path}")

        img = Image.open(input_path)
        if img.mode != "RGB":
            img = img.convert("RGB")

        pixels = list(img.getdata())
        width, height = img.size
        max_bits = width * height * 3  # 每像素 3 通道

        # 將訊息轉換為位元並加上長度前綴
        message_bits = text_to_bits(message)
        payload = encode_length_prefix(message_bits)

        if len(payload) > max_bits:
            raise ValueError(
                f"訊息過長！需要 {len(payload)} 位元，"
                f"但圖片僅能容納 {max_bits} 位元"
            )

        # LSB 編碼
        encoded_pixels = []
        bit_index = 0

        for pixel in pixels:
            new_channels = []
            for channel in pixel:
                if bit_index < len(payload):
                    # 將最低位元替換為訊息位元
                    new_val = (channel & 0xFE) | int(payload[bit_index])
                    new_channels.append(new_val)
                    bit_index += 1
                else:
                    new_channels.append(channel)
            encoded_pixels.append(tuple(new_channels))

        # 建立新圖片
        encoded_img = Image.new("RGB", (width, height))
        encoded_img.putdata(encoded_pixels)
        encoded_img.save(output_path, "PNG")

        usage_percent = (len(payload) / max_bits) * 100
        return {
            "訊息長度": len(message),
            "使用位元數": len(payload),
            "圖片容量": max_bits,
            "使用率": f"{usage_percent:.2f}%",
            "輸出路徑": str(output_path),
        }

    def decode(self, input_path: Union[str, Path]) -> str:
        """
        從圖片中提取隱藏訊息

        參數:
            input_path: 含有隱藏訊息的圖片路徑

        回傳:
            提取出的訊息文字

        例外:
            FileNotFoundError: 找不到輸入圖片
            ValueError: 圖片中未發現隱藏訊息
        """
        input_path = Path(input_path)
        if not input_path.exists():
            raise FileNotFoundError(f"找不到圖片: {input_path}")

        img = Image.open(input_path)
        if img.mode != "RGB":
            img = img.convert("RGB")

        pixels = list(img.getdata())
        total_bits = len(pixels) * 3

        # 提取所有 LSB
        bits = []
        for pixel in pixels:
            for channel in pixel:
                bits.append(str(channel & 1))

        if len(bits) < LENGTH_PREFIX_BITS:
            raise ValueError("圖片太小，無法包含隱藏訊息")

        # 讀取長度前綴
        length_bits = "".join(bits[:LENGTH_PREFIX_BITS])
        message_length = int(length_bits, 2)

        # 驗證長度合理性
        if message_length == 0 or message_length > (total_bits - LENGTH_PREFIX_BITS):
            raise ValueError("未在圖片中發現隱藏訊息（長度前綴無效）")

        # 提取訊息位元
        start = LENGTH_PREFIX_BITS
        end = start + message_length
        message_bits = "".join(bits[start:end])

        return bits_to_text(message_bits)

    def get_capacity(self, image_path: Union[str, Path]) -> dict:
        """
        計算圖片的隱寫容量

        參數:
            image_path: 圖片路徑

        回傳:
            包含容量資訊的字典
        """
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"找不到圖片: {image_path}")

        img = Image.open(image_path)
        width, height = img.size
        total_bits = width * height * 3
        usable_bits = total_bits - LENGTH_PREFIX_BITS
        usable_bytes = usable_bits // 8

        return {
            "圖片尺寸": f"{width}x{height}",
            "可用位元數": total_bits,
            "可用位元組": usable_bytes,
            "約可隱藏字元數（ASCII）": usable_bytes,
            "約可隱藏中文字數": usable_bytes // 3,  # UTF-8 中文約 3 bytes
        }
