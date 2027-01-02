import asyncio
import math
import subprocess
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import edge_tts

ART = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/08d8c977-bbdc-4a90-8c6b-c3d185bc3e5e")
WORK = ART / "scratch" / "seo_video_2min"
WORK.mkdir(parents=True, exist_ok=True)
OUT_MP4 = Path("/home/antigravity/MB_HK_SEO_Pitch_2Min_Boss_Version.mp4")

VOICE = "zh-HK-WanLungNeural"
RATE = "+20%"
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
if not Path(FONT_PATH).exists():
    for cand in [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]:
        if Path(cand).exists():
            FONT_PATH = cand
            break

# 10 Direct, Data-Driven Hong Kong Executive Business Lines (~10-12s each -> ~1m 55s total)
# ZERO rhetorical questions, ZERO cheesy metaphors, ZERO filler — straight to data, execution, guaranteed deliverables & ROI!
SLIDES = [
    (
        "seo-slide-01.png",
        "呢份方案所有數據，全部由國際權威第三方搜尋數據庫即時抓取，涵蓋香港 Google 搜尋量、競爭對手自然排名同網站權重，並對照博元訊息真實 Google 廣告轉化數據得出結論：官網已有 DR 三十六實力，而對手每月拎走近一萬五千個免費點擊，搶回一成每年已經節省超過三萬三千蚊廣告費。",
        "權威數據基礎：國際權威第三方搜尋數據庫（香港搜尋量／對手排名／權重）× MB 真實廣告數據",
    ),
    (
        "seo-slide-02.png",
        "根據十二月三十號實時市場監測，紅線同紅圈反映最核心嘅發現：公司網站權重已經高過 Value G.B.，但免費自然流量幾乎係零。將自然搜尋結合現有 Google 廣告雙軌運作，可以即時維持查詢量，同時建立免點擊費嘅長遠客源。",
        "數據結論：實測 MB 權重高於對手卻幾乎零自然流量 — 結合現有 SEM 可雙軌拉高回報",
    ),
    (
        "seo-slide-03.png",
        "左邊紅圈數據最直接：Value G.B. 權重只有三十三，低過我哋，但每個月免費流量多十八倍，拎走七百七十二個訪問。右邊紅框反映，我哋有權重但只有四個字有排名，缺口單純係未有對應專頁。",
        "市場證據：ValueGB DR 較低但多 18 倍流量 — MB 欠缺嘅只係針對香港月費嘅專屬頁面",
    ),
    (
        "seo-slide-04.png",
        "為咗將預算集中喺最高回報嘅客群，我哋分析超過二百二十個對手字詞，剔除右下角紅框嘅 eSIM 同旅遊卡無效流量，只鎖定左邊綠框呢十八個高購買意欲嘅香港月費同攜號轉台關鍵字。",
        "精準篩選：剔除 eSIM／旅遊無效流量，集中攻 18 個高轉化香港月費及攜號轉台關鍵字",
    ),
    (
        "seo-slide-05.png",
        "紅框頭三個字：攜號轉台、帶號碼轉台、自選電話號碼上台，競爭難度全部只有一分，最容易短時間上第一頁；再加上綠框最平手機月費計劃同電話 Plan，呢十個字係最快見效嘅主力目標。",
        "最快見效主力：頭 3 字難度僅 KD 1 + 最平手機月費／電話 plan → 優先搶佔第 1 頁",
    ),
    (
        "seo-slide-06.png",
        "紅框最底一行，實名登記現時已經排第十一，第一個月就可以推上頭五即時帶流量。右下角綠框係六個月公開核數指標：目標十二至十五個字上 Google 第一頁，當中六至八個打入頭五位。",
        "公開核數指標：M1 推「實名登記」入頭 5｜M6 目標 12–15 字上第 1 頁（6–8 字入頭 5）",
    ),
    (
        "seo-slide-07.png",
        "我哋嘅執行策略分四項：第一，執靚網站標題同手機速度，確保 Google 清晰收錄；第二，套用 Google 廣告高轉化版面建專頁；第三，按現有廣告真實轉化數據選題；第四，用 DR 三十六同實名登記第一名頁面直接導權重加速排名。",
        "4 項執行策略：① 網站基礎優化 ② 複製高轉化版面建專頁 ③ 按廣告真單數據選題 ④ 善用 DR 36 導流",
    ),
    (
        "seo-slide-08.png",
        "九十日內每個月都有實質產出：第一個月完成網站基礎優化、裝好十八字實時追蹤表、上線頭兩個核心專頁；第二個月新增三個專頁並串連權重做六十日核數；第三個月衝上頭五位並交九十日成效報告。",
        "90 日實質交付：M1 基礎＋追蹤＋2 專頁｜M2 加 3 頁＋Day-60 核數｜M3 衝頭 5＋Day-90 匯報",
    ),
    (
        "seo-slide-09.png",
        "睇左邊紅圈同右邊綠框回報模型：喺現有廣告預算完全不變下，第六個月預計每月增加約五十單免費自然查詢，將整體平均獲客成本拉低三成八，跌到四十二蚊一單，相當於一年節省約三萬三千蚊廣告費。",
        "預期商業回報：廣告預算不變下，M6 預計月增 ~50 單免費查詢，平均獲客成本降 38% 至 HK$42",
    ),
    (
        "seo-slide-10.png",
        "收費與保證方面，推薦紅框 Option B，月費八千八至一萬二蚊。每月百分百保證交付包括三至四個專頁上線、網站維護、十八字實時追蹤表同月度查詢核數；Google 排名受演算法影響唔會亂包第一，但會按公開指標全力衝刺，確認後五個工作天即啟動。",
        "Option B（HK$8.8k–$12k/月）：保證每月交付 3–4 專頁＋追蹤核數｜排名按公開指標透明衝刺",
    ),
]


