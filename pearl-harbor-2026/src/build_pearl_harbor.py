#!/usr/bin/env python3
"""Original Pearl Harbor Remembrance Day graphics for Lenny Zbinden.

Hero art is drawn in this script (flag, ship silhouettes, stars, water).
No stock photos, no photographs of people, no third-party images.
Layout, typography (Poppins), and colors follow Lenny's 2026 holiday
marketing template (Veterans Day / USMC birthday).
"""

import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from playwright.sync_api import sync_playwright

OUT = Path("/workspace/social-media-graphics/pearl-harbor-2026")
SRC = OUT / "src"

NAVY = (15, 27, 45)
NAVY_DEEP = (7, 12, 22)
GOLD = (197, 165, 90)
GOLD_SOFT = (243, 229, 171)
STRIP_RED = (185, 28, 28)
FOOT_RED = (200, 32, 32)
FLAG_RED = (158, 27, 27)
FLAG_WHITE = (242, 236, 224)
FLAG_BLUE = (22, 36, 72)

FONT_DIR = "/usr/share/fonts/truetype/sand-box/google/Poppins"
FONT_CSS = """
  @font-face {
    font-family: 'Poppins';
    src: url('file:///usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-Regular.ttf');
    font-weight: 400;
  }
  @font-face {
    font-family: 'Poppins';
    src: url('file:///usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-Medium.ttf');
    font-weight: 500;
  }
  @font-face {
    font-family: 'Poppins';
    src: url('file:///usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-SemiBold.ttf');
    font-weight: 600;
  }
  @font-face {
    font-family: 'Poppins';
    src: url('file:///usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-Bold.ttf');
    font-weight: 700;
  }
  @font-face {
    font-family: 'Poppins';
    src: url('file:///usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-ExtraBold.ttf');
    font-weight: 800;
  }
"""


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))


def star_points(cx, cy, r_out, r_in=None, points=5, rotation=-math.pi / 2):
    if r_in is None:
        r_in = r_out * 0.38
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        ang = rotation + i * math.pi / points
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def make_flat_flag(w, h):
    """Standard 13-stripe US flag, hoist along the left edge."""
    flag = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(flag)
    stripe_h = h / 13.0
    for i in range(13):
        y0 = int(round(i * stripe_h))
        y1 = int(round((i + 1) * stripe_h))
        color = FLAG_RED if i % 2 == 0 else FLAG_WHITE
        d.rectangle([0, y0, w, y1], fill=color)
    # Canton: 7 stripes tall, official width is 0.76 of the hoist.
    canton_h = int(round(7 * stripe_h))
    canton_w = int(round(h * 0.76))
    d.rectangle([0, 0, canton_w, canton_h], fill=FLAG_BLUE)
    # 50 stars in 9 rows: 6-5-6-5-6-5-6-5-6
    rows = [6, 5, 6, 5, 6, 5, 6, 5, 6]
    star_r = max(2, int(canton_h * 0.045))
    for r, count in enumerate(rows):
        cy = canton_h * (r + 1) / 10.0
        inset = canton_w / (12 if count == 6 else 12)
        if count == 6:
            xs = [canton_w * (i + 1) / 7.0 for i in range(6)]
        else:
            xs = [canton_w * (i + 1.5) / 7.0 for i in range(5)]
        for cx in xs:
            d.polygon(star_points(cx, cy, star_r), fill=FLAG_WHITE)
    return flag


