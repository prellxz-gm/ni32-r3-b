#!/usr/bin/env python3
"""Build the ni32-r3-b front page: THE SATURDAY ATLAS v2 (1024x1024 PNG).

World-events atlas for Saturday 5 December 2026. Hierarchy, not a flat
grid: one big UKRAINE lead panel first, then a solid bright world map that
dominates the page (numbered pins sit exactly on their true anchors; the
tight Gulf cluster is shown as dots on the main map and enlarged in a
labelled inset, never pushed out to sea), then 13 picture cards, then an
ALSO panel of 28 briefs that each carry their own source, then an explicit
date-check strip. 42 distinct dated stories, zero duplicates.

Deterministic: no random, no time, no network. Any text that does not fit
fails the build loudly instead of truncating silently. Luminance is
asserted per art slot (>= 95) so a dark or mis-cropped scene cannot slip
through the way the Riyadh explosion did in an earlier edition.
"""
import glob
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
INK = (26, 32, 48)
NAVY = (27, 42, 74)
NAVY_LT = (46, 68, 110)
GOLD = (198, 158, 74)
GOLD_LT = (232, 196, 106)
RED = (178, 34, 34)
RED_DK = (140, 22, 22)
CREAM_CARD = (255, 252, 244)
CARD_LINE = (205, 192, 160)
OCEAN = (211, 229, 240)
LAND = (233, 223, 194)
LAND_EDGE = (179, 155, 107)
GRID = (185, 203, 216)
MUTED = (90, 96, 110)
GREEN = (46, 125, 60)
BLUE = (36, 84, 150)
AMBER = (176, 120, 20)
WHITE = (255, 255, 255)

