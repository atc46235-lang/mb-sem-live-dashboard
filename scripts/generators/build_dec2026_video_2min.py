import asyncio
import math
import subprocess
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import edge_tts

ART = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/08d8c977-bbdc-4a90-8c6b-c3d185bc3e5e")
WORK = ART / "scratch" / "dec2026_video_2min"
WORK.mkdir(parents=True, exist_ok=True)
OUT_MP4 = Path("/home/antigravity/MB_HK48_SEM_Dec2026_Report_Cantonese_Video.mp4")

VOICE = "zh-HK-WanLungNeural"
RATE = "+20%"
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
if not Path(FONT_PATH).exists():
    for cand in [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]:
        if Path(cand).exists():
            FONT_PATH = cand
            break

# 8 Poised, Executive-Grade Cantonese Briefing Lines (~12-14s each -> ~1m 50s total)
SLIDES = [
    (
        "dec2026-slide-01.png",
        "各位博元訊息管理層好。以下用大約兩分鐘，同大家匯報十二月 Google S.E.M. 表現同埋一月優化方向。",
        "2 分鐘管理層簡報：MB 博元訊息 2026 年 12 月 Google SEM 表現及 2027 年 1 月優化方向",
    ),
    (
        "dec2026-slide-2.png",
        "首先向大家說明，今個月尾轉化數字有所回落、表面單價輕微上升，屬於追蹤校準後嘅正常調整。我哋用 A.I. 全面審計轉換標籤，優化咗過往重複計算嘅情況，令帳戶健康度提升至一百分滿分。",
        "重點說明：月尾數字調整屬追蹤校準後嘅正常現象｜AI 審計優化統計口徑，帳戶評分達 100%",
    ),
    (
        "dec2026-slide-3.png",
        "升級前，系統會將同一位訪客多次點擊提交，以及其他頁面嘅互動一併計入；十二月廿一號完成後端驗證升級之後，統計口徑收窄至百分百確認嘅有效查詢，令日後投放決策更加精準可靠。",
        "追蹤升級：收窄重複觸發及跨頁事件至 1.00x 精準口徑 — 每筆紀錄對應後端確認有效查詢",
    ),
    (
        "dec2026-slide-4.png",
        "同時我哋配合第三方搜尋大數據同 A.I. 優化架構，將廣告細分為四個精準主題組別，長者優惠組點擊率達到廿五點八巴仙，對手轉台組亦已錄得七十一蚊一單嘅有效查詢，整體曝光佔比提升五點三個百分點。",
        "大數據 + AI 優化：4 組精準架構（長者組 25.8% CTR、對手組 HK$71.5）｜曝光佔比 +5.3 pp",
    ),
    (
        "dec2026-slide-5.png",
        "關鍵字方面，「香港手機 Plan」同「電話轉台」表現最突出，單價維持喺四十至五十幾蚊；一月我哋亦已進一步排除大陸號碼、機場及出機優惠等非目標搜尋，將預算更集中投放於高意向客戶。",
        "關鍵字優化：放大「香港手機 plan」(HK$42) 等核心字詞，並排除大陸號碼／機場／iPhone 等非目標字",
    ),
    (
        "dec2026-slide-6.png",
        "採用更精準嘅統計口徑後，我哋亦發現一項重要洞察：十二月下旬潔淨數據顯示，Page B 嘅實際表單完成率較 Page A 高出六成二。因此一月頭兩星期會維持公平測試，累積足夠樣本後再鎖定主力頁面。",
        "數據洞察：精準統計下 Page B 實際轉化率領先 62% — 1 月首 14 日持續公平實測鎖定主力頁",
    ),
    (
        "dec2026-slide-7.png",
        "一月執行路線非常清晰：頭兩星期完成頁面測試，月中將八成預算集中於優勝頁面並轉向精準贏家字，月尾累積足夠純淨樣本後評估限價智能出價，喺維持現有預算之下持續提升轉化效率。",
        "1 月路線圖：W1–2 鎖定優勝頁 → W3 聚焦精準贏家字 → W4 評估限價智能出價（現有預算提升效率）",
    ),
    (
        "dec2026-slide-8.png",
        "最後附上三項獨立於現有 S.E.M. 範圍嘅增值建議：結合香港搜尋大數據展開 S.E.O. 同 G.E.O.，同時搶佔 Google 自然排名同 A.I. 搜尋推薦；有需要亦可代建專屬高轉化網站，進一步提升整體轉化率。多謝各位！",
        "額外增值建議（SEM 以外）：SEO + GEO（AI 搜尋推薦）+ 專屬高轉化網站，全面提升 Conversion Rate",
    ),
]