def wave_flag(flat, amp_frac=0.10, cycles=2.15, phase=0.35):
    """Displace a flat flag into a gentle wave, with fold shading."""
    w, h = flat.size
    src = np.array(flat)
    out = np.zeros_like(src)
    ys, xs = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")
    t = xs / max(w - 1, 1)
    # Vertical ripple grows toward the fly end.
    amp = amp_frac * h * (0.25 + 0.75 * t)
    dy = amp * np.sin(t * cycles * 2 * math.pi + phase)
    # Slight horizontal gather in the folds.
    dx = (0.035 * w) * t * np.sin(t * cycles * 2 * math.pi + phase + 0.8)
    sx = np.clip(np.round(xs - dx).astype(np.int32), 0, w - 1)
    sy = np.clip(np.round(ys - dy).astype(np.int32), 0, h - 1)
    out[:, :, :] = src[sy, sx]
    # Keep transparent where the wave pulled from empty edges
    # Shade folds: brighter on the crest, darker in the trough.
    shade = 0.72 + 0.28 * np.sin(t * cycles * 2 * math.pi + phase + 0.4)
    shade = shade[:, :, None]
    rgb = out[:, :, :3].astype(np.float32) * shade
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    # Fade the fly edge slightly so it sits in the sky.
    fade = np.clip((1.0 - t) / 0.10, 0, 1) ** 0.7
    alpha = out[:, :, 3].astype(np.float32) * (0.35 + 0.65 * fade)
    # Also fade a few pixels at top/bottom after displacement
    edge = np.minimum(ys / 4.0, (h - 1 - ys) / 4.0)
    edge = np.clip(edge, 0, 1)
    out[:, :, 3] = np.clip(alpha * edge, 0, 255).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    return img.filter(ImageFilter.GaussianBlur(radius=0.6))



def draw_battleship(base, waterline_xy, scale, facing="left", fill=(8, 11, 18, 255)):
    """Long, low WWII-era battleship silhouette. Symbolic, not a named ship.

    Local coords: +x toward the bow, +y downward, y=0 at the waterline.
    """
    cx, wy = waterline_xy
    s = float(scale)
    # facing left means the bow points left, so +x (bow) decreases screen x
    sx = -1 if facing == "left" else 1

    def pt(x, y):
        return (cx + sx * x * s, wy + y * s)

    def bbox(x0, y0, x1, y1):
        a, b = pt(x0, y0), pt(x1, y1)
        return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]

    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # Long, low hull with a pointed bow and a slightly rounded transom.
    hull = [
        pt(170, -2),    # bow tip at water
        pt(162, -17),   # forecastle peak
        pt(130, -15),
        pt(80, -14),
        pt(20, -14),
        pt(-40, -13),
        pt(-110, -13),
        pt(-150, -11),
        pt(-168, -5),   # stern corner
        pt(-166, 6),
        pt(-90, 13),
        pt(0, 15),
        pt(90, 13),
        pt(150, 7),
        pt(168, 2),
    ]
    d.polygon(hull, fill=fill)

    def box(x0, y0, x1, y1):
        d.polygon([pt(x0, y0), pt(x1, y0), pt(x1, y1), pt(x0, y1)], fill=fill)

    def turret(x, deck_y, radius, barrel_len, barrels=3):
        # Circular turret house sitting on deck
        d.ellipse(bbox(x - radius, deck_y - radius * 0.85, x + radius, deck_y + radius * 0.7), fill=fill)
        # Barbette under the turret
        box(x - radius * 0.55, deck_y, x + radius * 0.55, deck_y + 6)
        # Gun barrels toward the bow (+x), thick enough to read at small sizes
        spread = np.linspace(-0.62, 0.62, barrels) if barrels > 1 else [0]
        thick = max(1.6, radius * 0.18)
        for off in spread:
            yb = deck_y - radius * 0.22 + off * radius * 0.55
            d.polygon(
                [
                    pt(x + radius * 0.45, yb - thick),
                    pt(x + radius * 0.45 + barrel_len, yb - thick * 0.7),
                    pt(x + radius * 0.45 + barrel_len, yb + thick * 0.7),
                    pt(x + radius * 0.45, yb + thick),
                ],
                fill=fill,
            )

    # Two forward turrets, two aft (standard-type battleship profile)
    turret(95, -17, 13, 36, 3)
    turret(55, -16, 12, 32, 3)
    turret(-70, -15, 12, 32, 3)
    turret(-112, -15, 13, 34, 3)

    # Stepped midship superstructure — narrow, not a barge house
    box(-18, -14, 28, -32)
    box(-8, -32, 20, -50)   # bridge
    box(-4, -50, 14, -58)   # director
    # Funnel
    box(2, -32, 16, -72)
    d.polygon([pt(2, -72), pt(16, -72), pt(14, -78), pt(4, -78)], fill=fill)
    # Fore tripod mast (thin)
    box(-2, -14, 1.6, -100)
    box(-12, -74, 12, -77)  # yardarm
    box(-7, -96, 8, -99)
    # Mainmast aft of funnel, shorter
    box(18, -14, 21, -68)
    box(10, -58, 28, -61)

    # Secondary battery bumps along the deck edge
    for gx in (28, -28, -48, 38):
        d.ellipse(bbox(gx - 3.5, -16, gx + 3.5, -9), fill=fill)

    # Soft contact shadow on the water
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse(
        [cx - 165 * s, wy + 3 * s, cx + 165 * s, wy + 16 * s],
        fill=(0, 0, 0, 100),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=max(2, 3.5 * s / 2)))
    base.alpha_composite(shadow)
    layer = layer.filter(ImageFilter.GaussianBlur(radius=0.45))
    base.alpha_composite(layer)
    return base


