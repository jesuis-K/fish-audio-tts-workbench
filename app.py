import os
import re
import io
import time
import wave
import json
import shutil
import datetime
import requests
import ormsgpack
import gradio as gr

s = chr(47)
CLOUD_API_URL = "https:" + s + s + "api.fish.audio" + s + "v1" + s + "tts"
VOICE_DIR = "saved_voices"
META_FILE = os.path.join(VOICE_DIR, "voices.json")
CONFIG_FILE = "api_config.json"
TEMP_DIR = "temp_history"
MAX_HISTORY = 5

EMOTION_TAGS = {
    "🌸 溫柔輕聲 (soft)": "(soft tone) ",
    "😄 開心笑聲 (laughing)": "(laughing) ",
    "🤫 悄悄耳語 (whispering)": "(whispering) ",
    "😮‍💨 無奈嘆氣 (sighing)": "(sighing) ",
    "🤩 興奮激動 (excited)": "(excited) ",
    "😢 悲傷低落 (sad)": "(sad) ",
    "😠 生氣嚴肅 (angry)": "(angry) ",
    "😲 驚訝意外 (surprised)": "(surprised) ",
    "⏸️ 短停頓 (break)": "(break) ",
    "⏳ 長停頓 (long-break)": "(long-break) ",
    "⏱️ 精準停頓3秒": "[pause: 3] ",
    "🎭 角色 A": "<|speaker:0|> ",
    "🎭 角色 B": "<|speaker:1|> "
}

def load_api_key():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f).get("api_key", "")
        except Exception:
            pass
    return ""

def save_api_key(key):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump({"api_key": key.strip()}, f)
    return "✅ API Key 已自動儲存於本機，下次開啟免重填！"