F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_SANS_I = "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def tw(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, s, f, max_w):
    """Greedy wrap; raises if a single word is too wide."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(d, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if tw(d, word, f) > max_w:
                raise SystemExit("WORD TOO WIDE %r in %r" % (word, s))
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, s, fpath, size, max_w, max_lines, what):
    """Largest size <= size (down to 7) that fits in max_lines; raises."""
    for sz in range(size, 6, -1):
        f = font(fpath, sz)
        lines = wrap(d, s, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
    raise SystemExit("TEXT DOES NOT FIT (%s): %r" % (what, s))


def single_line(d, s, f, max_w, what):
    if tw(d, s, f) > max_w:
        raise SystemExit("LINE TOO WIDE (%s): %r is %.1f > %.1f"
                         % (what, s, tw(d, s, f), max_w))


def mean_lum(im):
    px = im.convert("RGB").getdata()
    tot = 0
    for r, g, b in px:
        tot += 0.299 * r + 0.587 * g + 0.114 * b
    return tot / len(px)


def load_scene(name, target_w, target_h, focus_y=0.5, brighten=1.0):
    """Crop an AI scene (webp) or a drawn scene (png) to the slot ratio.

    Deterministic file choice: sorted glob, hard fail if more than one
    file matches. The crop is a horizontal band around focus_y for tall
    sources; the band is what the audit caught missing (Riyadh blast).
    """
    paths = sorted(glob.glob(os.path.join(
        ASSETS, "media-generation-scene-%s-*.webp" % name)) +
        glob.glob(os.path.join(ASSETS, "scene-%s.png" % name)))
    if not paths:
        raise SystemExit("MISSING SCENE: %s" % name)
    if len(paths) > 1:
        raise SystemExit("AMBIGUOUS SCENE %s: %s" % (name, paths))
    im = Image.open(paths[0]).convert("RGB")
    sw, sh = im.size
    want = target_w / target_h
    have = sw / sh
    if have > want:
        nw = int(sh * want)
        x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / want)
        cy = int(sh * focus_y)
        y0 = max(0, min(sh - nh, cy - nh // 2))
        im = im.crop((0, y0, sw, y0 + nh))
    im = im.resize((target_w, target_h), Image.LANCZOS)
    if brighten != 1.0:
        im = ImageEnhance.Brightness(im).enhance(brighten)
    im = im.quantize(colors=96, method=Image.MEDIANCUT).convert("RGB")
    lum = mean_lum(im)
    print("  art %-9s lum %.1f" % (name, lum))
    if lum < 95:
        raise SystemExit("ART TOO DARK (%s): lum %.1f < 95" % (name, lum))
    return im


# ---------------------------------------------------------------- data
# Cards 1..14. Card 1 is the big lead panel; 2..14 are the grid cards.
# Bodies are capped at 3 lines of 8pt; lead gets a WHY line instead.
CARDS = [
    dict(n=1, scene="kyiv", fy=0.42, badge="12 KILLED",
         kicker="UKRAINE \u00b7 WAR", status="CONFIRMED", src="REUTERS",
         headline="Russia hits Kyiv and a Dnipro dam",
         body="Overnight strikes kill 12 across Ukraine; Kaniv dam shut "
              "after 25 cruise missiles and 123 drones hit.",
         why="Targeting a dam is a new escalation in the war."),
    dict(n=2, scene="gambia", fy=0.55, badge="1.15M VOTERS",
         kicker="GAMBIA \u00b7 ELECTION", status="CONFIRMED", src="REUTERS",
         headline="Gambia votes with marbles",
         body="1,146,474 voters cast marbles into steel drums; no result "
              "yet. Barrow seeks a third term."),
    dict(n=3, scene="forthood", fy=0.5, badge="FIRST SINCE 1961",
         kicker="US \u00b7 JUSTICE", status="OFFICIAL", src="US ARMY",
         headline="Firing squad executes Fort Hood gunman",
         body="Hasan, 56, shot by a 14-soldier squad at 13:17 CT; first "
              "US military execution in 65 years."),
    dict(n=4, scene="rekodiq", fy=0.5, badge="8 EXECUTED",
         kicker="PAKISTAN \u00b7 ATTACK", status="CONFIRMED", src="CNN / AP",
         headline="Hostages executed at Reko Diq mine",
         body="Gunmen seize ~30; 8 executed (1 AU, 2 ZA, 5 PK); 7 killed, "
              "1,251 evacuated from the mine."),
    dict(n=5, scene="tianwen", fy=0.5, badge="03:59 UTC",
         kicker="CHINA \u00b7 SPACE", status="CONFIRMED", src="CNSA / SPACENEWS",
         headline="Tianwen-2 grabs first asteroid samples",
         body="Probe touches down on Kamo'oalewa, grabs samples, lifts off. "
              "Samples reach Earth late 2027."),
    dict(n=6, scene="machado", fy=0.5, badge="NO INJURIES",
         kicker="VENEZUELA \u00b7 POLITICS", status="CONFIRMED", src="REUTERS",
         headline="Stones thrown at Machado convoy",
         body="Convoy pelted leaving Lara for a Coromoto pilgrimage; first "
              "threat since her October return."),
    dict(n=7, scene="manutd", fy=0.5, badge="3\u20131",
         kicker="ENGLAND \u00b7 FOOTBALL", status="CONFIRMED", src="REUTERS",
         headline="Protest delays bus, then United win",
         body="Bus blocked 3 hrs; kick-off 95 min late. Cunha 8', 10', "
              "Fernandes 30' \u2014 3\u20131 win."),
    dict(n=8, scene="errol", fy=0.5, badge="IN ICU",
         kicker="ITALY \u00b7 HEALTH", status="CONFIRMED", src="REUTERS",
         headline="Musk's father in ICU in Rome",
         body="Errol Musk, 80, in ICU after a suspected mini-stroke; out "
              "of danger, under observation."),
    dict(n=9, scene="btc", fy=0.5, badge="$40,833 LOW",
         kicker="MARKETS \u00b7 CRYPTO", status="CONFIRMED", src="REUTERS",
         headline="Bitcoin crashes to $40,833",
         body="Low $40,833 at 13:09 UTC, lowest since January 2024; "
              "$3.8bn liquidated in 24 hours."),
    dict(n=10, scene="gaza", fy=0.5, badge="12 CAMPS",
         kicker="GAZA \u00b7 HUMANITARIAN", status="REPORTED",
         src="GAZA AUTHORITIES",
         headline="Storm floods 12 camps in Gaza",
         body="New storm floods 12 camps, 4,000+ hit; 103,630 tents in "
              "three waves since 7 Nov, officials say."),
    dict(n=11, scene="riyadh", fy=0.30, brighten=1.45, badge="3RD NIGHT",
         kicker="SAUDI ARABIA \u00b7 WAR", status="OFFICIAL",
         src="SAUDI COALITION",
         headline="Houthi missile at Riyadh shot down",
         body="Saudi defences down a missile and a drone in the south; "
              "a Farasan pier was hit, no casualties."),
    dict(n=12, scene="tanker", fy=0.5, badge="33 SAFE",
         kicker="GULF \u00b7 SHIPPING", status="REPORTED", src="UKMTO",
         headline="Tanker struck off Fujairah",
         body="MT Desh Viraat hit 04:56 UTC, 18 miles out; fire out, "
              "all 33 Indian crew safe."),
    dict(n=13, scene="nauru", fy=0.5, badge="FROM FIJI",
         kicker="NAURU \u00b7 HEALTH", status="CONFIRMED", src="AFP",
         headline="HIV tests ordered for Fiji arrivals",
         body="Fiji arrivals must show a test from the last 3 months or "
              "be screened in 48 hours; WHO objects."),
    dict(n=14, scene="hadjar", fy=0.5, badge="1:23.956",
         kicker="ABU DHABI \u00b7 F1", status="OFFICIAL", src="FIA",
         headline="Hadjar takes maiden pole in Abu Dhabi",
         body="Hadjar storms to his first pole in 1:23.956, ahead of "
              "Antonelli by 0.117s, with Russell third."),
]

# 28 ALSO briefs (15..42): every one a different event, every one 5 Dec,
# every one carrying its own source -- the R2A panel had none.
BRIEFS = [
    (15, "INDIA", "SpiceJet halts scheduled flights 5\u201310 Dec; regulator cuts schedule to 20 a day.", "DGCA"),
    (16, "BIRMINGHAM", "Villa fight back from 3\u20130 down to draw 3\u20133 with Palace; Mbaye 90+6'.", "Reuters"),
    (17, "LONDON", "Chelsea beat Liverpool 3\u20130 (Caicedo 17', Emegha 82', Estevao 87').", "Reuters"),
    (18, "BRENTFORD", "Brentford hold Man City 1\u20131; Thiago 88' cancels Haaland penalty.", "Reuters"),
    (19, "BARCELONA", "Barcelona beat Celta 4\u20131; Raphinha brace takes him to 100 Barca goals.", "Reuters"),
    (20, "BOURNEMOUTH", "Hull end hosts' 12-game unbeaten run, 2\u20130.", "Reuters"),
    (21, "DOHA", "Forum opens: 6,750 delegates from 126 nations.", "QNA"),
    (22, "DOHA", "MI6: Russia has lost 1.6m casualties, 600,000+ dead. [CLAIM]", "GOV.UK"),
    (23, "ATHENS", "Tax portal myAADE offline ~3 hours after cyberattack.", "BBC"),
    (24, "PLATEAU", "Death toll revised to 62, youth group says; police confirm 5.", "Reuters / BYM"),
    (25, "SAN ANTONIO", "ICE shooting victim named: Jose Marcos Izaguirre, 48, stable.", "AP"),
    (26, "CALIFORNIA", "SpaceX Falcon 9 launches NROL-132, 21:00 UTC; booster lands at sea.", "Spaceflight Now"),
    (27, "SOUTH CHINA SEA", "China uses water cannon against Philippine vessel; Manila protests.", "Reuters"),
    (28, "DR CONGO", "Ebola deaths reach 6,209, WHO reports (data to 2 Dec).", "WHO"),
    (29, "BANGLADESH", "KNF releases video of 3 hostages, sets terms; Thu ambush killed 4.", "TBS News"),
    (30, "MIYAZAKI", "Bird flu confirmed in Kyushu; ~53,000 chickens culled.", "Xinhua"),
    (31, "WAIRARAPA", "Recount confirms Labour win; margin narrows 81 to 71.", "Reuters"),
    (32, "BRAZIL", "Bolsonaro released from hospital; under house arrest.", "Reuters"),
    (33, "ENGLAND", "England seal Women's World Cup berth, 3\u20130 over Ukraine.", "Reuters"),
    (34, "BEIRUT", "Hezbollah launches 'defend existence' campaign; protests enter day 5.", "Reuters"),
    (35, "GAZA", "Ceasefire 'barely holding'; 1,500+ killed since it began, envoy says.", "Board of Peace"),
    (36, "GAZA", "150,000 aid tents still held outside Gaza awaiting clearance.", "UN"),
    (37, "KYIV", "Rolling blackouts begin Sunday, Ukrenergo says.", "Reuters"),
    (38, "DOHA", "Guterres: Israeli expansion destabilising region; calls for Palestinian state.", "AP"),
    (39, "HORMUZ", "F-16 probe: US investigates friendly fire; Iran retracts claim it shot jet down.", "CNN / WSJ"),
    (40, "DOHA", "Lavrov speaks at forum hours after MI6 chief's warning.", "QNA"),
    (41, "OIL", "Brent $91.63 a barrel (Fri close), down from $102+.", "Reuters"),
    (42, "GAZA", "WHO counts 570 meningitis cases since mid-October.", "WHO"),
]

# Stats follow card order (superscript = card number; brief stats use
# their brief number). Fujian is gone: no Saturday stat may cite it.
STATS = [
    ("12", "1", "KILLED IN UKRAINE STRIKES"),
    ("1,146,474", "2", "GAMBIA REGISTERED VOTERS"),
    ("1961", "3", "FIRST US MIL. EXECUTION SINCE"),
    ("8", "4", "HOSTAGES EXECUTED, REKO DIQ"),
    ("$40,833", "9", "BTC SAT LOW, 13:09 UTC"),
    ("6,750", "21", "DELEGATES, DOHA FORUM"),
    ("62", "24", "DEAD, PLATEAU (YOUTH GROUP)"),
]

TIMELINE = [
    ("03:59", "Tianwen-2 samples asteroid"),
    ("04:56", "Tanker hit, Fujairah"),
    ("08:00", "Gambia polls open"),
    ("10:45", "Greece portal offline"),
    ("13:09", "BTC $40,833 low"),
    ("16:35", "Man Utd kick-off, delayed"),
    ("19:17", "Fort Hood execution"),
    ("21:00", "SpaceX NROL-132"),
]

DATECHECK = [
    "F-16 crash \u00b7 4 Dec", "Fujian tunnel fire \u00b7 4 Dec",
    "World Cup draw \u00b7 5 Dec 2025", "Israel\u2013Syria strikes \u00b7 4 Dec",
    "Senkaku incident \u00b7 4 Dec", "Breuer / Poland \u00b7 4 Dec",
    "Myanmar strikes \u00b7 28 Nov*", "Sarov blast \u00b7 3 Dec",
    "Putin\u2013Modi \u00b7 4 Dec", "Papua unrest \u00b7 1\u20132 Dec",
    "Bolton sentenced \u00b7 4 Dec", "Yoon cut \u00b7 4 Dec",
    "Payrolls \u22126,000 \u00b7 4 Dec", "Cuba leaflets \u00b7 4 Dec",
    "Chess Game 10 \u00b7 rest day", "India\u2013US trade \u00b7 unverified",
]

FOOTER = ("Sources: Reuters \u00b7 AP \u00b7 CNN \u00b7 US Army \u00b7 FIA \u00b7 QNA \u00b7 "
          "GOV.UK \u00b7 WHO \u00b7 UKMTO \u00b7 DGCA \u00b7 TradingView \u00b7 BBC \u00b7 "
          "White House \u00b7 CNSA \u00b7 SpaceNews \u00b7 AFP \u2014 All stories dated "
          "Saturday 5 December 2026 (UTC) unless noted. *Myanmar 5 Dec unverified.")

# ---------------------------------------------------------------- map
MAP_X, MAP_Y, MAP_W, MAP_H = 12, 308, 1000, 224
INSET_X, INSET_Y, INSET_W, INSET_H = 12, 414, 280, 116
INSET_LON = (30.0, 66.0)
INSET_LAT = (12.0, 40.0)
PIN_R = 6


def _mx(lon):
    return MAP_X + (lon + 180.0) / 360.0 * MAP_W


def _my(lat):
    return MAP_Y + (83.0 - lat) / 138.0 * MAP_H


def _ix(lon):
    return INSET_X + (lon - INSET_LON[0]) / (INSET_LON[1] - INSET_LON[0]) * INSET_W


def _iy(lat):
    return INSET_Y + (INSET_LAT[1] - lat) / (INSET_LAT[1] - INSET_LAT[0]) * INSET_H


# (card n, city label, lon, lat, inset?, label offset dx/dy from pin)
PINS = [
    (1, "KYIV", 30.52, 50.45, False, (-14, -20)),
    (2, "BANJUL", -16.58, 13.45, False, (10, -4)),
    (3, "FORT HOOD", -97.78, 31.13, False, (-34, -20)),
    (4, "REKO DIQ", 62.00, 29.10, True, (-52, -6)),
    (5, "XICHANG", 102.03, 28.25, False, (10, -4)),
    (6, "GUANARE", -69.73, 9.04, False, (10, -4)),
    (7, "MANCHESTER", -2.24, 53.48, False, (-38, -20)),
    (8, "ROME", 12.50, 41.90, False, (10, -4)),
    (9, "NEW YORK", -74.00, 40.71, False, (-32, -20)),
    (10, "GAZA", 34.47, 31.50, True, (10, -4)),
    (11, "RIYADH", 46.68, 24.71, True, (-46, -6)),
    (12, "FUJAIRAH", 56.33, 25.27, True, (10, -4)),
    (13, "NAURU", 166.92, -0.52, False, (-44, -4)),
    (14, "ABU DHABI", 54.38, 24.45, True, (-10, 10)),
]


def pin_main_xy(pin):
    return _mx(pin[2]), _my(pin[3])


def pin_inset_xy(pin):
    return _ix(pin[2]), _iy(pin[3])


def check_pins():
    """Guards: every pin sits exactly on its anchor (displacement 0);
    numbered main-map pins keep >= 14 px apart; inset pins >= 13 px."""
    main = [(p, pin_main_xy(p)) for p in PINS if not p[4]]
    inset = [(p, pin_inset_xy(p)) for p in PINS if p[4]]
    for group, minimum in ((main, 14.0), (inset, 13.0)):
        pairs = []
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                dx = group[i][1][0] - group[j][1][0]
                dy = group[i][1][1] - group[j][1][1]
                pairs.append((math.hypot(dx, dy), group[i][0][0], group[j][0][0]))
        pairs.sort()
        print("PIN NEAREST (%s, min %.0f): %s"
              % ("main" if group is main else "inset", minimum,
                 ", ".join("%d-%d: %.1f" % (a, b, dist)
                           for dist, a, b in pairs[:4])))
        bad = [p for p in pairs if p[0] < minimum]
        if bad:
            raise SystemExit("PIN OVERLAP: %s" % bad)


def _split_ring(ring):
    segs, cur = [], [ring[0]]
    for a, b in zip(ring, ring[1:]):
        if abs(b[0] - a[0]) > 180:
            segs.append(cur)
            cur = [b]
        else:
            cur.append(b)
    segs.append(cur)
    return [s for s in segs if len(s) >= 3]


def draw_land(d, x0, y0, w, h, lon0, lon1, lat0, lat1, gj):
    for feat in gj["features"]:
        geom = feat["geometry"]
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" \
            else geom["coordinates"]
        for poly in polys:
            for ring in poly:
                for seg in _split_ring(ring):
                    pts = []
                    for lon, lat in seg:
                        if not (lon0 <= lon <= lon1 and lat0 <= lat <= lat1):
                            continue
                        pts.append((x0 + (lon - lon0) / (lon1 - lon0) * w,
                                    y0 + (lat1 - lat) / (lat1 - lat0) * h))
                    if len(pts) >= 3:
                        d.polygon(pts, fill=LAND, outline=LAND_EDGE)


def draw_map(d):
    d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H], fill=OCEAN)
    for lon in range(-180, 181, 30):
        x = _mx(lon)
        d.line([(x, MAP_Y), (x, MAP_Y + MAP_H)], fill=GRID, width=1)
    for lat in range(-60, 91, 30):
        y = _my(lat)
        if MAP_Y <= y <= MAP_Y + MAP_H:
            d.line([(MAP_X, y), (MAP_X + MAP_W, y)], fill=GRID, width=1)
    with open(os.path.join(ASSETS, "ne_110m_land.geojson")) as f:
        gj = json.load(f)
    draw_land(d, MAP_X, MAP_Y, MAP_W, MAP_H, -180, 180, -55, 83, gj)
    # Gulf cluster region on the main map: dashed box + dots at anchors.
    gx0, gy0 = _mx(INSET_LON[0]), _my(INSET_LAT[1])
    gx1, gy1 = _mx(INSET_LON[1]), _my(INSET_LAT[0])
    for x in range(int(gx0), int(gx1), 6):
        d.line([(x, gy0), (min(x + 3, gx1), gy0)], fill=INK, width=1)
        d.line([(x, gy1), (min(x + 3, gx1), gy1)], fill=INK, width=1)
    for y in range(int(gy0), int(gy1), 6):
        d.line([(gx0, y), (gx0, min(y + 3, gy1))], fill=INK, width=1)
        d.line([(gx1, y), (gx1, min(y + 3, gy1))], fill=INK, width=1)
    f_small = font(F_SANS_B, 7)
    tag = "GULF \u2014 SEE INSET"
    d.text((gx0 + 2, gy0 - 11), tag, font=f_small, fill=INK)
    # numbered pins on the main map (Gulf pins are dots only here)
    f_pin = font(F_SANS_B, 8)
    for pin in PINS:
        px, py = pin_main_xy(pin)
        if pin[4]:
            d.ellipse([px - 3.5, py - 3.5, px + 3.5, py + 3.5], fill=RED,
                      outline=WHITE, width=1)
            continue
        d.ellipse([px - PIN_R, py - PIN_R, px + PIN_R, py + PIN_R],
                  fill=RED, outline=WHITE, width=1)
        num = str(pin[0])
        nw = tw(d, num, f_pin)
        d.text((px - nw / 2, py - 5.5), num, font=f_pin, fill=WHITE)
    # city labels with white halo
    f_lab = font(F_SANS_B, 7)
    for pin in PINS:
        if pin[4]:
            continue
        px, py = pin_main_xy(pin)
        lx, ly = px + pin[5][0], py + pin[5][1]
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            d.text((lx + ox, ly + oy), pin[1], font=f_lab, fill=WHITE)
        d.text((lx, ly), pin[1], font=f_lab, fill=INK)
    # --- Gulf inset (bottom-left, over open ocean + Patagonia tip only)
    d.rectangle([INSET_X, INSET_Y, INSET_X + INSET_W, INSET_Y + INSET_H],
                fill=OCEAN, outline=INK, width=2)
    draw_land(d, INSET_X, INSET_Y, INSET_W, INSET_H,
              INSET_LON[0], INSET_LON[1], INSET_LAT[0], INSET_LAT[1], gj)
    f_cap = font(F_SANS_B, 7)
    d.text((INSET_X + 4, INSET_Y + 3), "GULF \u2014 ENLARGED",
           font=f_cap, fill=NAVY)
    for pin in PINS:
        if not pin[4]:
            continue
        px, py = pin_inset_xy(pin)
        d.ellipse([px - PIN_R, py - PIN_R, px + PIN_R, py + PIN_R],
                  fill=RED, outline=WHITE, width=1)
        num = str(pin[0])
        nw = tw(d, num, f_pin)
        d.text((px - nw / 2, py - 5.5), num, font=f_pin, fill=WHITE)
    for pin in PINS:
        if not pin[4]:
            continue
        px, py = pin_inset_xy(pin)
        lx, ly = px + pin[5][0], py + pin[5][1]
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            d.text((lx + ox, ly + oy), pin[1], font=f_lab, fill=WHITE)
        d.text((lx, ly), pin[1], font=f_lab, fill=INK)


# ---------------------------------------------------------------- sections
def draw_masthead(d):
    d.rectangle([0, 0, W, 62], fill=NAVY)
    d.rectangle([0, 62, W, 65], fill=GOLD)
    f_title = font(F_SERIF_B, 28)
    d.text((14, 8), "THE SATURDAY ATLAS", font=f_title, fill=(247, 241, 227))
    f_date = font(F_SERIF_B, 20)
    date = "SATURDAY 5 DECEMBER 2026"
    d.text((W - 14 - tw(d, date, f_date), 12), date, font=f_date, fill=GOLD_LT)
    f_kick = font(F_SANS_B, 9)
    kick = ("42 DATED STORIES  \u00b7  14 DRAWN SCENES  \u00b7  WORLD MAP  "
            "\u00b7  DATE CHECK  \u00b7  EVERY FIGURE SOURCED")
    d.text((14, 46), kick, font=f_kick, fill=(190, 200, 220))


def draw_stats(d, y0):
    f_num = font(F_SANS_B, 15)
    f_sup = font(F_SANS_B, 7)
    f_lab = font(F_SANS, 7)
    cw = MAP_W / 7.0
    for i, (num, sup, lab) in enumerate(STATS):
        x = MAP_X + i * cw
        d.rectangle([x + 1, y0, x + cw - 1, y0 + 36], fill=WHITE,
                    outline=CARD_LINE)
        nw = tw(d, num, f_num)
        cx = x + cw / 2
        d.text((cx - nw / 2, y0 + 2), num, font=f_num,
               fill=RED if num.startswith("$") else NAVY)
        d.text((cx + nw / 2 + 1, y0 + 1), sup, font=f_sup, fill=RED)
        _, lines = fit_lines(d, lab, F_SANS, 7, cw - 8, 2, "stat %r" % lab)
        ly = y0 + 20
        for ln in lines:
            d.text((cx - tw(d, ln, f_lab) / 2, ly), ln, font=f_lab, fill=MUTED)
            ly += 9


def draw_timeline(d, y0):
    f_title = font(F_SANS_B, 9)
    f_time = font(F_SANS_B, 9)
    f_lab = font(F_SANS, 7)
    d.text((MAP_X, y0 + 2), "SATURDAY IN UTC", font=f_title, fill=NAVY)
    x0 = MAP_X + 118
    span = MAP_W - 118
    y_line = y0 + 20
    d.line([(x0, y_line), (x0 + span, y_line)], fill=GOLD, width=2)
    for i, (t, lab) in enumerate(TIMELINE):
        cx = x0 + (i + 0.5) * span / len(TIMELINE)
        single_line(d, t, f_time, span / len(TIMELINE) - 4, "timeline %s" % t)
        d.text((cx - tw(d, t, f_time) / 2, y0 + 2), t, font=f_time, fill=RED)
        d.ellipse([cx - 3, y_line - 3, cx + 3, y_line + 3], fill=RED,
                  outline=WHITE)
        _, lines = fit_lines(d, lab, F_SANS, 7, span / len(TIMELINE) - 6, 1,
                             "timeline label %r" % lab)
        for ln in lines:
            d.text((cx - tw(d, ln, f_lab) / 2, y0 + 24), ln, font=f_lab, fill=INK)


STATUS_FILL = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": AMBER}


def draw_status_chip(d, x, y, card, max_w):
    """Coloured status chip + source, pinned to the card bottom."""
    f_chip = font(F_SANS_B, 6)
    f_src = font(F_SANS_B, 6)
    label = card["status"]
    bw = tw(d, label, f_chip) + 8
    d.rounded_rectangle([x, y, x + bw, y + 10], radius=3,
                        fill=STATUS_FILL[card["status"]])
    d.text((x + 4, y + 1), label, font=f_chip, fill=WHITE)
    src = "\u00b7 " + card["src"]
    single_line(d, src, f_src, max_w - bw - 4, "src #%d" % card["n"])
    d.text((x + bw + 3, y + 1), src, font=f_src, fill=MUTED)


def draw_lead(img, d, card, y0):
    # scene left, text right; badge bottom-right of the scene (never over
    # the Kyiv fire, which sits top-right of the source frame).
    scene_w, scene_h = 600, 152
    art = load_scene(card["scene"], scene_w, scene_h, card["fy"],
                     card.get("brighten", 1.0))
    img.paste(art, (MAP_X, y0))
    f_num = font(F_SANS_B, 11)
    n = str(card["n"])
    d.ellipse([MAP_X + 6, y0 + 6, MAP_X + 28, y0 + 28], fill=RED,
              outline=WHITE, width=2)
    d.text((MAP_X + 17 - tw(d, n, f_num) / 2, y0 + 10), n, font=f_num,
           fill=WHITE)
    f_badge = font(F_SANS_B, 10)
    bw = tw(d, card["badge"], f_badge) + 12
    bx = MAP_X + scene_w - bw - 6
    by = y0 + scene_h - 24
    d.rounded_rectangle([bx, by, bx + bw, by + 18], radius=3, fill=RED)
    d.text((bx + 6, by + 3), card["badge"], font=f_badge, fill=WHITE)
    tx = MAP_X + scene_w + 12
    twd = W - 12 - tx
    y = y0 + 2
    f_kick = font(F_SANS_B, 8)
    d.text((tx, y), card["kicker"], font=f_kick, fill=RED)
    y += 12
    f_head, lines = fit_lines(d, card["headline"], F_SERIF_B, 19, twd, 3,
                              "lead headline")
    for ln in lines:
        d.text((tx, y), ln, font=f_head, fill=INK)
        y += 23
    f_body = font(F_SANS, 10)
    _, blines = fit_lines(d, card["body"], F_SANS, 10, twd, 3, "lead body")
    for ln in blines:
        d.text((tx, y), ln, font=f_body, fill=(40, 44, 58))
        y += 13
    f_why = font(F_SANS_I, 9)
    _, wlines = fit_lines(d, "WHY IT MATTERS: " + card["why"], F_SANS_I, 9,
                          twd, 2, "lead why")
    for ln in wlines:
        d.text((tx, y), ln, font=f_why, fill=RED_DK)
        y += 12
    draw_status_chip(d, tx, y0 + scene_h - 12, card, twd)


CARD_W, CARD_H = 139, 132
CARD_GAP = 4
ART_H = 54


def draw_card(img, d, card, x, y):
    d.rectangle([x, y, x + CARD_W, y + CARD_H], fill=CREAM_CARD,
                outline=CARD_LINE)
    art = load_scene(card["scene"], CARD_W, ART_H, card["fy"],
                     card.get("brighten", 1.0))
    img.paste(art, (x, y))
    n = str(card["n"])
    f_num = font(F_SANS_B, 9)
    d.ellipse([x + 3, y + 3, x + 21, y + 21], fill=RED, outline=WHITE)
    d.text((x + 12 - tw(d, n, f_num) / 2, y + 6), n, font=f_num, fill=WHITE)
    f_badge = font(F_SANS_B, 8)
    bw = tw(d, card["badge"], f_badge) + 8
    bx = x + CARD_W - bw - 3
    d.rounded_rectangle([bx, y + 4, bx + bw, y + 18], radius=3, fill=RED)
    d.text((bx + 4, y + 6), card["badge"], font=f_badge, fill=WHITE)
    tx, twd = x + 5, CARD_W - 10
    hy = y + ART_H + 3
    f_kick = font(F_SANS_B, 7)
    d.text((tx, hy), card["kicker"], font=f_kick, fill=RED)
    hy += 10
    f_head, lines = fit_lines(d, card["headline"], F_SANS_B, 11, twd, 2,
                              "headline #%d" % card["n"])
    for ln in lines:
        d.text((tx, hy), ln, font=f_head, fill=INK)
        hy += 13
    f_body = font(F_SANS, 8)
    _, blines = fit_lines(d, card["body"], F_SANS, 8, twd, 3,
                          "body #%d" % card["n"])
    for ln in blines:
        d.text((tx, hy), ln, font=f_body, fill=(40, 44, 58))
        hy += 10
    draw_status_chip(d, tx, y + CARD_H - 12, card, twd)


def draw_also(d, y0):
    f_head = font(F_SANS_B, 9)
    f_note = font(F_SANS, 7)
    d.text((MAP_X, y0), "ALSO TODAY \u2014 %d BRIEFS" % len(BRIEFS),
           font=f_head, fill=NAVY)
    note = "Artwork drawn for this page; no photographs."
    d.text((MAP_X + MAP_W - tw(d, note, f_note), y0 + 1), note,
           font=f_note, fill=MUTED)
    d.line([(MAP_X, y0 + 13), (MAP_X + MAP_W, y0 + 13)], fill=GOLD, width=1)
    f_b = font(F_SANS, 7)
    f_bp = font(F_SANS_B, 7)
    f_s = font(F_SANS, 7)
    col_w = (MAP_W - 16) / 2
    rows = (len(BRIEFS) + 1) // 2
    widest = 0.0
    for i, (n, place, text, src) in enumerate(BRIEFS):
        col, row = divmod(i, rows)
        x = MAP_X + col * (col_w + 16)
        y = y0 + 16 + row * 9.5
        prefix = "%d %s \u2014 " % (n, place)
        suffix = " (%s)" % src
        line = prefix + text + suffix
        wline = tw(d, line, f_b)
        widest = max(widest, wline)
        single_line(d, line, f_b, col_w, "brief #%d" % n)
        d.text((x, y), prefix, font=f_bp, fill=RED_DK)
        d.text((x + tw(d, prefix, f_bp), y), text, font=f_b, fill=INK)
        d.text((x + tw(d, prefix + text, f_b), y), suffix, font=f_s,
               fill=MUTED)
    print("widest brief line: %.1f px (limit %.1f)" % (widest, col_w))


def draw_datecheck(d, y0):
    f_head = font(F_SANS_B, 8)
    f_i = font(F_SANS, 7)
    d.rectangle([MAP_X, y0, MAP_X + MAP_W, y0 + 24], fill=NAVY)
    label = "LEFT OUT ON PURPOSE \u2014 "
    d.text((MAP_X + 6, y0 + 2), label, font=f_head, fill=GOLD_LT)
    per_row = 8
    lx = MAP_X + 6 + tw(d, label, f_head) + 6
    avail = MAP_X + MAP_W - lx - 6
    for r in range(2):
        items = DATECHECK[r * per_row:(r + 1) * per_row]
        joined = "  \u00b7  ".join(items)
        single_line(d, joined, f_i, avail, "date-check row %d" % r)
        d.text((lx, y0 + 2 + r * 11), joined, font=f_i, fill=(220, 226, 238))


def draw_footer(d, y0):
    f_f = font(F_SANS, 8)
    single_line(d, FOOTER, f_f, MAP_W, "footer")
    d.text((MAP_X, y0), FOOTER, font=f_f, fill=MUTED)


# ---------------------------------------------------------------- build
def build():
    check_pins()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_stats(d, 66)
    draw_timeline(d, 106)
    draw_lead(img, d, CARDS[0], 140)
    f_mapt = font(F_SANS_B, 9)
    d.text((MAP_X, 296), "WHERE IT HAPPENED \u2014 WORLD MAP \u00b7 PINS MATCH "
           "THE NUMBERED CARDS \u00b7 GULF ENLARGED AT LOWER LEFT",
           font=f_mapt, fill=NAVY)
    draw_map(d)
    x0 = 13
    for idx, card in enumerate(CARDS[1:]):
        row, col = divmod(idx, 7)
        x = x0 + col * (CARD_W + CARD_GAP)
        y = 540 + row * (CARD_H + 4)
        draw_card(img, d, card, x, y)
    draw_also(d, 812)
    draw_datecheck(d, 964)
    draw_footer(d, 992)
    img.save(OUT, optimize=True)
    print("wrote %s %d bytes" % (OUT, os.path.getsize(OUT)))
    return OUT


if __name__ == "__main__":
    build()