def paint_hero(width, height, horizon_ratio=0.58, flag_on_right=True):
    """Original solemn dawn scene: navy sky, gold horizon, ships, waving flag."""
    scale = 2  # draw at 2x, then downscale
    W, H = width * scale, height * scale
    img = Image.new("RGB", (W, H), NAVY_DEEP)
    px = img.load()

    horizon = int(H * horizon_ratio)
    # Sky gradient + quiet dawn glow near the horizon, a little left of center.
    glow_x = int(W * 0.38)
    for y in range(horizon + 1):
        ty = y / max(horizon, 1)
        # Deep navy at the top to a slightly lighter, cooler navy just above the glow.
        base = lerp_color((6, 10, 20), (28, 42, 68), ty ** 0.85)
        # Warm band only very near the horizon.
        warm = lerp_color((48, 42, 50), (120, 88, 48), ty)
        warm_mix = max(0.0, (ty - 0.62) / 0.38) ** 1.4
        row = lerp_color(base, warm, warm_mix * 0.85)
        for x in range(W):
            # Soft radial glow
            dx = (x - glow_x) / W
            dy = (y - horizon) / H
            dist = math.sqrt(dx * dx * 2.2 + dy * dy * 0.5)
            g = max(0.0, 1.0 - dist * 2.4)
            g = g * g * warm_mix
            col = lerp_color(row, (210, 170, 90), g * 0.55)
            # A few subtle dark veils
            px[x, y] = col

    # Water
    for y in range(horizon, H):
        ty = (y - horizon) / max(H - horizon, 1)
        base = lerp_color((18, 28, 42), (6, 10, 18), ty ** 0.7)
        for x in range(W):
            # Gentle ripples
            ripple = 0.04 * math.sin(x * 0.018 + ty * 14) + 0.03 * math.sin(x * 0.041 + ty * 9)
            # Horizon reflection of the glow
            dx = (x - glow_x) / W
            g = max(0.0, 1.0 - abs(dx) * 2.6) * max(0.0, 1.0 - ty * 1.6)
            col = lerp_color(base, (90, 70, 40), g * 0.35 + max(0, ripple) * 0.4)
            # slightly lighten crests
            if ripple > 0:
                col = lerp_color(col, (40, 55, 75), ripple * 2)
            px[x, y] = col

    img = img.convert("RGBA")
    d = ImageDraw.Draw(img)

    # Soft gold stars in the upper sky (design motif from Lenny's Veterans Day graphic).
    rng = np.random.default_rng(1941)
    for _ in range(70):
        x = int(rng.integers(20, W - 20))
        y = int(rng.integers(20, int(horizon * 0.72)))
        r = float(rng.uniform(1.0, 2.8) * scale)
        bright = int(rng.integers(180, 240))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(bright, bright, 230, int(rng.integers(120, 210))))

    # A few larger gold 5-point stars, clustered toward the left like the holiday template.
    large = [
        (0.08, 0.18, 16),
        (0.15, 0.32, 11),
        (0.055, 0.42, 8),
        (0.22, 0.16, 9),
        (0.11, 0.55, 7),
        (0.28, 0.28, 6),
    ]
    for fx, fy, r in large:
        cx, cy = int(W * fx), int(H * fy * horizon_ratio * 1.15)
        if cy > horizon * 0.78:
            continue
        pts = star_points(cx, cy, r * scale, r * scale * 0.38)
        d.polygon(pts, fill=(*GOLD, 220))
        # tiny inner highlight
        d.polygon(star_points(cx, cy, r * scale * 0.42, r * scale * 0.16), fill=(*GOLD_SOFT, 200))

    # Distant ship, mid-left, smaller and higher on the water
    draw_battleship(
        img,
        (int(W * 0.40), horizon + 3 * scale),
        scale * 0.72,
        facing="left",
        fill=(10, 14, 22, 235),
    )
    # Closest ship, left foreground — long battleship profile
    draw_battleship(
        img,
        (int(W * 0.24), horizon + 12 * scale),
        scale * 1.22,
        facing="left",
        fill=(6, 8, 14, 255),
    )

    # Waving flag on the right, with headroom so the finial is not cropped
    fw, fh = int(W * 0.44), int(H * 0.38)
    flat = make_flat_flag(fw, fh)
    waved = wave_flag(flat, amp_frac=0.11, cycles=2.05, phase=0.5)
    fx = int(W * 0.54) if flag_on_right else int(W * 0.08)
    fy = int(H * 0.13)
    # Soft drop shadow
    alpha = waved.split()[3]
    sh = Image.new("RGBA", waved.size, (0, 0, 0, 160))
    sh.putalpha(alpha.point(lambda a: int(a * 0.45)))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=8 * scale / 2))
    img.alpha_composite(sh, (fx + 8 * scale, fy + 10 * scale))
    img.alpha_composite(waved, (fx, fy))

    # Thin flag staff from below the finial down to the water
    staff = ImageDraw.Draw(img)
    staff_x = fx + 2 * scale
    finial_top = fy - 14 * scale
    staff.rectangle(
        [staff_x - 2 * scale, finial_top + 8 * scale, staff_x + 2 * scale, horizon + 6 * scale],
        fill=(40, 32, 22, 255),
    )
    staff.ellipse(
        [staff_x - 5 * scale, finial_top, staff_x + 5 * scale, finial_top + 10 * scale],
        fill=(*GOLD, 255),
    )

    # Faint, wavy reflection of the flag on the water
    refl_h = int(fh * 0.55)
    refl = waved.transpose(Image.FLIP_TOP_BOTTOM).resize((fw, refl_h), Image.Resampling.LANCZOS)
    # Darken and reduce opacity
    ra = np.array(refl)
    fade = np.linspace(0.28, 0.0, max(refl_h, 1), dtype=np.float32)[:, None]
    ra[:, :, 3] = (ra[:, :, 3].astype(np.float32) * fade).astype(np.uint8)
    ra[:, :, :3] = (ra[:, :, :3].astype(np.float32) * 0.35).astype(np.uint8)
    refl = Image.fromarray(ra, "RGBA").filter(ImageFilter.GaussianBlur(radius=2.5 * scale / 2))
    img.alpha_composite(refl, (fx, horizon + 4 * scale))

    # Soft vignette
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, W, H], fill=255)
    # darker edges
    for i, a in enumerate(range(0, 90, 6)):
        vd.rectangle([i, i, W - 1 - i, H - 1 - i], outline=255 - a)
    vig = vig.filter(ImageFilter.GaussianBlur(radius=40))
    # mix toward deep navy at edges
    navy_layer = Image.new("RGBA", (W, H), (*NAVY_DEEP, 255))
    # invert vignette so edges are more navy
    inv = vig.point(lambda p: 90 - p * 90 // 255)
    navy_layer.putalpha(inv)
    img.alpha_composite(navy_layer)

    img = img.convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
    return img


def write_feed_html(hero_path, html_path):
    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
{FONT_CSS}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    width: 1080px;
    height: 1080px;
    overflow: hidden;
    font-family: 'Poppins', sans-serif;
    background: #FFFFFF;
  }}
  .top-kicker {{
    position: absolute;
    left: 0; top: 0;
    width: 1080px; height: 46px;
    background: #111E34;
    border-bottom: 2px solid #C5A55A;
    display: flex; align-items: center; justify-content: center;
    color: #F3E5AB;
    font-size: 16.5px; font-weight: 700;
    letter-spacing: 2.2px;
    text-transform: uppercase;
    white-space: nowrap;
    padding: 0 20px;
  }}
  .banner-wrap {{
    position: absolute;
    left: 0; top: 46px;
    width: 1080px; height: 470px;
    background: #111E34;
    overflow: hidden;
  }}
  .banner-wrap img {{
    width: 1080px; height: 470px;
    object-fit: cover;
    object-position: center 42%;
    display: block;
  }}
  .banner-overlay {{
    position: absolute; inset: 0;
    background: linear-gradient(180deg, rgba(17,30,52,0.08) 0%, rgba(17,30,52,0.0) 50%, rgba(17,30,52,0.55) 100%);
    display: flex; flex-direction: column;
    align-items: center; justify-content: flex-end;
    padding: 24px 48px;
  }}
  .hero-badge {{
    background: rgba(17, 30, 52, 0.86);
    border: 1.5px solid #C5A55A;
    color: #F3E5AB;
    font-size: 16px; font-weight: 700;
    letter-spacing: 3px;
    padding: 5px 22px;
    border-radius: 30px;
    text-transform: uppercase;
  }}
  .cta-strip {{
    position: absolute;
    left: 0; top: 516px;
    width: 1080px; height: 70px;
    background: #B91C1C;
    border-top: 3px solid #C5A55A;
    display: flex; align-items: center; justify-content: center;
    color: #FFFFFF;
    font-weight: 700; font-size: 21px;
    letter-spacing: 2.2px;
    text-transform: uppercase;
  }}
  .info {{
    position: absolute;
    left: 0; top: 586px;
    width: 1080px; height: 406px;
    background: #FFFFFF;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    text-align: center;
    padding: 0 56px;
  }}
  .org-kicker {{
    font-size: 17px; font-weight: 700;
    letter-spacing: 2.4px;
    color: #B91C1C;
    text-transform: uppercase;
  }}
  .event-title {{
    font-size: 46px; font-weight: 800;
    color: #111E34;
    line-height: 1.12;
    margin-top: 8px;
  }}
  .event-sub {{
    font-size: 24px; font-weight: 600;
    color: #1E3A8A;
    margin-top: 8px;
  }}
  .event-msg {{
    font-size: 22px; font-weight: 600;
    color: #334155;
    margin-top: 14px;
    line-height: 1.35;
    max-width: 920px;
  }}
  .vet-pill {{
    margin-top: 22px;
    background: #F1F5F9;
    border: 1.5px solid #C5A55A;
    border-radius: 40px;
    padding: 7px 28px;
    font-size: 19px; font-weight: 600;
    color: #111E34;
  }}
  .foot {{
    position: absolute;
    left: 0; top: 992px;
    width: 1080px; height: 88px;
    background: #C82020;
    border-top: 4px solid #111E34;
    color: #FFFFFF;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px; font-weight: 700;
    letter-spacing: 0.3px;
  }}