def make_warm_corporate_bgm(total_sec: float, out_wav: Path, sr: int = 48000):
    n = int((total_sec + 2.0) * sr)
    audio = np.zeros(n, dtype=np.float64)
    chords = [
        [261.63, 329.63, 392.00, 493.88, 587.33],
        [220.00, 261.63, 329.63, 392.00, 493.88],
        [174.61, 220.00, 261.63, 329.63, 392.00],
        [196.00, 246.94, 293.66, 329.63, 392.00],
    ]
    chord_samples = int(2.5 * sr)
    for i in range(int(math.ceil(n / chord_samples))):
        start = i * chord_samples
        end = min(n, start + chord_samples)
        seg_len = end - start
        lt = np.linspace(0, seg_len / sr, seg_len, endpoint=False)
        env = (1.0 - np.exp(-lt * 8.0)) * np.exp(-lt * 0.45)
        shimmer = 0.88 + 0.12 * np.sin(2 * math.pi * 1.6 * lt)
        seg = np.zeros(seg_len, dtype=np.float64)
        freqs = chords[i % len(chords)]
        for j, f in enumerate(freqs):
            w = 0.24 if j == 0 else (0.16 if j < 3 else 0.09)
            seg += w * (np.sin(2 * math.pi * f * lt) + 0.18 * np.sin(2 * math.pi * (f * 2) * lt) * np.exp(-lt * 2.5))
        seg += 0.22 * np.sin(2 * math.pi * (freqs[0] / 2.0) * lt) * (1.0 - np.exp(-lt * 10.0)) * np.exp(-lt * 0.6)
        audio[start:end] += seg * env * shimmer

    audio = audio / (np.max(np.abs(audio)) + 1e-9) * 0.65
    fi, fo = min(n, int(1.2 * sr)), min(n, int(2.5 * sr))
    audio[:fi] *= np.linspace(0, 1, fi)
    audio[-fo:] *= np.linspace(1, 0, fo)
    stereo = np.stack([audio, np.roll(audio, int(0.004 * sr))], axis=1)
    pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


async def synth(text: str, out_mp3: Path, sem: asyncio.Semaphore):
    if out_mp3.exists() and out_mp3.stat().st_size > 5000:
        return
    for attempt in range(1, 20):
        async with sem:
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(out_mp3))
                if out_mp3.exists() and out_mp3.stat().st_size > 5000:
                    return
            except Exception:
                out_mp3.unlink(missing_ok=True)
        await asyncio.sleep(min(1.8, 0.4 + 0.2 * attempt))
    raise RuntimeError(f"TTS failed: {text}")


def get_dur(p: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True
    ).strip())


