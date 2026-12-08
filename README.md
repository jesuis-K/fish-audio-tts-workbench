
# 🎙️ Fish Audio API Workbench

![Fish Audio TTS Workbench](fish-audio-tts-workbench.png)

A lightweight, user-friendly Python web interface built with Gradio to streamline long-form audio production for YouTube radio content. This project is a customized WebUI built upon **Fish Audio's** Text-to-Speech capabilities.

## 💡 Features

* **Dual-Model Cost Control:** Separates free models (S3-Pro-Free) for tone testing from paid models for final output to optimize API usage costs.
* **Dual-Speaker ID Routing:** Automatically splits dialogue by speaker tags (`<|speaker:0|>`, `<|speaker:1|>`) to assign different cloud voice IDs in one script, overcoming the single-ID limit of the official API.
* **Exact Silence Insertion (`[pause: seconds]`):** Inserts precise millisecond-accurate WAV silence frames directly into the merged audio, eliminating the need for manual post-production cutting.
* **Sentence-Aware Text Splitting:** Automatically splits long scripts only after complete sentences (`。`, `！`, `？`, `.`, `!`, `?`) to prevent API timeouts while keeping vocal tone natural.
* **5-Slot Rolling History:** Automatically retains only the 5 most recent merged WAV files to prevent accidental overwrites without cluttering local storage.


## 🚀 Quick Start
1. Install dependencies:
   pip install -r requirements.txt

2. Run the web application:
   python app.py

## 🙏 Acknowledgments & Attribution
* **Fish Audio:** This project modifies and extends interfaces/APIs from [Fish Audio](https://github.com/fishaudio). All core TTS models, APIs, and original upstream code belong to their respective authors and contributors.

## ⚠️ Disclaimer & License
* **API Usage & Costs:** Users must provide their own Fish Audio API keys. You are solely responsible for any API usage costs incurred while running this tool.
* **License:** This project follows the open-source license terms of the upstream Fish Audio repository (typically Apache-2.0 / BSD-3-Clause / CC-BY-NC-SA-4.0 depending on the specific model/repo used). Please ensure compliance with Fish Audio's terms of service when generating commercial audio.

-

# 🎙️ Fish Audio API 工作台（繁體中文版）

這是一套專為 **YouTube 長影片配音、雙人 Podcast 與電台節目** 打造的繁體中文網頁操作介面（Gradio WebUI），直連 **Fish Audio 官方雲端 API**（。

## ✨ 獨家生產力亮點
* **💰 `s3-pro-free` 免費試聽 / `s3-pro` 正式出片切換：** 可先使用免費額度模型（`s3-pro-free`）反覆測試語氣與停頓節奏，確認滿意後再一鍵切換至旗艦模型（`s3-pro`）輸出最終成品，大幅降低 API 試錯成本。
* **🎭 雙角色 Reference ID 接駁語音：** 支援同時設定兩組主播模型 ID，可直接在同一份講稿中編排雙人對談或「旁白＋角色」有聲書並自動無縫接駁，省去分開生成與進剪輯軟體手動對軌的時間。
* **⏱️ 精準秒數停頓（`[pause: seconds]`）：** 在講稿中直接寫入停頓標籤（如 `[pause: 1.5]`），後端會自動生成對應秒數的純淨 WAV 靜音幀並無縫拼接，產出即為成品節奏。
* **🧠 長文自動斷句合併：** 針對數千字長文嚴格辨識完整句尾標點（`。`、`！`、`？`、`.`、`!`、`?`）進行切分，避免句子中間截斷導致語氣突兀，同時解決單次 API 請求逾時問題並自動合併為單一完整音檔。
* **🗂️ 5 組滾動式歷史紀錄暫存：** 自動保留最近 5 次生成的完整合併音檔，方便隨時回聽對比不同版本、防止誤操作覆蓋，同時自動清理過舊暫存不佔空間。

## 🚀 快速開始
1. 下載專案並安裝必要套件：
   git clone https://github.com/jesuis-K/fish-audio-tts-workbench.git
   cd fish-audio-tts-workbench
   pip install -r requirements.txt

2. 啟動工作台：
   python app.py

## 🙏 Acknowledgments & Disclaimer（致謝與免責聲明）
* **Attribution:** This project modifies and extends interfaces/APIs from [Fish Audio](https://github.com/fishaudio). All core TTS models, APIs, and upstream code belong to their respective authors.
* **API Costs & License:** Users must provide their own Fish Audio API keys (Pay-as-you-go) and are solely responsible for any API usage costs. Commercial usage must comply with Fish Audio's Terms of Service and upstream model licenses (e.g., Apache-2.0 / BSD-3-Clause / CC-BY-NC-SA-4.0).
EOF
