# 🎙️ Fish Audio TTS API 工作台（繁體中文版）

![Fish Audio TTS Workbench](./fish-audio-tts-workbench.png)

這是一套專為 **YouTube 長影片配音、雙人 Podcast 與電台節目** 打造的繁體中文網頁操作介面（Gradio WebUI），直連 **Fish Audio 官方Pay-as-yo-go的雲端 API**，提供最新2-12-2026發怖的 `"s3-pro"`, `"drama-3"` 及 `"s3-pro-free"`。

## ✨ 功能

* **📊 雙語時長預估器：** 自動過濾控制標籤，分別計算中文字數與英文單字數（並加計自訂停頓秒數），在實際生成前精準預估總音檔長度。
* **💰 `s3-pro-free` 免費試聽 / `s3-pro` 正式出片切換：** 可先使用免費額度模型（`s3-pro-free`）反覆測試語氣與停頓節奏，確認滿意後再一鍵切換至旗艦模型（`s3-pro`）輸出最終成品，大幅降低 API 試錯成本。
* **⏱️ 精準秒數停頓（`[pause: seconds]`）：** 在講稿中直接寫入停頓標籤（如 `[pause: 1.5]`），後端會自動生成對應秒數的純淨 WAV 靜音幀並無縫拼接，產出即為成品節奏。
* **🧠 長文自動斷句合併：** 針對數千字長文嚴格辨識完整句尾標點（`。`、`！`、`？`、`.`、`!`、`?`）進行切分，避免句子中間截斷導致語氣突兀，同時解決單次 API 請求逾時問題並自動合併為單一完整音檔。
* **🎭 雙角色 Reference ID 接駁語音：** 支援同時設定兩組主播模型 ID，可直接在同一份講稿中編排雙人對談或「旁白＋角色」有聲書並自動無縫接駁。
* **🗂️ 5 組滾動式歷史紀錄暫存：** 自動保留最近 5 次生成的完整合併音檔，方便隨時回聽對比不同版本、防止誤操作覆蓋，同時自動清理過舊暫存不佔空間。

## 🚀 快速開始

1. **下載專案並安裝必要套件：**
   ```bash
   git clone https://github.com/jesuis-K/fish-audio-tts-workbench.git
   cd fish-audio-tts-workbench
   pip install -r requirements.txt
   ```

2. **啟動工作台：**
   ```bash
   python app.py
   ```
Demo:

https://github.com/user-attachments/assets/d17b4703-0572-46e9-aad8-8b660ae7f06f
   
## 🙏 Acknowledgments & Disclaimer（致謝與免責聲明）

* **Attribution:** This project modifies and extends interfaces/APIs from Fish Audio. All core TTS models, APIs, and upstream code belong to their respective authors.
* **API Costs & License:** Users must provide their own Fish Audio API keys (Pay-as-you-go) and are solely responsible for any API usage costs. Commercial usage must comply with Fish Audio's Terms of Service and upstream model licenses (e.g., Apache-2.0 / BSD-3-Clause / CC-BY-NC-SA-4.0).

---

# 🎙️ Fish Audio TTS API Workbench (Traditional Chinese Edition)

A Traditional Chinese web interface (Gradio WebUI) built specifically for **YouTube long-form voiceovers, dual-host podcasts, and radio shows**. It connects directly to the **official Fish Audio Pay-as-you-go Cloud API**, providing the latest models released on 2-12-2026: `"s3-pro"`, `"drama-3"` and `"s3-pro-free"`.

## ✨ Features

* **📊 Bilingual Duration Estimator:** Strips out control tags and calculates Chinese characters and English words separately (plus custom pauses) to accurately predict total audio length before generation.
* **💰 `s3-pro-free` Free Preview / `s3-pro` Final Output Switching:** Repeatedly test vocal tones and pause pacing using the free tier model (`s3-pro-free`), then switch to the flagship model (`s3-pro`) with one click to export the final product, significantly reducing API trial-and-error costs.
* **⏱️ Exact Second Pauses (`[pause: seconds]`):** Write pause tags directly into your script (e.g., `[pause: 1.5]`), and the backend automatically generates pure WAV silence frames of the corresponding duration and stitches them seamlessly, producing ready-to-use pacing.
* **🧠 Sentence-Aware Long-Form Splitting & Merging:** Strictly identifies complete sentence-ending punctuation (`。`, `！`, `？`, `.`, `!`, `?`) to split scripts of thousands of characters, avoiding awkward mid-sentence cutoffs while solving single API request timeouts and automatically merging into a single complete audio file.
* **🎭 Dual-Role Reference ID Voice Stitching:** Supports configuring two host model IDs simultaneously, allowing you to script dual-host dialogues or "narrator + character" audiobooks within the same script with automatic seamless stitching.
* **🗂️ 5-Slot Rolling History Cache:** Automatically retains the 5 most recently generated full merged audio files for easy playback comparison across versions and to prevent accidental overwrites, while automatically cleaning up older caches to save space.

## 🚀 Quick Start

1. **Clone the project and install required packages:**
   ```bash
   git clone https://github.com/jesuis-K/fish-audio-tts-workbench.git
   cd fish-audio-tts-workbench
   pip install -r requirements.txt
   ```

2. **Launch the workbench:**
   ```bash
   python app.py
   ```

## 🙏 Acknowledgments & Disclaimer

* **Attribution:** This project modifies and extends interfaces/APIs from Fish Audio. All core TTS models, APIs, and upstream code belong to their respective authors.
* **API Costs & License:** Users must provide their own Fish Audio API keys (Pay-as-you-go) and are solely responsible for any API usage costs. Commercial usage must comply with Fish Audio's Terms of Service and upstream model licenses (e.g., Apache-2.0 / BSD-3-Clause / CC-BY-NC-SA-4.0).
EOF
