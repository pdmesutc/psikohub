# Yardım istemek: reels paketi

Psikolog hesabı için hazırlanmış dikey (1080x1920) kısa video. **Seslendirme hariç** her şey hazır.

## İçindekiler
| Dosya | Ne işe yarar |
|---|---|
| `out/yardim-istemek.mp4` | Sessiz önizleme: çizimler, altyazı, geçişler ve hafif müzik (tahmini 96 sn). |
| `out/captions.srt` | Altyazı dosyası (CapCut, Instagram vb. için). |
| `scenes/s01.png` … `s16.png` | 16 sahne çizimi. |
| `senaryo.md` | Seslendirme metni, başlık, açıklama ve hashtag önerileri. |
| `sahne-promptlari.md` | Çizimleri yapay zekâ araçlarıyla yenilemek için promptlar. |
| `build_scenes.py`, `sketch.py` | Çizimleri üreten kod. |
| `assemble.py` | Sesi, altyazıyı ve müziği birleştirip MP4 çıkarır. |

## Ses geldikten sonra
1. `senaryo.md` metnini sesli oku/ürettir ve mp3 olarak kaydet.
2. `python3 assemble.py --voice ses.mp3` komutunu çalıştır (müzik sesin altında kısık gelir; kapatmak için `--no-music`).
3. Altyazılar seslendirmenin süresine göre kelime sayısı oranıyla dağıtılır. Kayma olursa `out/captions.srt` dosyasını CapCut'a alıp elle düzeltebilirsin.

Gereksinimler: Python 3, Pillow, numpy, ffmpeg.