def make_caption_overlay(caption: str, slide_idx: int, total_slides: int, out_png: Path):
    overlay = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = ImageFont.truetype(FONT_PATH, 31)
    bbox = draw.textbbox((0, 0), caption, font=font)
    tw = bbox[2] - bbox[0]
    lines = [caption]
    if tw > 1700:
        mid = len(caption) // 2
        split_at = mid
        for sep in ["｜", "—", "→", "，", "：", " "]:
            pos = caption.find(sep, max(0, mid - 12), min(len(caption), mid + 14))
            if pos != -1:
                split_at = pos + 1
                break
        lines = [caption[:split_at].strip(), caption[split_at:].strip()]

    lws, lhs = [], []
    for ln in lines:
        b = draw.textbbox((0, 0), ln, font=font)
        lws.append(b[2] - b[0])
        lhs.append(b[3] - b[1])

    pad_x, pad_y, gap = 32, 14, 8
    bw = min(1820, max(lws) + pad_x * 2)
    bh = sum(lhs) + gap * (len(lines) - 1) + pad_y * 2
    bx, by = (1920 - bw) // 2, 1080 - bh - 28

    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=16, fill=(15, 23, 42, 228), outline=(139, 14, 123, 195), width=2)
    cy = by + pad_y
    for ln, lw, lh in zip(lines, lws, lhs):
        draw.text(((1920 - lw) // 2, cy), ln, font=font, fill=(255, 255, 255, 255))
        cy += lh + gap

    draw.rectangle([0, 1072, 1920, 1080], fill=(226, 232, 240, 210))
    draw.rectangle([0, 1072, int(1920 * (slide_idx + 1) / total_slides), 1080], fill=(139, 14, 123, 255))
    overlay.save(out_png, "PNG")


async def main():
    sem = asyncio.Semaphore(4)
    print("1) Synthesizing 8 WanLung Cantonese voice clips (+20% pace)...", flush=True)
    await asyncio.gather(*[synth(s[1], WORK / f"s_{i+1:02d}.mp3", sem) for i, s in enumerate(SLIDES)])
    print("   All 8 voice clips ready!", flush=True)

    clip_paths = []
    total_dur = 0.0
    total_slides = len(SLIDES)

    print("2) Rendering rock-steady crystal-sharp 1080p clips (zero jitter)...", flush=True)
    for i, (png_name, spoken, caption) in enumerate(SLIDES):
        mp3_p, ov_p, clip_p = WORK / f"s_{i+1:02d}.mp3", WORK / f"ov_{i+1:02d}.png", WORK / f"clip_{i+1:02d}.mp4"
        # Handle both 1-digit and 2-digit pdftoppm slide naming
        slide_p = ART / f"dec2026-slide-{i+1:02d}.png"
        if not slide_p.exists():
            slide_p = ART / png_name
        dur = get_dur(mp3_p)
        pad_tail = 0.55 if i < total_slides - 1 else 1.2
        seg_dur = dur + pad_tail
        total_dur += seg_dur

        make_caption_overlay(caption, i, total_slides, ov_p)
        filt = (
            f"[0:v]scale=1920:1080:flags=lanczos,setsar=1,fade=t=in:st=0:d=0.30[bg];[bg][1:v]overlay=0:0[v]"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-framerate", "30", "-t", f"{seg_dur:.3f}", "-i", str(slide_p),
            "-loop", "1", "-framerate", "30", "-t", f"{seg_dur:.3f}", "-i", str(ov_p),
            "-i", str(mp3_p),
            "-filter_complex", filt,
            "-map", "[v]", "-map", "2:a",
            "-af", f"apad=pad_dur={pad_tail:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{seg_dur:.3f}", str(clip_p),
        ], check=True)
        clip_paths.append(clip_p)
        print(f"   Slide {i+1:02d}: {seg_dur:.1f}s", flush=True)

    concat_txt = WORK / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in clip_paths), encoding="utf-8")
    raw_mp4 = WORK / "raw_voice_only.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:v", "copy", "-c:a", "copy", str(raw_mp4)], check=True)

    print(f"3) Generating warm corporate BGM ({total_dur:.1f}s) and mixing final MP4...", flush=True)
    bgm_wav = WORK / "corporate_bgm.wav"
    make_warm_corporate_bgm(total_dur, bgm_wav)

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_mp4), "-i", str(bgm_wav),
        "-filter_complex",
        "[0:a]volume=1.15[v];[1:a]lowpass=f=2400,volume=0.11[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", str(OUT_MP4),
    ], check=True)

    final_d = get_dur(OUT_MP4)
    print(f"SUCCESS! Dec 2026 Report Video saved -> {OUT_MP4} ({OUT_MP4.stat().st_size/(1024*1024):.2f} MB, {final_d:.1f}s = {int(final_d//60)}m {int(final_d%60)}s)", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
