# 🖋️ Phantom Ink（幻影墨水）

> 將秘密訊息隱藏在眾目睽睽之下 — 一個強大的 Python 隱寫術工具組

```
  ╔══════════════════════════════════════════╗
  ║  原始圖片        →   含密文的圖片        ║
  ║  ┌──────────┐       ┌──────────┐        ║
  ║  │ 🌅       │  P.I  │ 🌅       │        ║
  ║  │  美麗風景 │ ────→ │  美麗風景 │        ║
  ║  │          │       │ (藏有秘密)│        ║
  ║  └──────────┘       └──────────┘        ║
  ║                                          ║
  ║  肉眼完全看不出差異，但秘密就在其中！      ║
  ╚══════════════════════════════════════════╝
```

## ✨ 特色功能

### 🖼️ 圖片隱寫術（LSB 編碼）
利用最低有效位元（Least Significant Bit）技術，將訊息嵌入 PNG 圖片的像素中。修改幅度極微小，肉眼完全無法察覺。

### 📝 文字隱寫術（零寬字元）
使用 Unicode 零寬字元（Zero-Width Characters）將秘密訊息隱藏在普通文字中。看起來是一段正常的句子，實則暗藏玄機。

### 📊 隱寫分析
分析圖片或文字，偵測是否可能含有隱藏訊息，並提供統計數據報告。

### 🔐 可選加密層
支援 AES-256 加密，在隱藏前先加密訊息，提供雙重安全保障。

## 📦 安裝

```bash
# 從原始碼安裝
git clone https://github.com/lin-r0987765/phantom-ink.git
cd phantom-ink
pip install -e .

# 或直接安裝依賴
pip install -r requirements.txt
```

## 🚀 快速開始

### 命令列介面

```bash
# 將訊息隱藏在圖片中
phantom-ink image encode -i photo.png -m "這是一個秘密訊息" -o secret.png

# 從圖片中提取隱藏訊息
phantom-ink image decode -i secret.png

# 將訊息隱藏在文字中
phantom-ink text encode -c "這是一段看起來很正常的掩護文字" -m "秘密訊息"

# 從文字中提取隱藏訊息
phantom-ink text decode -t "這是一段‌‍‌‍看起來很正常的文字"

# 分析圖片是否含有隱藏訊息
phantom-ink analyze image -i suspicious.png

# 使用加密保護（需要密碼）
phantom-ink image encode -i photo.png -m "最高機密" -o secret.png --encrypt
phantom-ink image decode -i secret.png --decrypt
```

### Python API

```python
from phantom_ink import ImageStego, TextStego

# 圖片隱寫
stego = ImageStego()
stego.encode("input.png", "我的秘密訊息", "output.png")
message = stego.decode("output.png")
print(message)  # "我的秘密訊息"

# 文字隱寫
text_stego = TextStego()
hidden = text_stego.encode("正常的掩護文字", "秘密")
secret = text_stego.decode(hidden)
print(secret)  # "秘密"
```

## 🔧 技術原理

### LSB 圖片隱寫術
```
原始像素 RGB: (142, 83, 201)
二進位:       (10001110, 01010011, 11001001)
                     ↑         ↑         ↑
              修改最後一位元來儲存資訊

隱藏 '1','0','1' 後:
修改後:       (10001111, 01010010, 11001001)
RGB 值:       (143, 82, 201)

色差極微小，人眼完全無法分辨！
```

### 零寬字元文字隱寫術
```
使用的零寬字元：
  U+200B (零寬空格)     → 代表 '0'
  U+200C (零寬非連接符) → 代表 '1'
  U+200D (零寬連接符)   → 分隔符號
  U+FEFF (零寬非斷行空格) → 結束標記

原始文字: "你好世界"
隱藏後:   "你‌‍‌‌‍好‌‍‌‍‌世界"
         看起來一模一樣！
```

## 📁 專案結構

```
phantom-ink/
├── src/
│   └── phantom_ink/
│       ├── __init__.py          # 套件入口
│       ├── cli.py               # 命令列介面
│       ├── image_stego.py       # 圖片隱寫術引擎
│       ├── text_stego.py        # 文字隱寫術引擎
│       ├── analyzer.py          # 隱寫分析工具
│       ├── crypto.py            # 加密/解密模組
│       └── utils.py             # 共用工具函式
├── tests/
│   ├── test_image_stego.py      # 圖片隱寫測試
│   ├── test_text_stego.py       # 文字隱寫測試
│   └── test_crypto.py           # 加密模組測試
├── pyproject.toml               # 專案設定
├── requirements.txt             # 依賴清單
├── LICENSE                      # MIT 授權
└── README.md                    # 本文件
```

## 🗺️ 開發路線圖

- [x] **v0.1** — 核心 LSB 圖片隱寫術
- [x] **v0.1** — 零寬字元文字隱寫術
- [x] **v0.1** — AES-256 加密支援
- [x] **v0.1** — CLI 命令列工具
- [x] **v0.1** — 隱寫分析工具
- [ ] **v0.2** — 音訊隱寫術（WAV/FLAC）
- [ ] **v0.2** — 批次處理模式
- [ ] **v0.3** — 影片隱寫術（逐幀嵌入）
- [ ] **v0.3** — 自適應隱寫（根據圖片特徵調整嵌入策略）
- [ ] **v0.4** — GUI 圖形介面
- [ ] **v0.4** — 隱寫對抗模式（測試隱寫安全性）
- [ ] **v0.5** — 分散式隱寫（將訊息分散到多個載體中）

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request！請確保：
1. 程式碼通過所有現有測試
2. 新功能附帶對應的測試
3. 遵循現有的程式碼風格

## 📄 授權

本專案採用 [MIT 授權](LICENSE)。

## ⚠️ 免責聲明

本工具僅供教育和合法用途。請勿用於任何非法活動。使用者應自行負責確保其使用方式符合當地法律法規。