def count_script_stats(text):
    if not text or not text.strip():
        return "📊 **台詞統計**：中文 `0` 字 ＋ 英文 `0` 單字 ｜ ⏱️ **預估節目時長**：`0` 秒"
    pauses = re.findall(r"\[pause:\s*([0-9]+(?:\.[0-9]+)?)\s*\]", text, flags=re.IGNORECASE)
    total_pause_sec = sum(float(p) for p in pauses)
    clean_text = re.sub(r"<\|speaker:\d+\|>", "", text)
    clean_text = re.sub(r"\[pause:\s*[0-9]+(?:\.[0-9]+)?\s*\]", "", clean_text, flags=re.IGNORECASE)
    clean_text = re.sub(r"\([a-zA-Z\s\-]+\)", "", clean_text)
    
    cjk_chars = re.findall(r"[\u4e00-\u9fff]", clean_text)
    en_words = re.findall(r"[a-zA-Z0-9]+(?:['\-][a-zA-Z0-9]+)*", clean_text)
    cjk_count = len(cjk_chars)
    en_count = len(en_words)
    
    total_est_sec = (cjk_count / 3.8) + (en_count / 2.4) + total_pause_sec
    mins = int(total_est_sec // 60)
    secs = int(total_est_sec % 60)
    time_str = f"{mins} 分 {secs} 秒" if mins > 0 else f"{secs} 秒"
    return f"📊 **台詞統計**：中文 `{cjk_count}` 字 ＋ 英文 `{en_count}` 單字（總字元 `{len(text)}`） ｜ ⏱️ **預估節目時長**：約 `{time_str}`（含停頓 `{total_pause_sec:.1f}` 秒）"

def append_tag(current_text, tag_label):
    tag_code = EMOTION_TAGS.get(tag_label, "")
    if current_text and not current_text.endswith((" ", "\n")):
        new_text = current_text + " " + tag_code
    else:
        new_text = current_text + tag_code
    return new_text, count_script_stats(new_text)

def load_voices():
    if not os.path.exists(META_FILE):
        return {}
    with open(META_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def get_dropdown_choices(is_speaker_b=False):
    voices = list(load_voices().keys())
    if is_speaker_b:
        return ["🚫 不指定（單人模式 / 自動分配）"] + voices
    return ["🎲 隨機自然音色（或直接貼上官網主播 ID）"] + voices

def save_voice_preset(name, ref_id, audio_path, ref_text):
    if not name.strip():
        raise gr.Error("請輸入角色名稱（例如：官網知性女聲）！")
    os.makedirs(VOICE_DIR, exist_ok=True)
    voices = load_voices()
    if ref_id and ref_id.strip():
        voices[name.strip()] = {"type": "id", "ref_id": ref_id.strip(), "audio": None, "text": ""}
    elif audio_path is not None and ref_text.strip():
        safe_name = "".join(c for c in name if c.isalnum() or c in ("_", "-", " ")).strip() or "voice"
        dest_wav = os.path.join(VOICE_DIR, f"{safe_name}.wav")
        shutil.copy(audio_path, dest_wav)
        voices[name.strip()] = {"type": "audio", "ref_id": "", "audio": dest_wav, "text": ref_text.strip()}
    else:
        raise gr.Error("請填寫「官網主播 ID」，或者上傳參考音檔並填寫對應文字！")

    with open(META_FILE, "w", encoding="utf-8") as f:
        json.dump(voices, f, ensure_ascii=False, indent=2)
    return (
        gr.update(choices=get_dropdown_choices(False), value=name.strip()),
        gr.update(choices=get_dropdown_choices(True)),
        f"✅ 已成功將「{name.strip()}」存入角色庫！"
    )

def on_select_preset(choice):
    voices = load_voices()
    if choice in voices:
        item = voices[choice]
        return item.get("ref_id", ""), item.get("audio", None), item.get("text", "")
    return "", None, ""

def split_text_smartly(text, max_chars=2000):
    parts = re.split(r"\[pause:\s*([0-9]+(?:\.[0-9]+)?)\s*\]", text, flags=re.IGNORECASE)
    tasks = []
    current_spk_id = 0

    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            p_sec = float(part)
            if p_sec > 0:
                tasks.append(("pause", p_sec, 0))
        else:
            block = part.strip()
            if not block:
                continue
            # 先依 <|speaker:0|> 或 <|speaker:1|> 切分不同角色區塊
            spk_chunks = re.split(r"(<\|speaker:\d+\|>)", block)
            for chunk in spk_chunks:
                chunk = chunk.strip()
                if not chunk:
                    continue
                m = re.match(r"^<\|speaker:(\d+)\|>$", chunk)
                if m:
                    current_spk_id = int(m.group(1))
                    continue
                sentences = re.split(r"([。！？!?\n]+)", chunk)
                merged_sents = []
                for i in range(0, len(sentences), 2):
                    s_txt = sentences[i]
                    s_punct = sentences[i+1] if i+1 < len(sentences) else ""
                    combined = (s_txt + s_punct).strip()
                    if combined:
                        merged_sents.append(combined)
                buf = ""
                for sent in merged_sents:
                    if buf and (len(buf) + len(sent) > max_chars):
                        tasks.append(("audio", buf, current_spk_id))
                        tasks.append(("pause", 0.35, 0))
                        buf = sent
                    else:
                        buf = f"{buf} {sent}".strip() if buf else sent
                if buf:
                    tasks.append(("audio", buf, current_spk_id))

    if tasks and tasks[-1][0] == "pause" and tasks[-1][1] == 0.35:
        tasks.pop()
    return tasks

def call_cloud_tts_api(api_key, text_segment, spk_id, ref_id_a, ref_id_b, audio_a, text_a, audio_b, text_b, model_ver, temperature, top_p):
    payload = {
        "text": text_segment,
        "format": "wav",
        "temperature": temperature,
        "top_p": top_p
    }
    target_ref_id = ref_id_b.strip() if (spk_id == 1 and ref_id_b and ref_id_b.strip()) else (ref_id_a.strip() if ref_id_a else "")
    if target_ref_id:
        payload["reference_id"] = target_ref_id
    else:
        references = []
        if spk_id == 1 and audio_b is not None:
            with open(audio_b, "rb") as f:
                references.append({"audio": f.read(), "text": text_b.strip()})
        elif audio_a is not None:
            with open(audio_a, "rb") as f:
                references.append({"audio": f.read(), "text": text_a.strip()})
        if references:
            payload["references"] = references

    headers = {
        "Authorization": f"Bearer {api_key.strip()}",
        "Content-Type": "application/msgpack",
        "model": model_ver
    }
    res = requests.post(
        CLOUD_API_URL,
        data=ormsgpack.packb(payload),
        headers=headers,
        timeout=180
    )
    if res.status_code != 200:
        raise gr.Error(f"Fish Audio 官方 API 回傳錯誤 ({res.status_code})：{res.text}")
    return res.content

def get_wav_duration(wav_path):
    with wave.open(wav_path, "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())

def get_history_list():
    if not os.path.exists(TEMP_DIR):
        return []
    items = []
    for d in sorted(os.listdir(TEMP_DIR), reverse=True):
        full_d = os.path.join(TEMP_DIR, d)
        info_p = os.path.join(full_d, "info.json")
        if os.path.isdir(full_d) and os.path.exists(info_p):
            try:
                with open(info_p, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                items.append((meta.get("label", d), d))
            except Exception:
                pass
    return items

def enforce_rolling_limit():
    if not os.path.exists(TEMP_DIR):
        return
    dirs = sorted([d for d in os.listdir(TEMP_DIR) if os.path.isdir(os.path.join(TEMP_DIR, d))], reverse=True)
    for old_d in dirs[MAX_HISTORY:]:
        shutil.rmtree(os.path.join(TEMP_DIR, old_d), ignore_errors=True)

def load_history_record(folder_id):
    if not folder_id:
        return None, None, "🟢 **狀態：暫存區目前無紀錄**"
    target_dir = os.path.join(TEMP_DIR, folder_id)
    if not os.path.exists(target_dir):
        return None, None, "⚠️ **狀態：該筆暫存紀錄已被新紀錄覆蓋**"
    wavs = [os.path.join(target_dir, f) for f in os.listdir(target_dir) if f.endswith(".wav")]
    if not wavs:
        return None, None, "⚠️ **狀態：找不到音訊檔案**"
    play_path = wavs[0]
    dur = get_wav_duration(play_path)
    return play_path, play_path, f"📂 **已載入完整合併版 WAV**（音檔總長：`{dur:.1f}` 秒 ｜ 點擊下方檔案下載）"

def synthesize(api_key, model_ver, text, ref_id_a, ref_id_b, audio_a, text_a, audio_b, text_b, max_chars, temperature, top_p):
    if not api_key or not api_key.strip():
        raise gr.Error("請先在上方貼上你的 Fish Audio 官方 API Key！")
    if not text.strip():
        raise gr.Error("請輸入要轉換成語音的文字！")
    if audio_a is not None and not text_a.strip():
        raise gr.Error("使用本地參考音檔 A 時，請務必填寫「角色 A 參考音檔對應文字」！")
    if audio_b is not None:
        if audio_a is None:
            raise gr.Error("若要上傳角色 B 的本地音檔，請先設定角色 A 的本地音檔！")
        if not text_b.strip():
            raise gr.Error("使用本地參考音檔 B 時，請務必填寫「角色 B 參考音檔對應文字」！")

    start_time = time.time()
    tasks = split_text_smartly(text, max_chars=int(max_chars))
    audio_tasks = [t for t in tasks if t[0] == "audio"]
    total_segs = len(audio_tasks)

    if total_segs == 0:
        raise gr.Error("未偵測到有效台詞文字，請檢查輸入內容！")

    folder_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    session_dir = os.path.join(TEMP_DIR, folder_id)
    os.makedirs(session_dir, exist_ok=True)

    yield None, None, gr.update(), f"⏳ **狀態：正在透過雲端高速引擎生成（共 `{total_segs}` 小段），請稍候...**"

    try:
        wav_params = None
        merged_frames = bytearray()
        done_segs = 0

        for item_type, data, spk_id in tasks:
            if item_type == "audio":
                done_segs += 1
                preview = re.sub(r"<\|speaker:\d+\|>|\([a-zA-Z\s\-]+\)", "", data).strip()[:14]
                yield None, None, gr.update(), f"⏳ **狀態：正在雲端生成第 `{done_segs} / {total_segs}` 段**（「{preview}...」）"

                wav_bytes = call_cloud_tts_api(
                    api_key, data, spk_id, ref_id_a, ref_id_b, audio_a, text_a, audio_b, text_b, model_ver, temperature, top_p
                )
                with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
                    if wav_params is None:
                        wav_params = wf.getparams()
                    merged_frames.extend(wf.readframes(wf.getnframes()))
            elif item_type == "pause" and wav_params is not None:
                silence_frames = int(wav_params.framerate * float(data))
                bytes_per_frame = wav_params.nchannels * wav_params.sampwidth
                merged_frames.extend(b"\x00" * (silence_frames * bytes_per_frame))

        snippet = re.sub(r"<\|speaker:\d+\|>|\([a-zA-Z\s\-]+\)|\[pause:[^\]]+\]", "", text).strip()[:14]
        safe_snip = "".join(c for c in snippet if c.isalnum() or c in ("_", "-", " ")).strip() or "radio"
        full_path = os.path.join(session_dir, f"FULL_{folder_id}_{safe_snip}.wav")

        with wave.open(full_path, "wb") as out_wf:
            out_wf.setparams(wav_params)
            out_wf.writeframes(bytes(merged_frames))

        time_label = datetime.datetime.now().strftime("%H:%M:%S")
        with open(os.path.join(session_dir, "info.json"), "w", encoding="utf-8") as f:
            json.dump({"label": f"[{time_label}] {snippet}... ({total_segs}段合併)"}, f, ensure_ascii=False)
        enforce_rolling_limit()

        hist_choices = get_history_list()
        elapsed = time.time() - start_time
        total_dur = get_wav_duration(full_path)

        yield (
            full_path,
            full_path,
            gr.update(choices=hist_choices, value=folder_id),
            f"✅ **狀態：全部完成！**（雲端耗時 `{elapsed:.1f}` 秒 ｜ 完整音長 `{total_dur:.1f}` 秒 ｜ 已存入暫存區並保留最近 5 個完整檔）"
        )

    except gr.Error as ge:
        shutil.rmtree(session_dir, ignore_errors=True)
        yield None, None, gr.update(), f"⚠️ **狀態：操作提示 — {str(ge)}**"
        raise
    except Exception as e:
        shutil.rmtree(session_dir, ignore_errors=True)
        yield None, None, gr.update(), f"❌ **狀態：生成發生錯誤 — {str(e)}**"
        raise gr.Error(f"生成失敗：{str(e)}")

init_hist = get_history_list()
init_hist_val = init_hist[0][1] if init_hist else None

with gr.Blocks(title="Fish Audio 雲端 API 工作台", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎙️ Fish Audio 官方雲端 API 工作台")
    gr.Markdown("採用 Pay-as-you-go 按量計費 | 支援官網所有主播 ID、長文自動分段合併、最多暫存 5 個完整 WAV")

    with gr.Accordion("🔑 Fish Audio API Key 與模型設定（首次貼上後自動記住）", open=True):
        with gr.Row():
            api_key_in = gr.Textbox(
                value=load_api_key(),
                label="Fish Audio API Key",
                placeholder="請貼上你的 API Key...",
                type="password",
                scale=3
            )
            model_ver_in = gr.Dropdown(
                choices=["drama-3", "s3-pro", "s3-pro-free"],
                value="drama-3",
                label="官方雲端模型（推薦最新模型 s3-Pro）",
                scale=1
            )
            save_key_btn = gr.Button("💾 記住 API Key", scale=1)
        key_status_md = gr.Markdown("")

    with gr.Row():
        with gr.Column(scale=2):
            with gr.Row():
                preset_a = gr.Dropdown(
                    choices=get_dropdown_choices(False),
                    value="🎲 隨機自然音色（或直接貼上官網主播 ID）",
                    label="🎭 角色 A (<|speaker:0|>) 預設音色"
                )
                preset_b = gr.Dropdown(
                    choices=get_dropdown_choices(True),
                    value="🚫 不指定（單人模式 / 自動分配）",
                    label="🎭 角色 B (<|speaker:1|>) 預設音色（雙人本地參考音檔用）"
                )

            with gr.Row():
                ref_id_a_in = gr.Textbox(
                    label="🌐 角色 A (<|speaker:0|>) Reference ID（貼上 32 位主播或專屬 Clone ID）",
                    placeholder="例如：8ef4a238714b45718ce0424330918902"
                )
                ref_id_b_in = gr.Textbox(
                    label="🌐 角色 B (<|speaker:1|>) Reference ID（雙人對話用，單人可留空）",
                    placeholder="可貼上第二位主播的 32 位 ID"
                )

            gr.Markdown("**✨ 一鍵插入語氣、停頓與多角色提示詞：**")
            with gr.Row():
                tag_buttons = [gr.Button(label, size="sm") for label in list(EMOTION_TAGS.keys())[:7]]
            with gr.Row():
                tag_buttons += [gr.Button(label, size="sm") for label in list(EMOTION_TAGS.keys())[7:]]

            text_in = gr.Textbox(
                label="電台台詞腳本（支援任意長文貼上，背景自動分段極速生成並合併成 1 個完整 WAV）",
                placeholder="雙人或單人電台範例：\n(soft tone) 歡迎收聽今晚的深夜電台。 [pause: 2.5]\n(laughing) 今晚我們準備了一個非常精彩的故事！",
                lines=7
            )
            word_count_md = gr.Markdown("📊 **台詞統計**：中文 `0` 字 ＋ 英文 `0` 單字 ｜ ⏱️ **預估節目時長**：`0` 秒")

            with gr.Accordion("🎤 本地參考音檔設定 ／ 將目前設定存入「角色庫」", open=False):
                with gr.Row():
                    with gr.Column():
                        audio_a_in = gr.Audio(label="角色 A 本地參考音檔 (5~15秒)", type="filepath")
                        text_a_in = gr.Textbox(label="角色 A 參考音檔文字", lines=2)
                    with gr.Column():
                        audio_b_in = gr.Audio(label="角色 B 本地參考音檔（選填）", type="filepath")
                        text_b_in = gr.Textbox(label="角色 B 參考音檔文字", lines=2)
                gr.Markdown("---")
                with gr.Row():
                    voice_name_in = gr.Textbox(label="將「上方官網 ID」或「角色 A 本地音檔」存成常用角色名稱", placeholder="例如：官網知性女主持、我的專屬男聲", scale=2)
                    save_btn = gr.Button("💾 儲存到角色庫", scale=1)
                save_status = gr.Markdown("")

            with gr.Accordion("⚙️ 自動切片長度與語氣參數", open=False):
                max_chars_in = gr.Slider(500, 3000, value=2000, step=100, label="單段最大字數上限（推薦 2000 字，兼顧語氣連貫與穩定防超時）")
                temp_in = gr.Slider(0.1, 1.0, value=0.7, step=0.05, label="情緒起伏 (Temperature)")
                top_p_in = gr.Slider(0.1, 1.0, value=0.7, step=0.05, label="穩定度 (Top-P)")

            btn = gr.Button("🚀 立即透過雲端生成完整音訊", variant="primary", size="lg")

        with gr.Column(scale=1):
            history_dropdown = gr.Dropdown(
                choices=init_hist,
                value=init_hist_val,
                label="🕒 暫存區紀錄（僅保留最近 5 個完整合併版 WAV，超過自動覆蓋最舊）"
            )
            audio_out = gr.Audio(label="完整合併版試聽播放器", type="filepath")
            status_box = gr.Markdown("🟢 **狀態：系統就緒，請貼上 API Key 與台詞後點擊生成**")
            file_out = gr.File(label="📥 完整合併版 WAV 下載（需要請點擊下載保存）")

    save_key_btn.click(fn=save_api_key, inputs=api_key_in, outputs=key_status_md)
    text_in.change(fn=count_script_stats, inputs=text_in, outputs=word_count_md)
    for b in tag_buttons:
        b.click(fn=append_tag, inputs=[text_in, b], outputs=[text_in, word_count_md])
    preset_a.change(fn=on_select_preset, inputs=preset_a, outputs=[ref_id_a_in, audio_a_in, text_a_in])
    preset_b.change(fn=on_select_preset, inputs=preset_b, outputs=[ref_id_b_in, audio_b_in, text_b_in])
    save_btn.click(fn=save_voice_preset, inputs=[voice_name_in, ref_id_a_in, audio_a_in, text_a_in], outputs=[preset_a, preset_b, save_status])
    history_dropdown.change(fn=load_history_record, inputs=history_dropdown, outputs=[audio_out, file_out, status_box])
    btn.click(
        fn=synthesize,
        inputs=[api_key_in, model_ver_in, text_in, ref_id_a_in, ref_id_b_in, audio_a_in, text_a_in, audio_b_in, text_b_in, max_chars_in, temp_in, top_p_in],
        outputs=[audio_out, file_out, history_dropdown, status_box]
    )

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, inbrowser=True)
