"""Kalem/pastel çizim tarzı çizim yardımcıları (Pillow). Her şey 1080x1920 tuvale çizilir."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
INK = (58, 48, 44)
PAPER = (244, 232, 214)

# Palet
TEAL = (88, 150, 150); MUSTARD = (226, 176, 74); AUBURN = (150, 80, 52)
BLACK_H = (44, 38, 40); SKIN = (240, 200, 168); GREY = (128, 128, 140)
RED = (196, 84, 76); WARM = (252, 214, 130); NAVY = (70, 84, 120)
BLUE_N = (46, 58, 96); CREAM = (250, 240, 222); BROWN = (150, 108, 76)
PINK = (232, 150, 160); GREEN = (122, 164, 118)

rnd = random.Random(7)


def paper(tint=PAPER, seed=1):
    r = np.random.RandomState(seed)
    base = np.ones((H, W, 3), np.float32) * np.array(tint, np.float32)
    n = r.normal(0, 4.5, (H // 3, W // 3)).astype(np.float32)
    n = np.array(Image.fromarray(n).resize((W, H), Image.BICUBIC))
    g = r.normal(0, 2.5, (H, W)).astype(np.float32)
    base += (n + g)[..., None]
    # vinyet
    yy, xx = np.mgrid[0:H, 0:W]
    v = ((xx - W / 2) ** 2 / (W / 1.25) ** 2 + (yy - H / 2) ** 2 / (H / 1.25) ** 2)
    base *= (1 - 0.13 * np.clip(v, 0, 1.4))[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")


def _j(p, a):
    return (p[0] + rnd.uniform(-a, a), p[1] + rnd.uniform(-a, a))


def wob(pts, amp=1.6, step=22):
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(d / step))
        for i in range(n):
            t = i / n
            out.append(_j((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), amp))
    out.append(_j(pts[-1], amp))
    return out


class Canvas:
    def __init__(self, tint=PAPER, seed=1):
        self.im = paper(tint, seed)
        self.d = ImageDraw.Draw(self.im, "RGBA")

    # --- temel ---
    def line(self, pts, w=6, col=INK, passes=2, amp=1.6):
        for _ in range(passes):
            q = wob(pts, amp)
            self.d.line(q, fill=col + (235,), width=w, joint="curve")
            for p in (q[0], q[-1]):
                self.d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=col + (235,))

    def blob(self, pts, fill=None, outline=True, w=6, hatch=None, alpha=255):
        if fill is not None:
            self.d.polygon(wob(pts + [pts[0]], 1.2), fill=fill + (alpha,))
        if hatch:
            self._hatch(pts, hatch)
        if outline:
            self.line(pts + [pts[0]], w=w)

    def _hatch(self, pts, col, sp=16):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, x1, y0, y1 = int(min(xs)) - 5, int(max(xs)) + 5, int(min(ys)) - 5, int(max(ys)) + 5
        bw, bh = x1 - x0, y1 - y0
        if bw <= 0 or bh <= 0:
            return
        mask = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(mask).polygon([(p[0] - x0, p[1] - y0) for p in pts], fill=255)
        lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        for k in range(-bh, bw, sp):
            ld.line([(k, bh), (k + bh * .8, 0)], fill=col + (60,), width=2)
        a = np.minimum(np.array(lay.split()[3]), np.array(mask))
        lay.putalpha(Image.fromarray(a))
        self.im.alpha_composite(lay, (x0, y0))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def ell(self, cx, cy, rx, ry, fill=None, w=6, outline=True, hatch=None, alpha=255):
        pts = []
        for i in range(36):
            a = 2 * math.pi * i / 36
            k = 1 + rnd.uniform(-0.018, 0.018)
            pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
        self.blob(pts, fill, outline, w, hatch, alpha)

    def rect(self, x0, y0, x1, y1, fill=None, w=6, r=0, outline=True, hatch=None, alpha=255):
        if r:
            pts = []
            for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
                for i in range(7):
                    a = math.radians(a0 + 90 * i / 6)
                    pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        else:
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        self.blob(pts, fill, outline, w, hatch, alpha)

    def glow(self, cx, cy, r, col=WARM, a=150):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,))
        lay = lay.filter(ImageFilter.GaussianBlur(r / 2.2))
        self.im.alpha_composite(lay)
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def text(self, xy, s, size=60, col=INK, font="/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf", anchor="mm"):
        from PIL import ImageFont
        self.d.text(xy, s, font=ImageFont.truetype(font, size), fill=col + (255,), anchor=anchor)

    # --- nesneler ---
    def thought(self, cx, cy, rx, ry, tail_to):
        """Düşünce balonu: büyük bulut + küçük baloncuklar."""
        for dx, dy, k in ((-0.55, 0.1, .55), (-0.25, -0.35, .62), (0.2, -0.4, .64), (0.58, -0.05, .56), (0.3, 0.3, .6), (-0.2, 0.32, .6), (0, 0, .75)):
            self.ell(cx + dx * rx, cy + dy * ry, rx * k, ry * k, fill=(252, 247, 238), w=5, outline=False)
        for dx, dy, k in ((-0.55, 0.1, .55), (-0.25, -0.35, .62), (0.2, -0.4, .64), (0.58, -0.05, .56), (0.3, 0.3, .6), (-0.2, 0.32, .6)):
            pass
        self.ell(cx, cy, rx, ry, fill=None, w=5)
        # küçük baloncuklar
        sx, sy = cx, cy + ry
        tx, ty = tail_to
        for i, r in enumerate((26, 18, 11)):
            t = (i + 1) / 4
            self.ell(sx + (tx - sx) * t, sy + (ty - sy) * t, r, r, fill=(252, 247, 238), w=4)

    def speech(self, x0, y0, x1, y1, tail, fill=(252, 247, 238)):
        self.rect(x0, y0, x1, y1, fill=fill, r=34, w=5)
        tx, ty = tail
        mx = (x0 + x1) / 2
        self.d.polygon([(mx - 22, y1 - 3), (mx + 22, y1 - 3), (tx, ty)], fill=fill + (255,))
        self.line([(mx - 22, y1), (tx, ty), (mx + 22, y1)], w=5)

    def heart(self, cx, cy, s, col=RED, w=5):
        pts = []
        for i in range(40):
            t = 2 * math.pi * i / 40
            x = 16 * math.sin(t) ** 3
            y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append((cx + x * s / 17, cy + y * s / 17))
        self.blob(pts, fill=col, w=w)

    def padlock(self, cx, cy, s, closed=True, col=(190, 150, 70)):
        # kanca
        if closed:
            self.line([(cx - .30 * s, cy - .05 * s), (cx - .30 * s, cy - .42 * s), (cx - .15 * s, cy - .62 * s), (cx + .15 * s, cy - .62 * s), (cx + .30 * s, cy - .42 * s), (cx + .30 * s, cy - .05 * s)], w=int(s * .09))
        else:
            self.line([(cx - .30 * s, cy - .05 * s), (cx - .30 * s, cy - .50 * s), (cx - .15 * s, cy - .72 * s), (cx + .10 * s, cy - .74 * s), (cx + .24 * s, cy - .62 * s), (cx + .26 * s, cy - .46 * s)], w=int(s * .09))
        self.rect(cx - .45 * s, cy - .05 * s, cx + .45 * s, cy + .55 * s, fill=col, r=int(.08 * s), w=6, hatch=(120, 90, 40))
        self.ell(cx, cy + .22 * s, .07 * s, .07 * s, fill=INK, w=2)
        self.line([(cx, cy + .26 * s), (cx, cy + .40 * s)], w=int(s * .05))

    def suitcase(self, cx, cy, s, col=BROWN):
        self.line([(cx - .18 * s, cy - .35 * s), (cx - .18 * s, cy - .52 * s), (cx + .18 * s, cy - .52 * s), (cx + .18 * s, cy - .35 * s)], w=7)
        self.rect(cx - .5 * s, cy - .35 * s, cx + .5 * s, cy + .35 * s, fill=col, r=int(.06 * s), w=6, hatch=(90, 60, 40))
        self.line([(cx - .5 * s, cy), (cx + .5 * s, cy)], w=4)
        self.rect(cx - .06 * s, cy - .06 * s, cx + .06 * s, cy + .08 * s, fill=(210, 180, 100), w=3)

    def phone(self, x0, y0, x1, y1, screen=(250, 250, 252), glow=True):
        if glow:
            self.glow((x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) * .9, (200, 220, 255), 70)
        self.rect(x0, y0, x1, y1, fill=(60, 60, 72), r=22, w=5)
        self.rect(x0 + 10, y0 + 14, x1 - 10, y1 - 14, fill=screen, r=14, w=2)

    def moon(self, cx, cy, r):
        self.ell(cx, cy, r, r, fill=(250, 236, 170), w=4)
        self.ell(cx + r * .45, cy - r * .1, r * .85, r * .85, fill=(46, 58, 96), w=1, outline=False)

    # --- insanlar ---
    def person(self, x, feet, h, hair=BLACK_H, top=TEAL, pants=GREY, style="short", face="neutral",
               arm_l=(-.13, .30), arm_r=(.13, .30), kid=False, sit=False, flip=1, legs_apart=.05, skin=SKIN, skirt=False):
        """x: gövde merkezi, feet: ayak y, h: toplam boy. Kollar omuzdan (dx,dy) boy birimi."""
        hr = h * (.17 if kid else .115)       # kafa yarıçapı
        body_h = h * (.30 if kid else .34)
        leg_h = h - 2 * hr - body_h - (0 if kid else 0)
        if sit:
            leg_h *= .5
        sh_y = feet - leg_h - body_h          # omuz hattı
        hip_y = feet - leg_h
        bw = h * (.11 if kid else .10)
        head_y = sh_y - hr * .95
        # bacaklar
        la = (x - h * legs_apart - bw * .35, feet)
        ra = (x + h * legs_apart + bw * .35, feet)
        if sit:
            self.line([(x - bw * .3, hip_y), (x - bw * .3 + h * .16 * flip, hip_y + 4), (x - bw * .3 + h * .16 * flip, feet)], w=int(h * .035), col=INK)
            self.line([(x + bw * .3, hip_y), (x + bw * .3 + h * .16 * flip, hip_y + 4), (x + bw * .3 + h * .16 * flip, feet)], w=int(h * .035), col=INK)
        elif skirt:
            self.line([(x - bw * .35, hip_y), la], w=int(h * .03))
            self.line([(x + bw * .35, hip_y), ra], w=int(h * .03))
        else:
            for sgn, a in ((-1, la), (1, ra)):
                self.blob([(x + sgn * bw * .05, hip_y), (x + sgn * bw * .72, hip_y), (a[0] + sgn * bw * .25, feet - 14), (a[0] - sgn * bw * .25, feet - 14)], fill=pants, w=5, hatch=INK)
        # ayakkabı
        if not sit:
            for a in (la, ra):
                self.ell(a[0] + 8 * flip, feet - 6, h * .045, h * .022, fill=(92, 70, 60), w=4)
        # gövde
        top_pts = [(x - bw, sh_y), (x + bw, sh_y), (x + bw * 1.12, hip_y + 6), (x - bw * 1.12, hip_y + 6)]
        if skirt:
            top_pts = [(x - bw, sh_y), (x + bw, sh_y), (x + bw * 1.15, sh_y + body_h * .55), (x - bw * 1.15, sh_y + body_h * .55)]
            self.blob([(x - bw * 1.05, sh_y + body_h * .5), (x + bw * 1.05, sh_y + body_h * .5), (x + bw * 1.5, hip_y + leg_h * .35), (x - bw * 1.5, hip_y + leg_h * .35)], fill=pants, w=5, hatch=INK)
        self.blob(top_pts, fill=top, w=6, hatch=(60, 50, 60))
        # kollar
        for sgn, (dx, dy) in ((-1, arm_l), (1, arm_r)):
            sx, sy = x + sgn * bw * .95, sh_y + h * .03
            ex, ey = sx + dx * h, sy + dy * h
            self.line([(sx, sy), ((sx + ex) / 2 + sgn * 6, (sy + ey) / 2), (ex, ey)], w=int(h * .05), col=top, passes=1)
            self.ell(ex, ey, h * .026, h * .026, fill=skin, w=4)
        # boyun + kafa
        self.line([(x, sh_y - 4), (x, sh_y - hr * .3)], w=int(h * .04), col=skin, passes=1)
        # saç arka
        if style == "long":
            self.blob([(x - hr * 1.15, head_y - hr * .2), (x - hr * 1.3, head_y + hr * 2.0), (x + hr * 1.3, head_y + hr * 2.0), (x + hr * 1.15, head_y - hr * .2)], fill=hair, w=5, hatch=(30, 20, 20))
        self.ell(x, head_y, hr, hr * 1.06, fill=skin, w=6)
        # saç ön
        if style in ("short", "wavy"):
            pts = [(x - hr * 1.05, head_y + hr * .05)]
            for i in range(9):
                a = math.pi + math.pi * i / 8
                k = 1.08 + (0.07 if style == "wavy" and i % 2 else 0)
                pts.append((x + hr * k * math.cos(a), head_y + hr * 1.06 * k * math.sin(a) + hr * .02))
            pts.append((x + hr * 1.05, head_y + hr * .05))
            pts += [(x + hr * .55, head_y - hr * .35), (x, head_y - hr * .5), (x - hr * .6, head_y - hr * .28)]
            self.blob(pts, fill=hair, w=5, hatch=(20, 14, 14))
        elif style == "long":
            pts = [(x - hr * 1.1, head_y + hr * .6), (x - hr * 1.05, head_y - hr * .4), (x, head_y - hr * 1.15), (x + hr * 1.05, head_y - hr * .4), (x + hr * 1.1, head_y + hr * .6),
                   (x + hr * .5, head_y - hr * .45), (x - hr * .1, head_y - hr * .62), (x - hr * .7, head_y - hr * .3)]
            self.blob(pts, fill=hair, w=5, hatch=(20, 14, 14))
        self.face(x + hr * .08 * flip, head_y + hr * .12, hr, face)

    def face(self, x, y, hr, kind):
        e = hr * .38
        for sx in (-1, 1):
            ex = x + sx * e
            if kind in ("sleepy", "closed"):
                self.line([(ex - hr * .16, y - hr * .02), (ex, y + hr * .06), (ex + hr * .16, y - hr * .02)], w=4, passes=1)
            else:
                self.ell(ex, y, hr * .075, hr * .10, fill=INK, w=2, outline=False)
        if kind in ("sad", "worry", "sleepy"):
            self.line([(x - hr * .3, y + hr * .46), (x, y + hr * .38), (x + hr * .3, y + hr * .46)], w=4, passes=1)
            sgn = 1
            self.line([(x - e - hr * .2, y - hr * .30), (x - e + hr * .2, y - hr * .40)], w=4, passes=1) if kind == "worry" else None
            self.line([(x + e + hr * .2, y - hr * .30), (x + e - hr * .2, y - hr * .40)], w=4, passes=1) if kind == "worry" else None
        elif kind in ("smile", "warm"):
            self.line([(x - hr * .3, y + hr * .32), (x, y + hr * .50), (x + hr * .3, y + hr * .32)], w=4, passes=1)
        elif kind == "fake":
            self.line([(x - hr * .32, y + hr * .38), (x, y + hr * .46), (x + hr * .32, y + hr * .38)], w=4, passes=1)
            self.ell(x + hr * .78, y + hr * .1, hr * .08, hr * .14, fill=(150, 200, 235), w=2, outline=False)
        else:
            self.line([(x - hr * .2, y + hr * .42), (x + hr * .2, y + hr * .42)], w=4, passes=1)
        if kind == "sleepy":
            self.ell(x - hr * .55, y + hr * .25, hr * .22, hr * .12, fill=(240, 150, 140), w=1, outline=False, alpha=140)
            self.ell(x + hr * .55, y + hr * .25, hr * .22, hr * .12, fill=(240, 150, 140), w=1, outline=False, alpha=140)
        # allık
        if kind in ("smile", "warm"):
            for sx in (-1, 1):
                self.ell(x + sx * hr * .62, y + hr * .3, hr * .2, hr * .11, fill=(240, 150, 140), w=1, outline=False, alpha=120)

    def save(self, path):
        self.im.convert("RGB").save(path, quality=95)
