#!/usr/bin/env python3
"""Sahneleri + altyazıyı + müziği birleştirip dikey (1080x1920) MP4 üretir.

Kullanım:
  python3 assemble.py                       # sessiz önizleme (tahmini süre, sadece müzik)
  python3 assemble.py --voice ses.mp3       # gerçek seslendirmeyle (süre sese göre ayarlanır)
  python3 assemble.py --voice ses.mp3 --no-music

Altyazılar kelime sayısına göre dağıtılır; seslendirme bittiğinde captions.srt dosyasını
CapCut/Instagram'a aktarıp elle de ince ayar yapabilirsin.
"""
import argparse, json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# (sahne dosyası, [cümleler], pencere ayarı)  pencere: (genişlik, üst y) -> çıkış 1080x1920'ye ölçeklenir
SCENES = [
    ("s01", ["Deniz üç gündür ateşler içinde yatıyordu.", "Telefonu elindeydi, rehberde onlarca isim vardı."]),
    ("s02", ["Ama kimseyi aramadı.", "Çünkü Deniz için yardım istemek, borç almak gibiydi."]),
    ("s03", ["Küçükken Deniz bir şey istediğinde hep aynı cevabı almıştı:", "Şimdi sırası mı?"]),
    ("s04", ["Yavaş yavaş şunu öğrendi:", "ihtiyaç duymak, başkasını yormaktır."]),
    ("s05", ["Zihnindeki filtre şöyle çalışıyordu:", "Sorun çıkarmazsam sevilirim."]),
    ("s06", ["Can'ın çocukluğu başkaydı.", "Dizi yaralandığında koşarak gelmişler.", "İstediğin zaman söyle demişler."]),
    ("s07", ["Can'ın filtresi:", "İhtiyacım olması normal.", "Sorabilirim."]),
    ("s08", ["Bir akşam Can yazdı:", "Bir şeye ihtiyacın var mı?", "İstersen çorba getireyim."]),
    ("s09", ["Can bunu sevgiyle sormuştu.", "Deniz'in zihni ise şunu duydu:", "Durumum belli oluyor. Yük oldum."]),
    ("s10", ["Deniz yazdı:", "Yok, iyiyim, hiç gerek yok."]),
    ("s11", ["Can bir daha sormadı.", "Hayır cevabına saygı gösterdi."]),
    ("s12", ["Deniz bunu demek ki önemli değilim diye okudu.", "İkisi de birbirini korumak istedi.", "İkisi de yalnız kaldı."]),
    ("s13", ["Bazı insanlar güçlü oldukları için değil,", "yardım isteyince ne olduğunu bildikleri için sessiz kalır."]),
    ("s14", ["Sen en son ne zaman iyiyim dedin, ama değildin?"]),
    ("s15", ["O cümleyi söyleyen, bugünkü yetişkin halin değil.", "Hiç yardım görmeyen o küçük çocuk."]),
    ("s16", ["Ona şunu söyleyebilirsin:", "artık sormak güvenli."]),
]
WIDE = {"s09": 1000, "s12": 1000, "s13": 1000}   # tam genişlik gerektiren sahneler
CAP_Y = 1430


def chunks(sentence, maxw=3):
    words = sentence.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w[-1] in ".?!:,":
            out.append(" ".join(cur)); cur = []
    if cur:
        if out and len(cur) == 1 and len(out[-1].split()) < maxw:
            out[-1] += " " + cur[0]
        else:
            out.append(" ".join(cur))
    return out


def build_timeline(total):
    items = []   # (scene_idx, text, weight)
    for si, (_, sents) in enumerate(SCENES):
        for s in sents:
            ch = chunks(s)
            for i, t in enumerate(ch):
                wgt = len(t) + (7 if (i == len(ch) - 1) else 2)
                items.append((si, t, wgt))
    lead, tail = 0.5, 1.3
    span = total - lead - tail
    tw = sum(w for _, _, w in items)
    t = lead
    tl = []
    for si, text, w in items:
        d = span * w / tw
        tl.append({"scene": si, "text": text, "start": t, "end": t + d})
        t += d
    return tl


def ffprobe_dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode().strip())


