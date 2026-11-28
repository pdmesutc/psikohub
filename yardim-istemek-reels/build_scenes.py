"""16 sahneyi çizer -> scenes/s01.png ... s16.png  (1080x1920, kalem/pastel çizim tarzı)."""
import math, sys
from sketch import *

NIGHT = (212, 214, 228)
WARMBG = (248, 230, 204)


def ground(c, y, col=(228, 210, 182)):
    c.d.rectangle([0, y, W, H], fill=col + (255,))
    c.line([(0, y), (W, y)], w=5)


def star(c, cx, cy, r, fill=(244, 200, 80)):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * .45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    c.blob(pts, fill=fill, w=5)


def scribble(c, x0, y, x1, n=2, gap=34, col=(150, 140, 150)):
    for i in range(n):
        xe = x1 - (i % 2) * 60
        c.line([(x0, y + i * gap), ((x0 + xe) / 2, y + i * gap - 5), (xe, y + i * gap)], w=7, col=col, passes=1)


def s01():
    c = Canvas(NIGHT, 11)
    c.moon(880, 190, 74)
    for x, y in ((760, 120), (960, 300), (700, 260), (610, 90), (990, 100)):
        star(c, x, y, 16, (250, 236, 170))
    # yatak
    c.rect(100, 900, 980, 1110, fill=BROWN, w=6, hatch=(90, 60, 40))
    c.rect(90, 640, 150, 1110, fill=BROWN, w=6)
    c.rect(130, 790, 960, 930, fill=CREAM, r=20, w=6)
    c.rect(150, 720, 380, 830, fill=(255, 255, 255), r=40, w=5)
    # saç + kafa
    c.ell(268, 745, 104, 98, fill=AUBURN, w=6, hatch=(60, 30, 20))
    c.ell(270, 760, 82, 86, fill=SKIN, w=6)
    c.face(275, 772, 82, "sleepy")
    c.rect(215, 692, 340, 730, fill=(240, 248, 250), r=10, w=4)   # ıslak bez
    # battaniye
    c.rect(330, 780, 960, 970, fill=TEAL, r=30, w=6, hatch=(30, 60, 70))
    for x in (480, 640, 800):
        c.line([(x, 800), (x - 10, 950)], w=4, passes=1, col=(60, 110, 110))
    # kol + telefon
    c.line([(400, 830), (480, 740), (540, 700)], w=34, col=TEAL, passes=1)
    c.ell(545, 695, 24, 24, fill=SKIN, w=4)
    c.phone(520, 560, 630, 740)
    # düşünce balonu + bavul
    c.thought(640, 330, 320, 195, (400, 650))
    c.suitcase(640, 350, 240)
    c.line([(540, 440), (540, 470)], w=5); c.line([(740, 440), (740, 470)], w=5)
    c.save("scenes/s01.png")


def s02():
    c = Canvas(NIGHT, 12)
    c.glow(540, 700, 520, (190, 215, 255), 90)
    c.phone(250, 180, 830, 1180, glow=False)
    cols = [PINK, (140, 180, 220), (160, 200, 150), (240, 190, 120), (190, 160, 210), (140, 200, 200), (230, 160, 140), (170, 170, 190)]
    for i in range(8):
        y = 270 + i * 110
        c.ell(330, y + 30, 36, 36, fill=cols[i], w=4)
        scribble(c, 392, y + 18, 700 - (i % 3) * 50, n=1)
        c.line([(280, y + 78), (800, y + 78)], w=2, col=(210, 210, 220), passes=1)
    # başparmak (donmuş)
    c.ell(790, 1010, 60, 95, fill=SKIN, w=6)
    c.ell(790, 940, 50, 40, fill=SKIN, w=6, outline=False)
    c.line([(740, 960), (800, 930)], w=4, passes=1)
    c.ell(880, 900, 11, 18, fill=(150, 200, 235), w=2, outline=False)
    c.ell(900, 960, 9, 15, fill=(150, 200, 235), w=2, outline=False)
    # borç gibi bavul
    c.suitcase(150, 1090, 190)
    c.save("scenes/s02.png")