def make_warm_corporate_bgm(total_sec: float, out_wav: Path, sr: int = 48000):
    """Synthesize a silky, warm Rhodes-like corporate ambient chord bed (zero harshness)."""
    n = int((total_sec + 2.0) * sr)
    t = np.linspace(0, (total_sec + 2.0), n, endpoint=False)
    audio = np.zeros(n, dtype=np.float64)

    # Warm uplifting corporate chord progression (Cmaj9 -> Am9 -> Fmaj9 -> G6), 1 chord per 2.5s (96 BPM feel)
    chords = [
        [261.63, 329.63, 392.00, 493.88, 587.33],  # Cmaj9
        [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [196.00, 246.94, 293.66, 329.63, 392.00],  # G6
    ]
    chord_dur = 2.5
    chord_samples = int(chord_dur * sr)
    num_chords = int(math.ceil(n / chord_samples))

    for i in range(num_chords):
        start = i * chord_samples
        end = min(n, start + chord_samples)
        seg_len = end - start
        lt = np.linspace(0, seg_len / sr, seg_len, endpoint=False)
        # Smooth attack & gentle release envelope (warm electric piano pad feel)
        env = (1.0 - np.exp(-lt * 8.0)) * np.exp(-lt * 0.45)
        # Subtle warm rhythmic shimmer (gentle 8th-note breath)
        shimmer = 0.88 + 0.12 * np.sin(2 * math.pi * 1.6 * lt)
        seg = np.zeros(seg_len, dtype=np.float64)
        freqs = chords[i % len(chords)]
        for j, f in enumerate(freqs):
            w = 0.24 if j == 0 else (0.16 if j < 3 else 0.09)
            # Soft fundamental + gentle warm 2nd harmonic only (no harsh highs)
            seg += w * (np.sin(2 * math.pi * f * lt) + 0.18 * np.sin(2 * math.pi * (f * 2) * lt) * np.exp(-lt * 2.5))
        # Subtle warm bass note an octave down
        bass_f = freqs[0] / 2.0
        seg += 0.22 * np.sin(2 * math.pi * bass_f * lt) * (1.0 - np.exp(-lt * 10.0)) * np.exp(-lt * 0.6)
        audio[start:end] += seg * env * shimmer

    # Normalize gently and apply fade-in (1.2s) & fade-out (2.5s)
    audio = audio / (np.max(np.abs(audio)) + 1e-9) * 0.65
    fi = min(n, int(1.2 * sr))
    fo = min(n, int(2.5 * sr))
    audio[:fi] *= np.linspace(0, 1, fi)
    audio[-fo:] *= np.linspace(1, 0, fo)

    # Stereo subtle width
    left = audio
    right = np.roll(audio, int(0.004 * sr))
    stereo = np.stack([left, right], axis=1)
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
    """Create transparent 1920x1080 overlay with crisp caption pill + progress bar."""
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
    bx = (1920 - bw) // 2
    by = 1080 - bh - 28

    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=16, fill=(15, 23, 42, 228), outline=(139, 14, 123, 195), width=2)
    cy = by + pad_y
    for ln, lw, lh in zip(lines, lws, lhs):
        draw.text(((1920 - lw) // 2, cy), ln, font=font, fill=(255, 255, 255, 255))
        cy += lh + gap

    # Progress bar
    draw.rectangle([0, 1072, 1920, 1080], fill=(226, 232, 240, 210))
    draw.rectangle([0, 1072, int(1920 * (slide_idx + 1) / total_slides), 1080], fill=(139, 14, 123, 255))
    overlay.save(out_png, "PNG")


async def main():
    sem = asyncio.Semaphore(4)
    print("1) Synthesizing 10 punchy WanLung voice clips (+22% energetic pace)...", flush=True)
    await asyncio.gather(*[synth(s[1], WORK / f"s_{i+1:02d}.mp3", sem) for i, s in enumerate(SLIDES)])
    print("   All 10 clips ready!", flush=True)

    clip_paths = []
    total_dur = 0.0
    total_slides = len(SLIDES)

    print("2) Rendering rock-steady crystal-sharp 1080p clips (zero jitter)...", flush=True)
    for i, (png_name, spoken, caption) in enumerate(SLIDES):
        mp3_p = WORK / f"s_{i+1:02d}.mp3"
        ov_p = WORK / f"ov_{i+1:02d}.png"
        clip_p = WORK / f"clip_{i+1:02d}.mp4"
        slide_p = ART / png_name

        dur = get_dur(mp3_p)
        pad_tail = 0.55 if i < total_slides - 1 else 1.2
        seg_dur = dur + pad_tail
        total_dur += seg_dur

        make_caption_overlay(caption, i, total_slides, ov_p)

        # Rock-steady 1080p Lanczos scaling (NO zoompan -> zero pixel jitter) + smooth 0.3s fade-in + crisp subtitle overlay
        filt = (
            f"[0:v]scale=1920:1080:flags=lanczos,setsar=1,fade=t=in:st=0:d=0.30[bg];"
            f"[bg][1:v]overlay=0:0[v]"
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
            "-t", f"{seg_dur:.3f}",
            str(clip_p),
        ], check=True)
        clip_paths.append(clip_p)
        print(f"   Slide {i+1:02d}: {seg_dur:.1f}s", flush=True)

    # Concatenate video+voice track
    concat_txt = WORK / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in clip_paths), encoding="utf-8")
    raw_mp4 = WORK / "raw_voice_only.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "copy", "-c:a", "copy", str(raw_mp4),
    ], check=True)

    # Generate warm corporate BGM & mix subtly (-19 dB under crisp normalized voice)
    print(f"3) Generating warm corporate BGM ({total_dur:.1f}s) and mixing final MP4...", flush=True)
    bgm_wav = WORK / "corporate_bgm.wav"
    make_warm_corporate_bgm(total_dur, bgm_wav)

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_mp4),
        "-i", str(bgm_wav),
        "-filter_complex",
        "[0:a]volume=1.15[v];[1:a]lowpass=f=2400,volume=0.11[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ], check=True)

    final_d = get_dur(OUT_MP4)
    print(f"SUCCESS! 2-Min Boss Pitch saved -> {OUT_MP4} ({OUT_MP4.stat().st_size/(1024*1024):.2f} MB, {final_d:.1f}s = {int(final_d//60)}m {int(final_d%60)}s)", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