def music(path, dur, level=0.18):
    sr = 44100
    n = int(dur * sr)
    out = np.zeros((n, 2), np.float32)
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    beat = 60 / 62
    t = 0.0; k = 0
    while t < dur:
        ch = chords[(k // 8) % 4]
        f = ch[[0, 1, 2, 1][k % 4]] * (0.5 if k % 8 == 0 else 1)
        L = int(2.4 * sr)
        tt = np.arange(L) / sr
        env = np.exp(-tt * 1.8) * (1 - np.exp(-tt * 60))
        sig = (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * 2 * f * tt) + .12 * np.sin(2 * np.pi * 3 * f * tt)) * env
        i0 = int(t * sr); i1 = min(n, i0 + L)
        pan = .4 + .2 * math.sin(k)
        out[i0:i1, 0] += sig[:i1 - i0] * (1 - pan); out[i0:i1, 1] += sig[:i1 - i0] * pan
        t += beat / 2; k += 1
    # yumuşak pad
    tt = np.arange(n) / sr
    for ci in range(4):
        pass
    fade = np.minimum(1, np.minimum(tt / 2.0, (dur - tt) / 2.5))[:, None]
    out = out * fade
    out *= level / max(1e-6, np.abs(out).max())
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((out * 32767).astype(np.int16).tobytes())


def caption_img(text):
    f = ImageFont.truetype(FONT, 60)
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + 90, th + 64
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=36, fill=(38, 34, 34, 225))
    ImageDraw.Draw(im).text((pw // 2, ph // 2 - bb[1] // 2 + 2), text, font=f, fill=(255, 255, 255, 255), anchor="mm")
    return im


def view(img, name, p):
    """Ken Burns: p 0..1. Çıkış 1080x1920."""
    wide = WIDE.get(name)
    w0 = wide or 1000
    w1 = w0 * .92
    w = w0 + (w1 - w0) * p
    h = w * H / W
    top0 = 40 if not wide else 30
    top = top0 + 50 * p
    left = (W - w) / 2
    box = (left, top, left + w, top + h)
    return img.resize((W, H), Image.BICUBIC, box=box)


def srt_time(t):
    ms = int(t * 1000)
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice"); ap.add_argument("--out", default=os.path.join(HERE, "out", "yardim-istemek.mp4"))
    ap.add_argument("--no-music", action="store_true"); ap.add_argument("--est", type=float, default=96.0)
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    total = ffprobe_dur(a.voice) + 1.0 if a.voice else a.est
    tl = build_timeline(total)
    with open(os.path.join(HERE, "out", "captions.srt"), "w", encoding="utf-8") as f:
        for i, c in enumerate(tl, 1):
            f.write(f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{c['text']}\n\n")
    # sahne aralıkları
    bounds = []
    for si in range(len(SCENES)):
        cs = [c for c in tl if c["scene"] == si]
        bounds.append((0.0 if si == 0 else cs[0]["start"], total if si == len(SCENES) - 1 else [c for c in tl if c["scene"] == si + 1][0]["start"]))
    imgs = [Image.open(os.path.join(HERE, "scenes", n + ".png")).convert("RGB") for n, _ in SCENES]
    caps = {c["text"] + str(i): caption_img(c["text"]) for i, c in enumerate(tl)}
    # ses
    mus = os.path.join(HERE, "out", "music.wav")
    audio_inputs, afilter = [], None
    if not a.no_music:
        music(mus, total, .22 if not a.voice else .12)
    inputs = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    amap = []
    if a.voice and not a.no_music:
        inputs += ["-i", a.voice, "-i", mus]
        afilter = ["-filter_complex", "[1:a]volume=1.0,apad[v];[2:a]volume=0.55[m];[v][m]amix=inputs=2:duration=longest:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
    elif a.voice:
        inputs += ["-i", a.voice]; afilter = ["-map", "0:v", "-map", "1:a"]
    elif not a.no_music:
        inputs += ["-i", mus]; afilter = ["-map", "0:v", "-map", "1:a"]
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + (afilter or []) + ["-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", a.out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nframes = int(total * FPS)
    cur = None; FADE = .3
    for fi in range(nframes):
        t = fi / FPS
        si = max(i for i, (s, e) in enumerate(bounds) if s <= t + 1e-9)
        s, e = bounds[si]
        p = min(1, max(0, (t - s) / max(.1, e - s)))
        fr = view(imgs[si], SCENES[si][0], p)
        if si > 0 and t - s < FADE:
            ps, pe = bounds[si - 1]
            prev = view(imgs[si - 1], SCENES[si - 1][0], 1.0)
            fr = Image.blend(prev, fr, (t - s) / FADE)
        # altyazı
        for i, c in enumerate(tl):
            if c["start"] <= t < c["end"]:
                cim = caps[c["text"] + str(i)]
                k = min(1, (t - c["start"]) / .12)
                if k < 1:
                    cim = cim.copy(); cim.putalpha(cim.split()[3].point(lambda v: int(v * k)))
                fr = fr.convert("RGBA"); fr.alpha_composite(cim, ((W - cim.width) // 2, CAP_Y - cim.height // 2)); fr = fr.convert("RGB")
                break
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    print("bitti:", a.out, f"({total:.1f} sn)")


if __name__ == "__main__":
    main()