def s03():
    c = Canvas(WARMBG, 13)
    ground(c, 1150)
    # kapı ve oda
    c.rect(560, 200, 1010, 1150, fill=(252, 226, 150), w=7)
    c.glow(790, 660, 360, WARM, 120)
    c.person(830, 1146, 760, hair=(110, 110, 120), top=(130, 130, 145), pants=(100, 100, 115), style="short", face="neutral", flip=-1)
    # kapı kanadı (kısmen kapalı)
    c.blob([(560, 200), (720, 250), (720, 1100), (560, 1150)], fill=BROWN, w=7, hatch=(80, 55, 40))
    c.ell(680, 700, 14, 14, fill=(210, 180, 100), w=3)
    c.person(300, 1130, 520, hair=AUBURN, top=TEAL, pants=GREY, style="wavy", face="sad", kid=True, arm_l=(-.05, .25), arm_r=(.12, .24))
    c.speech(140, 280, 440, 420, (330, 560))
    c.text((290, 350), "...", 90)
    c.save("scenes/s03.png")


def s04():
    c = Canvas(WARMBG, 14)
    ground(c, 1150)
    c.person(380, 1130, 560, hair=AUBURN, top=TEAL, pants=GREY, style="wavy", face="sad", kid=True, arm_l=(-.02, .26), arm_r=(.02, .26))
    c.thought(700, 400, 290, 190, (480, 700))
    star(c, 700, 400, 100)
    c.line([(610, 320), (790, 490)], w=14, col=RED, passes=1)
    c.line([(790, 320), (610, 490)], w=14, col=RED, passes=1)
    # yük
    c.suitcase(760, 1050, 170)
    c.save("scenes/s04.png")


def s05():
    c = Canvas(WARMBG, 15)
    ground(c, 1150)
    c.person(380, 1140, 780, hair=AUBURN, top=TEAL, pants=GREY, style="wavy", face="worry", arm_l=(-.06, .30), arm_r=(.06, .30))
    c.thought(660, 330, 330, 215, (470, 620))
    c.heart(660, 300, 160, PINK)
    c.padlock(660, 360, 230, closed=True)
    c.save("scenes/s05.png")


def bike(c, x, y, s=1.0, col=RED):
    r = 85 * s
    for cx in (x - 150 * s, x + 150 * s):
        c.ell(cx, y, r, r, fill=None, w=8)
        c.ell(cx, y, 8, 8, fill=INK, w=2)
    c.line([(x - 150 * s, y), (x - 20 * s, y - 100 * s), (x + 150 * s, y)], w=9, col=col)
    c.line([(x - 20 * s, y - 100 * s), (x + 110 * s, y - 100 * s), (x + 150 * s, y)], w=9, col=col)
    c.line([(x + 110 * s, y - 100 * s), (x + 130 * s, y - 150 * s)], w=7)


def s06():
    c = Canvas((240, 236, 214), 16)
    ground(c, 1150, (200, 222, 176))
    c.ell(880, 210, 80, 80, fill=(252, 224, 120), w=4)
    bike(c, 430, 1100, .9)
    c.person(330, 1120, 470, hair=BLACK_H, top=MUSTARD, pants=GREY, style="short", face="sad", kid=True, sit=True, arm_l=(-.06, .24), arm_r=(.10, .20))
    c.rect(290, 1000, 330, 1030, fill=(255, 220, 190), w=3)   # yara bandı
    # koşan ebeveynler
    c.person(700, 1140, 760, hair=(90, 60, 50), top=PINK, pants=(190, 120, 140), style="long", face="warm", skirt=True, arm_l=(-.28, .08), arm_r=(.06, .28), flip=-1)
    c.person(860, 1140, 800, hair=BLACK_H, top=NAVY, pants=BLUE_N, style="short", face="warm", arm_l=(-.30, .06), arm_r=(.05, .28), flip=-1)
    c.heart(580, 560, 70)
    c.heart(780, 380, 56, PINK)
    c.save("scenes/s06.png")


def door(c, cx, y0, y1, w, open_=True):
    c.rect(cx - w / 2, y0, cx + w / 2, y1, fill=(252, 226, 150), w=7)
    if open_:
        c.blob([(cx - w / 2, y0), (cx - w / 2 - w * .45, y0 + 40), (cx - w / 2 - w * .45, y1 - 40), (cx - w / 2, y1)], fill=BROWN, w=7, hatch=(80, 55, 40))