</style>
</head>
<body>
  <div class="top-kicker">★ NATIONAL PEARL HARBOR REMEMBRANCE DAY · DECEMBER 7, 2026 ★</div>
  <div class="banner-wrap">
    <img src="{hero_path}" alt="Original remembrance illustration of an American flag and ship silhouettes at dawn">
    <div class="banner-overlay">
      <div class="hero-badge">DECEMBER 7, 1941  •  85 YEARS</div>
    </div>
  </div>
  <div class="cta-strip">WE REMEMBER  •  WE HONOR  •  WE NEVER FORGET</div>
  <div class="info">
    <div class="org-kicker">MONDAY, DECEMBER 7, 2026 • 85TH ANNIVERSARY</div>
    <div class="event-title">REMEMBERING PEARL HARBOR</div>
    <div class="event-sub">December 7, 1941</div>
    <div class="event-msg">We honor the 2,403 Americans who lost their lives</div>
    <div class="vet-pill">USMC Veteran  •  Veteran Assisting Veterans</div>
  </div>
  <div class="foot">Lenny Zbinden | REALTOR® | Redfin | NV Lic. S.0042232</div>
</body>
</html>
"""
    html_path.write_text(html)


def write_story_html(hero_path, html_path):
    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
{FONT_CSS}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    font-family: 'Poppins', sans-serif;
    background: #FFFFFF;
  }}
  .top {{
    position: absolute;
    left: 0; top: 0;
    width: 1080px; height: 300px;
    background: linear-gradient(180deg, #0D182B 0%, #1B2E4B 100%);
    border-bottom: 3px solid #C5A55A;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    text-align: center;
    padding: 36px 48px 24px;
  }}
  .story-badge {{
    background: rgba(197, 165, 90, 0.16);
    border: 1.5px solid #C5A55A;
    color: #F3E5AB;
    font-size: 16px; font-weight: 700;
    letter-spacing: 1.8px;
    padding: 6px 20px;
    border-radius: 30px;
    text-transform: uppercase;
  }}
  .story-h1 {{
    color: #FFFFFF;
    font-size: 46px; font-weight: 800;
    letter-spacing: 0.5px;
    margin-top: 16px;
    line-height: 1.1;
  }}
  .story-h2 {{
    color: #F3E5AB;
    font-size: 22px; font-weight: 600;
    margin-top: 10px;
    letter-spacing: 0.4px;
  }}
  .banner-wrap {{
    position: absolute;
    left: 0; top: 300px;
    width: 1080px; height: 620px;
    background: #111E34;
    overflow: hidden;
  }}
  .banner-wrap img {{
    width: 1080px; height: 620px;
    object-fit: cover;
    object-position: center 40%;
    display: block;
  }}
  .cta-strip {{
    position: absolute;
    left: 0; top: 920px;
    width: 1080px; height: 72px;
    background: #B91C1C;
    border-top: 3px solid #C5A55A;
    border-bottom: 3px solid #881337;
    display: flex; align-items: center; justify-content: center;
    color: #FFFFFF;
    font-weight: 700; font-size: 22px;
    letter-spacing: 2px;
    text-transform: uppercase;
  }}
  .info {{
    position: absolute;
    left: 0; top: 992px;
    width: 1080px; height: 816px;
    background: #FFFFFF;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    text-align: center;
    padding: 0 64px 12px;
  }}
  .org-kicker {{
    font-size: 18px; font-weight: 700;
    letter-spacing: 2.2px;
    color: #B91C1C;
    text-transform: uppercase;
  }}
  .event-title {{
    font-size: 50px; font-weight: 800;
    color: #111E34;
    line-height: 1.12;
    margin-top: 10px;
  }}
  .event-sub {{
    font-size: 26px; font-weight: 600;
    color: #1E3A8A;
    margin-top: 10px;
  }}
  .event-msg {{
    font-size: 24px; font-weight: 600;
    color: #334155;
    margin-top: 16px;
    line-height: 1.35;
    max-width: 900px;
  }}
  .card {{
    margin-top: 28px;
    width: 900px;
    background: #F8FAFC;
    border: 1.5px solid #E2E8F0;
    border-left: 8px solid #111E34;
    text-align: left;
    padding: 18px 28px;
  }}
  .detail-row {{
    display: flex; align-items: baseline;
    padding: 8px 0;
  }}
  .detail-label {{
    width: 210px;
    flex: none;
    font-size: 18px; font-weight: 800;
    letter-spacing: 1.5px;
    color: #B91C1C;
    text-transform: uppercase;
  }}
  .detail-val {{
    font-size: 22px; font-weight: 600;
    color: #1E293B;
    line-height: 1.3;
  }}
  .vet-pill {{
    margin-top: 26px;
    background: #111E34;
    border: 2px solid #C5A55A;
    border-radius: 40px;
    padding: 10px 32px;
    font-size: 20px; font-weight: 600;
    color: #FFFFFF;
  }}
  .foot {{
    position: absolute;
    left: 0; top: 1808px;
    width: 1080px; height: 112px;
    background: #C82020;
    border-top: 5px solid #111E34;
    color: #FFFFFF;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px; font-weight: 700;
    padding-bottom: 10px;
  }}
</style>
</head>
<body>
  <div class="top">
    <div class="story-badge">★ DECEMBER 7, 2026 • 85TH ANNIVERSARY ★</div>
    <div class="story-h1">REMEMBERING PEARL HARBOR</div>
    <div class="story-h2">We honor the 2,403 Americans who lost their lives</div>
  </div>
  <div class="banner-wrap">
    <img src="{hero_path}" alt="Original remembrance illustration of an American flag and ship silhouettes at dawn">
  </div>
  <div class="cta-strip">WE REMEMBER  •  WE HONOR  •  WE NEVER FORGET</div>
  <div class="info">
    <div class="org-kicker">NATIONAL PEARL HARBOR REMEMBRANCE DAY</div>
    <div class="event-title">DECEMBER 7, 1941</div>
    <div class="event-sub">A day we will never forget</div>
    <div class="event-msg">Today we pause to honor the 2,403 service members and civilians killed in the attack on Pearl Harbor.</div>
    <div class="card">
      <div class="detail-row">
        <div class="detail-label">Date</div>
        <div class="detail-val">December 7, 1941</div>
      </div>
      <div class="detail-row">
        <div class="detail-label">Honoring</div>
        <div class="detail-val">2,403 Americans who lost their lives</div>
      </div>
      <div class="detail-row">
        <div class="detail-label">Today</div>
        <div class="detail-val">Monday, December 7, 2026 · 85th anniversary</div>
      </div>
    </div>
    <div class="vet-pill">USMC Veteran  •  Veteran Assisting Veterans</div>
  </div>
  <div class="foot">Lenny Zbinden | REALTOR® | Redfin | NV Lic. S.0042232</div>
</body>
</html>
"""
    html_path.write_text(html)


