#!/usr/bin/env python3
"""Draw the five new R3B card scenes programmatically, AT SLOT RATIO.

Every scene is drawn on a 417x162 canvas (3x the 139x54 card art slot) so
nothing is lost to a band crop: big shapes, few figures, bold anchors that
survive the 256px thumbnail. Deterministic (no random, no time, no network).
Re-run: python3 tools/draw_scenes.py  -> writes assets/scene-*.png

Scenes:
  tianwen  - probe sampling asteroid Kamo'oalewa (touch-and-go, 03:59 UTC)
  machado  - convoy on a road in Lara, crowd at the roadside (Venezuela)
  manutd   - Old Trafford scoreboard "3-1" + celebrating players (Man Utd)
  errol    - Rome hospital + ambulance (Errol Musk in ICU, Policlinico)
  nauru    - Pacific island + arriving plane + health-check clipboard
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "assets")
W, H = 417, 162

F_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size):
    return ImageFont.truetype(F_B, size)


def save(name, img):
    p = os.path.join(OUT, "scene-%s.png" % name)
    img.save(p, optimize=True)
    print("wrote %s %d bytes" % (p, os.path.getsize(p)))


def sky(img, top, bottom):
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)],
               fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return d


def figure(d, x, y, h, shirt, skin=(232, 190, 150), pants=(30, 30, 40)):
    """One big simple standing figure: head + torso + legs. h = total px."""
    r = h * 0.11
    d.ellipse([x - r, y - h, x + r, y - h + 2 * r], fill=skin)          # head
    d.rounded_rectangle([x - h * 0.16, y - h + 2 * r, x + h * 0.16,
                         y - h * 0.42], radius=4, fill=shirt)          # torso
    d.rectangle([x - h * 0.15, y - h * 0.42, x - h * 0.02, y], fill=pants)
    d.rectangle([x + h * 0.02, y - h * 0.42, x + h * 0.15, y], fill=pants)


def riyadh():
    img = Image.new("RGB", (W, H), (60, 80, 140))
    d = sky(img, (74, 102, 168), (150, 130, 170))
    # dusk stars, sparse
    for (x, y, r) in [(30, 18, 2), (90, 30, 2), (390, 20, 2), (330, 44, 2)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240))
    # HUGE interceptor explosion, centre-top: the anchor that must read
    cx, cy = 215, 62
    for (r, col) in [(52, (255, 120, 30)), (40, (255, 160, 50)),
                     (28, (255, 205, 90)), (16, (255, 240, 180))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    # sparks radiating out
    for (x2, y2) in [(150, 30), (280, 28), (140, 62), (290, 66), (165, 100),
                     (265, 102), (215, 8), (215, 116), (180, 22), (250, 20)]:
        d.line([(cx, cy), (x2, y2)], fill=(255, 170, 60), width=3)
    # missile trail, diagonal upper right
    d.line([(cx + 20, cy - 14), (400, 6)], fill=(255, 140, 40), width=10)
    d.line([(cx + 20, cy - 14), (400, 6)], fill=(255, 200, 100), width=4)
    # interceptor missile, small, near the blast
    d.polygon([(180, 78), (200, 70), (204, 78), (184, 86)], fill=(230, 230, 230))
    # skyline, mid-blue with many lit windows (keeps the scene bright)
    for (x, w, h) in [(0, 42, 62), (46, 30, 84), (80, 36, 70), (120, 28, 92),
                      (152, 40, 66), (260, 30, 88), (294, 38, 72),
                      (336, 30, 96), (370, 47, 64)]:
        d.rectangle([x, 162 - h, x + w, 162], fill=(52, 68, 110))
        for wy in range(162 - h + 6, 156, 10):
            for wx in range(x + 5, x + w - 4, 9):
                if (wx * 7 + wy * 3) % 5:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 205, 90))
    # Kingdom-Centre-style tower, left, with its lit arch
    d.rectangle([46, 40, 76, 162], fill=(52, 68, 110))
    d.polygon([(46, 40), (76, 40), (68, 78), (54, 78)], fill=(255, 220, 130))
    save("riyadh", img)


# ---------------------------------------------------------------- tianwen
def tianwen():
    img = Image.new("RGB", (W, H), (38, 78, 122))
    d = sky(img, (52, 96, 140), (120, 165, 205))
    # stars
    for (x, y, r) in [(30, 20, 2), (90, 40, 2), (150, 16, 3), (210, 30, 2),
                      (300, 18, 2), (360, 44, 3), (390, 14, 2), (60, 70, 2),
                      (250, 55, 2), (330, 70, 2)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240))
    # sun glow top right
    d.ellipse([330, -30, 430, 70], fill=(255, 214, 130))
    d.ellipse([350, -10, 410, 50], fill=(255, 236, 180))
    # big asteroid, bottom left, lit warm grey-beige
    d.ellipse([-70, 70, 260, 210], fill=(176, 158, 128))
    d.ellipse([-40, 78, 240, 190], fill=(198, 182, 152))
    for (x, y, r) in [(40, 120, 12), (110, 145, 16), (170, 115, 9),
                      (80, 155, 7), (200, 140, 11)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 132, 104))
    # probe: gold body + dish + legs, touching down on the asteroid
    d.polygon([(300, 60), (352, 60), (344, 96), (308, 96)], fill=(212, 160, 60))
    d.rectangle([306, 52, 346, 62], fill=(240, 200, 90))
    d.ellipse([300, 30, 352, 58], fill=(230, 230, 230))  # dish
    d.ellipse([318, 38, 334, 54], fill=(160, 160, 170))
    d.line([(310, 96), (296, 122)], fill=(220, 220, 220), width=4)
    d.line([(342, 96), (356, 122)], fill=(220, 220, 220), width=4)
    d.line([(326, 96), (326, 124)], fill=(220, 220, 220), width=4)
    # sampling arm reaching the surface + dust puff
    d.line([(326, 96), (300, 128)], fill=(255, 255, 255), width=3)
    for (x, y, r) in [(288, 132, 8), (304, 138, 6), (272, 138, 5)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 205, 175))
    d.text((18, 12), "KAMO'OALEWA", font=font(16), fill=(255, 255, 255))
    save("tianwen", img)


# ---------------------------------------------------------------- machado
def machado():
    img = Image.new("RGB", (W, H), (135, 190, 225))
    d = sky(img, (150, 200, 235), (205, 225, 240))
    d.ellipse([350, 8, 400, 58], fill=(255, 240, 180))  # sun
    # green hills
    d.polygon([(0, 110), (120, 62), (240, 105), (340, 70), (417, 100),
               (417, 162), (0, 162)], fill=(96, 160, 92))
    d.polygon([(0, 130), (150, 95), (300, 128), (417, 105), (417, 162),
               (0, 162)], fill=(70, 135, 70))
    # road, bottom, perspective
    d.polygon([(120, 162), (180, 108), (250, 108), (330, 162)],
              fill=(70, 70, 78))
    d.line([(208, 162), (212, 108)], fill=(255, 220, 80), width=3)
    # convoy: one big white car centre, second car behind
    d.rounded_rectangle([196, 116, 238, 138], radius=6, fill=(240, 240, 240))
    d.rounded_rectangle([200, 106, 234, 120], radius=6, fill=(200, 215, 230))
    d.rectangle([204, 110, 214, 118], fill=(40, 60, 90))
    d.rectangle([220, 110, 230, 118], fill=(40, 60, 90))
    d.ellipse([202, 134, 212, 144], fill=(20, 20, 20))
    d.ellipse([224, 134, 234, 144], fill=(20, 20, 20))
    d.rounded_rectangle([168, 124, 192, 140], radius=5, fill=(210, 210, 210))
    d.ellipse([172, 136, 180, 144], fill=(20, 20, 20))
    d.ellipse([184, 136, 192, 144], fill=(20, 20, 20))
    # roadside crowd, big simple figures, both sides
    for (x, col) in [(60, (200, 60, 60)), (92, (60, 90, 200)),
                     (330, (200, 140, 40)), (362, (200, 60, 60)),
                     (392, (60, 140, 90))]:
        figure(d, x, 150, 46, col)
    # a stone in the air (the attack) + motion arc
    d.ellipse([258, 82, 268, 92], fill=(90, 90, 90))
    d.arc([240, 70, 300, 120], 200, 340, fill=(255, 255, 255), width=2)
    save("machado", img)


# ---------------------------------------------------------------- manutd
def manutd():
    img = Image.new("RGB", (W, H), (30, 90, 50))
    d = sky(img, (70, 110, 160), (140, 170, 200))
    # stands: dark band + crowd dots
    d.rectangle([0, 62, W, 108], fill=(40, 44, 60))
    for x in range(8, W, 12):
        for y in (70, 82, 94):
            d.ellipse([x, y, x + 5, y + 5],
                      fill=((200, 60, 60) if (x // 12) % 3 == 0 else
                            (230, 230, 230) if (x // 12) % 3 == 1 else
                            (240, 200, 60)))
    # pitch
    d.rectangle([0, 108, W, 162], fill=(46, 140, 70))
    d.rectangle([0, 108, W, 118], fill=(58, 160, 84))
    d.line([(0, 140), (W, 140)], fill=(230, 230, 230), width=2)
    # BIG scoreboard, top centre: "3-1" readable at 256px
    d.rounded_rectangle([148, 6, 269, 56], radius=6, fill=(16, 20, 34),
                        outline=(255, 255, 255), width=2)
    d.text((160, 8), "MAN UTD 3-1", font=font(15), fill=(255, 220, 80))
    d.text((172, 28), "COVENTRY", font=font(13), fill=(255, 255, 255))
    # three big celebrating red figures on the pitch
    figure(d, 90, 158, 52, (200, 30, 30), pants=(255, 255, 255))
    figure(d, 210, 158, 52, (200, 30, 30), pants=(255, 255, 255))
    figure(d, 330, 158, 52, (200, 30, 30), pants=(255, 255, 255))
    # arms up: simple raised-arm strokes over the figures
    for x in (90, 210, 330):
        d.line([(x - 8, 112), (x - 16, 96)], fill=(232, 190, 150), width=4)
        d.line([(x + 8, 112), (x + 16, 96)], fill=(232, 190, 150), width=4)
    # ball
    d.ellipse([248, 142, 262, 156], fill=(255, 255, 255),
              outline=(20, 20, 20))
    save("manutd", img)


# ---------------------------------------------------------------- errol
def errol():
    img = Image.new("RGB", (W, H), (150, 195, 230))
    d = sky(img, (140, 190, 230), (210, 228, 242))
    d.ellipse([360, 10, 404, 54], fill=(255, 240, 180))  # sun
    # Rome dome silhouette, pale, background
    d.polygon([(0, 108), (0, 96), (60, 96), (60, 108)], fill=(190, 175, 150))
    d.ellipse([300, 52, 380, 108], fill=(190, 175, 150))
    d.rectangle([336, 34, 344, 56], fill=(190, 175, 150))
    d.rectangle([280, 96, 400, 108], fill=(190, 175, 150))
    # hospital: big white building with a red cross
    d.rectangle([120, 62, 300, 150], fill=(245, 245, 240))
    d.rectangle([120, 62, 300, 74], fill=(200, 60, 60))
    for x in (140, 175, 210, 245, 275):
        d.rectangle([x, 84, x + 16, 104], fill=(120, 170, 205))
        d.rectangle([x, 116, x + 16, 136], fill=(120, 170, 205))
    d.rectangle([196, 52, 224, 80], fill=(255, 255, 255),
                outline=(200, 60, 60), width=2)
    d.rectangle([206, 56, 214, 76], fill=(200, 60, 60))
    d.rectangle([198, 64, 222, 68], fill=(200, 60, 60))
    # ambulance, foreground left, big
    d.rounded_rectangle([18, 118, 118, 150], radius=6, fill=(255, 255, 255))
    d.rounded_rectangle([92, 108, 118, 150], radius=6, fill=(255, 255, 255))
    d.rectangle([18, 132, 118, 138], fill=(200, 60, 60))
    d.rectangle([96, 112, 112, 126], fill=(120, 170, 205))
    d.rectangle([52, 120, 66, 134], fill=(200, 60, 60))
    d.rectangle([57, 125, 61, 129], fill=(255, 255, 255))
    d.ellipse([34, 146, 48, 160], fill=(20, 20, 20))
    d.ellipse([92, 146, 106, 160], fill=(20, 20, 20))
    # road
    d.rectangle([0, 150, W, 162], fill=(90, 90, 96))
    save("errol", img)


# ---------------------------------------------------------------- nauru
def nauru():
    img = Image.new("RGB", (W, H), (90, 190, 210))
    d = sky(img, (120, 200, 235), (190, 225, 240))
    d.ellipse([30, 12, 74, 56], fill=(255, 240, 180))  # sun
    # sea
    d.rectangle([0, 96, W, 162], fill=(32, 160, 190))
    d.rectangle([0, 96, W, 104], fill=(90, 200, 220))
    # island, centre-left, sand + green + palm
    d.ellipse([110, 108, 300, 150], fill=(235, 215, 165))
    d.ellipse([130, 100, 280, 138], fill=(80, 160, 80))
    d.line([(205, 102), (205, 66)], fill=(120, 85, 50), width=5)
    for (x2, y2) in [(170, 52), (240, 52), (180, 70), (232, 70), (205, 48)]:
        d.line([(205, 66), (x2, y2)], fill=(50, 140, 60), width=5)
    # arriving plane, top right
    d.polygon([(300, 40), (360, 30), (392, 38), (360, 48), (320, 50)],
              fill=(255, 255, 255))
    d.polygon([(330, 34), (345, 22), (352, 32)], fill=(230, 230, 230))
    d.polygon([(330, 46), (345, 58), (352, 48)], fill=(230, 230, 230))
    # big health-check clipboard, right foreground
    d.rounded_rectangle([308, 84, 392, 156], radius=8, fill=(255, 255, 255),
                        outline=(200, 60, 60), width=3)
    d.rectangle([336, 80, 364, 92], fill=(120, 120, 120))
    d.rectangle([332, 96, 368, 104], fill=(200, 60, 60))
    d.rectangle([340, 98, 344, 102], fill=(255, 255, 255))
    d.line([(322, 122), (336, 136), (362, 108)], fill=(40, 160, 70), width=6)
    d.text((318, 140), "HIV TEST", font=font(12), fill=(30, 30, 40))
    save("nauru", img)


if __name__ == "__main__":
    riyadh()
    tianwen()
    machado()
    manutd()
    errol()
    nauru()