def s07():
    c = Canvas(WARMBG, 17)
    ground(c, 1150)
    c.glow(540, 700, 520, WARM, 90)
    c.person(380, 1140, 780, hair=BLACK_H, top=MUSTARD, pants=BLUE_N, style="short", face="smile", arm_l=(-.07, .30), arm_r=(.07, .30))
    c.thought(720, 340, 330, 225, (500, 640))
    door(c, 680, 200, 490, 130)
    c.padlock(830, 380, 130, closed=False)
    c.glow(680, 350, 140, WARM, 140)
    c.save("scenes/s07.png")


def s08():
    c = Canvas(WARMBG, 18)
    ground(c, 1150, (214, 196, 170))
    c.rect(700, 250, 960, 600, fill=(210, 230, 245), w=7)      # pencere
    c.line([(830, 250), (830, 600)], w=5); c.line([(700, 425), (960, 425)], w=5)
    c.person(380, 1140, 780, hair=BLACK_H, top=MUSTARD, pants=BLUE_N, style="short", face="smile", arm_l=(-.07, .30), arm_r=(.16, -.08))
    c.phone(500, 560, 600, 760)
    # çorba
    c.ell(820, 1010, 150, 28, fill=(150, 150, 160), w=5)
    c.rect(670, 900, 970, 1010, fill=(170, 170, 180), r=30, w=6, hatch=(80, 80, 90))
    c.ell(820, 905, 150, 28, fill=(226, 130, 70), w=5)
    for x in (770, 830, 890):
        c.line([(x, 860), (x + 18, 810), (x - 6, 760), (x + 14, 710)], w=6, col=(200, 190, 190), passes=1)
    c.speech(90, 110, 470, 270, (330, 400))
    scribble(c, 140, 160, 420, n=2)
    c.heart(560, 330, 54)
    c.save("scenes/s08.png")


def s09():
    c = Canvas(WARMBG, 19)
    # üst panel
    c.rect(60, 120, 1020, 640, fill=(252, 238, 210), w=6, r=18)
    c.person(260, 620, 470, hair=BLACK_H, top=MUSTARD, pants=BLUE_N, style="short", face="smile", arm_l=(-.07, .30), arm_r=(.12, .06))
    c.speech(430, 170, 900, 330, (400, 360))
    scribble(c, 480, 215, 850, n=2)
    c.heart(840, 400, 90)
    # alt panel
    c.rect(60, 680, 1020, 1200, fill=(222, 222, 236), w=6, r=18)
    c.person(260, 1180, 470, hair=AUBURN, top=TEAL, pants=GREY, style="wavy", face="worry", arm_l=(-.06, .30), arm_r=(.06, .30))
    c.thought(700, 880, 280, 130, (400, 1000))
    for dx, dy, k in ((-.5, .1, .5), (-.1, -.2, .6), (.4, .1, .55)):
        c.ell(700 + dx * 280, 880 + dy * 130, 130 * k + 40, 70 * k + 30, fill=(110, 110, 130), w=4)
    c.suitcase(800, 1050, 110)
    c.save("scenes/s09.png")


def s10():
    c = Canvas(NIGHT, 20)
    ground(c, 1150, (200, 200, 218))
    c.person(330, 1140, 760, hair=AUBURN, top=TEAL, pants=GREY, style="wavy", face="fake", arm_l=(-.06, .30), arm_r=(.15, -.04))
    c.phone(470, 640, 570, 840)
    c.speech(560, 200, 1010, 340, (600, 520), fill=(236, 236, 242))
    scribble(c, 610, 250, 950, n=1)
    c.speech(540, 420, 1010, 540, (560, 640), fill=(190, 226, 190))
    scribble(c, 590, 480, 900, n=1, col=(90, 130, 90))
    # titrek çizgiler
    c.line([(300, 1060), (330, 1070), (310, 1085)], w=4, passes=1, col=(120, 120, 140))
    c.save("scenes/s10.png")


def s11():
    c = Canvas(NIGHT, 21)
    ground(c, 1150, (200, 200, 218))
    c.person(540, 1140, 800, hair=BLACK_H, top=MUSTARD, pants=BLUE_N, style="short", face="sad", arm_l=(-.20, .22), arm_r=(.20, .22))
    # kapı yarı kapalı (saygı)
    c.rect(780, 400, 1010, 1150, fill=(252, 226, 150), w=7)
    c.blob([(780, 400), (900, 440), (900, 1100), (780, 1150)], fill=BROWN, w=7, hatch=(80, 55, 40))
    c.phone(150, 860, 250, 1060, glow=False)
    c.speech(120, 220, 520, 360, (300, 520))
    scribble(c, 170, 260, 440, n=2, gap=34)
    c.save("scenes/s11.png")