def main():
    SRC.mkdir(parents=True, exist_ok=True)

    hero_feed = SRC / "hero-feed.png"
    hero_story = SRC / "hero-story.png"
    print("Drawing hero art...")
    paint_hero(1080, 470, horizon_ratio=0.62).save(hero_feed, "PNG", optimize=True)
    paint_hero(1080, 620, horizon_ratio=0.58).save(hero_story, "PNG", optimize=True)

    feed_html = SRC / "feed.html"
    story_html = SRC / "story.html"
    write_feed_html(hero_feed.as_uri(), feed_html)
    write_story_html(hero_story.as_uri(), story_html)

    feed_out = OUT / "pearl-harbor-2026-feed.png"
    story_out = OUT / "pearl-harbor-2026-story.png"

    print("Rendering final graphics...")
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]
        )
        pf = browser.new_page(viewport={"width": 1080, "height": 1080}, device_scale_factor=1)
        pf.goto(feed_html.as_uri(), wait_until="networkidle")
        pf.screenshot(path=str(feed_out), clip={"x": 0, "y": 0, "width": 1080, "height": 1080})
        pf.close()

        ps = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        ps.goto(story_html.as_uri(), wait_until="networkidle")
        ps.screenshot(path=str(story_out), clip={"x": 0, "y": 0, "width": 1080, "height": 1920})
        ps.close()
        browser.close()

    print(f"Wrote {feed_out} ({feed_out.stat().st_size} bytes)")
    print(f"Wrote {story_out} ({story_out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
