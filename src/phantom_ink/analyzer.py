"""隱寫分析工具 — 偵測可能的隱藏訊息"""

from pathlib import Path
from typing import Union
import math

from PIL import Image

from phantom_ink.text_stego import TextStego, ZERO_WIDTH_CHARS


class StegoAnalyzer:
    """
    隱寫分析類別

    提供圖片和文字的隱寫分析功能，幫助偵測可能的隱藏訊息。
    """

    def __init__(self):
        self._text_stego = TextStego()

    def analyze_image(self, image_path: Union[str, Path]) -> dict:
        """
        分析圖片是否可能含有 LSB 隱寫訊息

        透過統計分析像素的 LSB 分佈來判斷。
        自然圖片的 LSB 分佈接近隨機（50/50），
        而含有隱寫訊息的圖片可能會有異常分佈。

        參數:
            image_path: 要分析的圖片路徑

        回傳:
            包含分析結果的字典
        """
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"找不到圖片: {image_path}")

        img = Image.open(image_path)
        if img.mode != "RGB":
            img = img.convert("RGB")

        pixels = list(img.getdata())
        width, height = img.size

        # 統計每個通道的 LSB 分佈
        channel_stats = {"R": [0, 0], "G": [0, 0], "B": [0, 0]}
        channel_names = ["R", "G", "B"]

        for pixel in pixels:
            for i, channel_name in enumerate(channel_names):
                lsb = pixel[i] & 1
                channel_stats[channel_name][lsb] += 1

        total_pixels = len(pixels)
        results = {
            "圖片資訊": {
                "尺寸": f"{width}x{height}",
                "總像素數": total_pixels,
                "檔案路徑": str(image_path),
            },
            "LSB 分佈": {},
            "卡方檢定": {},
        }

        # 計算每個通道的 LSB 比例和卡方統計量
        overall_chi2 = 0
        for name in channel_names:
            zeros, ones = channel_stats[name]
            ratio = ones / total_pixels if total_pixels > 0 else 0
            expected = total_pixels / 2

            # 卡方統計量
            chi2 = ((zeros - expected) ** 2 + (ones - expected) ** 2) / expected
            overall_chi2 += chi2

            results["LSB 分佈"][name] = {
                "0 的數量": zeros,
                "1 的數量": ones,
                "1 的比例": f"{ratio:.4f}",
            }
            results["卡方檢定"][name] = {
                "卡方值": f"{chi2:.4f}",
            }

        # 綜合判斷
        avg_chi2 = overall_chi2 / 3
        if avg_chi2 < 1.0:
            suspicion = "低"
            detail = "LSB 分佈接近完美均勻，可能是自然圖片或非常精密的隱寫"
        elif avg_chi2 < 5.0:
            suspicion = "中"
            detail = "LSB 分佈略有偏差，無法確定是否含有隱寫訊息"
        else:
            suspicion = "高"
            detail = "LSB 分佈明顯偏離均勻分佈，可能含有隱寫訊息"

        results["綜合評估"] = {
            "平均卡方值": f"{avg_chi2:.4f}",
            "可疑程度": suspicion,
            "說明": detail,
        }

        return results

    def analyze_text(self, text: str) -> dict:
        """
        分析文字是否可能含有零寬字元隱寫訊息

        參數:
            text: 要分析的文字

        回傳:
            包含分析結果的字典
        """
        visible_len = len(self._text_stego.extract_visible_text(text))
        total_len = len(text)
        hidden_count = total_len - visible_len

        char_counts = self._text_stego.count_hidden_chars(text)
        has_hidden = self._text_stego.has_hidden_content(text)

        results = {
            "文字資訊": {
                "總字元數": total_len,
                "可見字元數": visible_len,
                "隱藏字元數": hidden_count,
            },
            "零寬字元統計": char_counts,
            "綜合評估": {
                "含有零寬字元": "是" if has_hidden else "否",
                "可疑程度": "高" if hidden_count > 10 else ("中" if hidden_count > 0 else "低"),
            },
        }

        if has_hidden:
            # 嘗試估算隱藏訊息長度
            data_chars = char_counts.get("總計", 0)
            # 扣除結束標記
            if char_counts.get("零寬非斷行空格 (U+FEFF)", 0) > 0:
                data_chars -= 1
            estimated_bits = data_chars
            estimated_bytes = estimated_bits // 8

            results["估算"] = {
                "隱藏位元數": estimated_bits,
                "估算訊息位元組": estimated_bytes,
                "估算 ASCII 字元數": estimated_bytes,
                "估算中文字數": estimated_bytes // 3,
            }

            results["綜合評估"]["說明"] = (
                f"偵測到 {hidden_count} 個零寬字元，極有可能含有隱寫訊息"
            )
        else:
            results["綜合評估"]["說明"] = "未偵測到零寬字元"

        return results

    def calculate_entropy(self, image_path: Union[str, Path]) -> dict:
        """
        計算圖片的資訊熵

        高熵值可能暗示圖片經過修改（但也可能只是高雜訊圖片）。

        參數:
            image_path: 要分析的圖片路徑

        回傳:
            包含熵值資訊的字典
        """
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"找不到圖片: {image_path}")

        img = Image.open(image_path)
        if img.mode != "RGB":
            img = img.convert("RGB")

        pixels = list(img.getdata())
        channel_names = ["R", "G", "B"]
        results = {}

        for ch_idx, ch_name in enumerate(channel_names):
            # 計算 LSB 序列的熵
            freq = [0, 0]
            for pixel in pixels:
                freq[pixel[ch_idx] & 1] += 1

            total = sum(freq)
            entropy = 0
            for count in freq:
                if count > 0:
                    p = count / total
                    entropy -= p * math.log2(p)

            results[ch_name] = {
                "LSB 熵": f"{entropy:.6f}",
                "最大熵": "1.000000",
            }

        return results