def s12():
    c = Canvas((60, 70, 110), 22)
    c.d.rectangle([0, 0, W, H], fill=(46, 58, 100, 255))
    c.moon(880, 190, 70)
    for x, y in ((140, 130), (380, 220), (620, 110), (980, 330), (240, 340)):
        star(c, x, y, 14, (250, 236, 170))
    c.rect(40, 420, 1040, 1180, fill=(96, 84, 100), w=7, hatch=(40, 30, 50))
    for x0 in (120, 650):
        c.rect(x0, 540, x0 + 300, 940, fill=(252, 218, 130), w=7)
        c.glow(x0 + 150, 740, 230, WARM, 90)
        c.line([(x0 + 150, 540), (x0 + 150, 940)], w=5)
    # siluetler
    c.person(270, 930, 330, hair=(70, 40, 30), top=(70, 110, 110), pants=(70, 70, 80), style="wavy", face="sad", kid=False, sit=False, arm_l=(-.05, .28), arm_r=(.05, .28))
    c.person(800, 930, 330, hair=BLACK_H, top=(180, 140, 60), pants=(70, 70, 90), style="short", face="sad", arm_l=(-.05, .28), arm_r=(.05, .28))
    c.save("scenes/s12.png")


def s13():
    c = Canvas(PAPER, 23)
    c.text((200, 360), "“", 340, col=INK, font="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
    lines = ["Bazı insanlar güçlü", "oldukları için değil,", "yardım isteyince ne", "olduğunu bildikleri", "için sessiz kalır."]
    for i, s in enumerate(lines):
        c.text((540, 520 + i * 105), s, 78, col=INK, font="/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf")
    c.text((880, 1030), "”", 340, col=INK, font="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
    c.save("scenes/s13.png")


def s14():
    c = Canvas(PAPER, 24)
    ground(c, 1150, (232, 214, 190))
    c.person(540, 1140, 840, hair=BLACK_H, top=(70, 62, 70), pants=(70, 62, 70), style="short", face="neutral", arm_l=(-.06, .30), arm_r=(.06, .30))
    c.text((250, 420), "SEN", 120, col=INK, font="/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf")
    c.line([(330, 470), (420, 540), (470, 600)], w=6)
    c.text((830, 420), "?", 340, col=RED, font="/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf")
    c.thought(790, 700, 130, 80, (660, 790))
    c.padlock(790, 700, 80, closed=True)
    c.save("scenes/s14.png")


def s15():
    c = Canvas(PAPER, 25)
    ground(c, 1150, (232, 214, 190))
    c.person(660, 1140, 840, hair=BLACK_H, top=(70, 62, 70), pants=(70, 62, 70), style="short", face="sad", arm_l=(-.16, .22), arm_r=(.07, .30))
    c.person(300, 1140, 470, hair=AUBURN, top=TEAL, pants=GREY, style="wavy", face="sad", kid=True, arm_l=(.04, .24), arm_r=(.15, .17))
    c.suitcase(225, 1085, 90)
    c.glow(470, 800, 300, WARM, 70)
    c.save("scenes/s15.png")


def s16():
    c = Canvas(WARMBG, 26)
    c.glow(540, 650, 560, (255, 230, 150), 150)
    for i in range(14):
        a = math.radians(-180 + i * 180 / 13)
        c.line([(540 + 330 * math.cos(a), 700 + 330 * math.sin(a)), (540 + 520 * math.cos(a), 700 + 520 * math.sin(a))], w=6, col=(236, 190, 90), passes=1)
    c.padlock(540, 760, 420, closed=False)
    c.heart(540, 480, 90, PINK)
    ground(c, 1150)
    c.person(380, 1140, 480, hair=AUBURN, top=TEAL, pants=GREY, style="wavy", face="smile", kid=True, arm_l=(-.02, .26), arm_r=(.16, .12))
    c.person(700, 1140, 780, hair=BLACK_H, top=(70, 62, 70), pants=(70, 62, 70), style="short", face="warm", arm_l=(-.18, .20), arm_r=(.07, .30))
    c.save("scenes/s16.png")


if __name__ == "__main__":
    only = sys.argv[1:]
    for k, f in sorted(globals().items()):
        if k.startswith("s") and k[1:].isdigit() and callable(f) and (not only or k in only):
            f(); print("ok", k)
