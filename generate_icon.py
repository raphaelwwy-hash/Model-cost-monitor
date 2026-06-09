#!/usr/bin/env python3
"""Generate comic-style icon for Model Cost Monitor (Plan B)."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math

SIZE = 1024
OUT = "/Users/wwy/Scripts/ai-balance/icon.png"

# ── palette ──────────────────────────────────
BG       = "#F8F4E8"   # warm paper
INK      = "#1A1A1A"   # comic outlines
INK2     = "#444444"   # thin lines
CRT_CASE = "#D9C9A8"   # beige CRT body
CRT_DARK = "#B8A080"   # CRT shadow side
CRT_BEZEL= "#3A3A3A"   # dark bezel
CRT_SCR  = "#0A2E0A"   # deep green screen
TXT_GRN  = "#33FF33"   # terminal green
TXT_DIM  = "#1A8C1A"   # dim green
SKIN     = "#FDDCB5"   # skin
HAIR     = "#2D2D2D"   # hair
SHIRT    = "#4A7FB5"   # shirt blue
SWEAT    = "#6AC4E8"   # sweat
RED      = "#E60012"   # exclaim
GOLD     = "#E6B800"   # money
GOLD2    = "#FFD700"   # bright gold
BAN_BG   = "#151515"   # banner bg
BAN_TXT  = "#FFFFFF"   # banner text
DESK     = "#8B7355"   # wooden desk

# ── fonts ────────────────────────────────────
try:
    fmono = ImageFont.truetype("/System/Library/Fonts/SFNSMono.ttf", 42)
    fmono_sm = ImageFont.truetype("/System/Library/Fonts/SFNSMono.ttf", 26)
    fmono_xs = ImageFont.truetype("/System/Library/Fonts/SFNSMono.ttf", 20)
    fbold  = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 64)
    fbold_sm = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 36)
    freg   = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 32)
except:
    fmono = fmono_sm = fmono_xs = ImageFont.load_default()
    fbold = fbold_sm = freg = ImageFont.load_default()

def thick_rect(draw, xy, fill, outline, width):
    """Draw rect with thick outline."""
    x0, y0, x1, y1 = xy
    draw.rectangle(xy, fill=fill, outline=outline, width=width)

def thick_ellipse(draw, xy, fill, outline, width):
    draw.ellipse(xy, fill=fill, outline=outline, width=width)

def thick_line(draw, xy, fill, width):
    draw.line(xy, fill=fill, width=width)

def exclaim_bubble(draw, cx, cy, r):
    """Red circle with white !"""
    thick_ellipse(draw, (cx-r, cy-r, cx+r, cy+r), RED, INK, 6)
    # white exclamation mark
    draw.line([(cx, cy-r+14), (cx, cy-6)], fill="white", width=10)
    draw.ellipse((cx-5, cy+6, cx+5, cy+16), fill="white")

def sweat_drop(draw, x, y, s):
    """Blue teardrop."""
    pts = [(x, y), (x-s, y+int(s*1.4)), (x, y+int(s*1.8)), (x+s, y+int(s*1.4))]
    # approximate teardrop with ellipse + triangle
    draw.ellipse((x-s//2, y, x+s//2, y+s*2), fill=SWEAT, outline=INK, width=4)

def flying_coin(draw, x, y, s, alpha=1.0):
    """Gold ¥ symbol with trail."""
    draw.line([(x-3, y-int(s*1.2)), (x-3, y+int(s*1.2))], fill=GOLD, width=4)
    draw.line([(x-12, y-int(s*0.6)), (x+6, y-int(s*0.6))], fill=GOLD, width=4)
    draw.line([(x-9, y+int(s*0.6)), (x+3, y+int(s*0.6))], fill=GOLD, width=4)
    # motion lines behind
    for i in range(3):
        lx = x + 12 + i*8
        ly = y - i*6
        draw.line([(lx, ly), (lx+6, ly+3)], fill=INK2, width=3)

def scanlines(draw, sx, sy, ex, ey):
    """Horizontal scanlines on screen."""
    for ly in range(sy, ey, 8):
        if ly % 16 < 8:
            draw.line([(sx+2, ly), (ex-2, ly)], fill=(10, 46, 10, 30))

def draw_person(draw):
    """Person sitting at desk, anxious, hands on head."""
    lw = 7  # line width

    # ── chair / body ──
    # torso
    draw.rectangle((220, 380, 310, 540), fill=SHIRT, outline=INK, width=lw)
    # collar v-shape
    draw.line([(240, 380), (265, 420), (290, 380)], fill=INK, width=lw)

    # ── desk ──
    thick_rect(draw, (140, 540, 430, 580), DESK, INK, lw)
    # desk legs
    draw.line([(170, 580), (170, 680)], fill=INK, width=lw)
    draw.line([(400, 580), (400, 680)], fill=INK, width=lw)
    # desk front panel
    draw.rectangle((150, 580, 420, 670), fill=DESK, outline=INK, width=lw)

    # ── arms and hands ──
    # left arm from shoulder to head
    thick_line(draw, [(220, 400), (180, 340), (175, 270)], INK, lw+2)
    # right arm
    thick_line(draw, [(310, 400), (350, 340), (355, 270)], INK, lw+2)

    # hands (circles on head)
    thick_ellipse(draw, (155, 250, 195, 290), SKIN, INK, lw)
    thick_ellipse(draw, (335, 250, 375, 290), SKIN, INK, lw)

    # ── head ──
    thick_ellipse(draw, (190, 170, 340, 340), SKIN, INK, lw)

    # hair
    draw.pieslice((185, 155, 345, 270), 180, 360, fill=HAIR)
    draw.ellipse((185, 155, 345, 270), outline=INK, width=lw)
    # hair spikes
    pts_hair = [(200,160),(220,130),(250,150),(270,120),(295,145),(320,130),(340,155)]
    draw.polygon(pts_hair + [(340,170),(200,170)], fill=HAIR)
    for p in pts_hair:
        draw.line([(265,170),(p[0],p[1])], fill=INK, width=lw-2)

    # ── face - worried ──
    # eyes (angled down toward center = worried)
    # left eye
    draw.line([(215, 240), (245, 255)], fill=INK, width=6)
    draw.line([(215, 240), (225, 250)], fill=INK, width=6)  # eyebrow
    # right eye
    draw.line([(315, 240), (285, 255)], fill=INK, width=6)
    draw.line([(315, 240), (305, 250)], fill=INK, width=6)  # eyebrow
    # pupils (small dots looking at screen)
    draw.ellipse((228, 245, 236, 253), fill=INK)
    draw.ellipse((294, 245, 302, 253), fill=INK)

    # mouth - wide open worried oval
    thick_ellipse(draw, (240, 280, 290, 310), INK, INK, 6)
    # tongue inside
    draw.ellipse((252, 295, 278, 308), fill=RED)

    # ── sweat drops ──
    sweat_drop(draw, 350, 180, 16)
    sweat_drop(draw, 370, 210, 12)
    sweat_drop(draw, 175, 190, 14)
    # flying sweat
    sweat_drop(draw, 385, 160, 10)
    sweat_drop(draw, 160, 170, 11)
    # motion lines for sweat
    draw.line([(360, 200), (370, 210)], fill=INK2, width=3)
    draw.line([(170, 200), (160, 210)], fill=INK2, width=3)

    # ── exclamation bubble ──
    exclaim_bubble(draw, 265, 120, 30)

    # ── tension lines around head ──
    for a in [30, 60, 120, 150, 210, 240, 300, 330]:
        rad = math.radians(a)
        x1 = 265 + 105 * math.cos(rad)
        y1 = 255 + 105 * math.sin(rad)
        x2 = 265 + 125 * math.cos(rad)
        y2 = 255 + 125 * math.sin(rad)
        draw.line([(x1, y1), (x2, y2)], fill=INK2, width=3)

def draw_crt(draw):
    """Old CRT monitor with green screen showing balance depletion."""
    lw = 7

    # ── CRT stand ──
    thick_rect(draw, (685, 700, 795, 760), CRT_CASE, INK, lw)

    # ── CRT body ──
    thick_rect(draw, (565, 200, 915, 700), CRT_CASE, INK, lw)
    # 3D shadow on right/bottom
    draw.rectangle((905, 200, 915, 700), fill=CRT_DARK)
    draw.rectangle((565, 690, 915, 700), fill=CRT_DARK)
    # top highlight
    draw.rectangle((570, 200, 905, 210), fill=(240, 220, 190))

    # ── Bezel ──
    thick_rect(draw, (595, 240, 885, 670), CRT_BEZEL, INK, lw)
    # inner bevel
    draw.rectangle((600, 245, 880, 665), fill="#505050")
    draw.rectangle((602, 247, 878, 663), fill=CRT_BEZEL)

    # ── Screen ──
    screen = (615, 258, 865, 655)
    thick_rect(draw, screen, CRT_SCR, INK, lw)
    # screen glow (subtle green)
    for _ in range(2):
        draw.rectangle((screen[0]+2, screen[1]+2, screen[2]-2, screen[3]-2),
                       fill=None, outline=(51, 200, 51, 40), width=20)

    # ── Scanlines ──
    scanlines(draw, 615, 260, 865, 653)

    # ── Screen content ──
    sx, sy = screen[0] + 15, screen[1] + 18

    # top status bar
    draw.rectangle((sx, sy, screen[2]-15, sy+28), fill=(0, 30, 0))
    draw.text((sx+5, sy+2), "● ● ●", fill=TXT_DIM, font=fmono_xs)

    # Command prompt
    y = sy + 42
    draw.text((sx, y), "> model-cost-monitor", fill=TXT_GRN, font=fmono_sm)
    # blinking cursor
    draw.rectangle((sx+280, y+3, sx+296, y+24), fill=TXT_GRN)

    # Balance lines
    y = sy + 85
    draw.text((sx, y), "D: ¥38.50 ▼", fill=TXT_GRN, font=fmono)
    y += 55
    draw.text((sx, y), "K: ¥12.00 ▼", fill=TXT_DIM, font=fmono)
    # downward arrows animated
    draw.line([(sx+195, y-40), (sx+195, y-22)], fill=RED, width=4)
    draw.line([(sx+195, y+15), (sx+195, y+33)], fill=RED, width=4)
    draw.polygon([(sx+188, y-22), (sx+202, y-22), (sx+195, y-14)], fill=RED)
    draw.polygon([(sx+188, y+33), (sx+202, y+33), (sx+195, y+41)], fill=RED)

    # Cost center
    y = sy + 180
    draw.text((sx, y), "/ COST /", fill=RED, font=fbold_sm)
    # warning border around COST
    draw.rectangle((sx-4, y-4, sx+130, y+40), fill=None, outline=RED, width=3)

    # Bottom status
    y = sy + 250
    draw.text((sx, y), "BALANCE: -- WARNING --", fill=RED, font=fmono_sm)

    # ── Screen glare / reflection ──
    # diagonal glare line
    glare_pts = [(screen[0]+60, screen[1]+10), (screen[0]+10, screen[1]+60)]
    draw.line(glare_pts, fill=(60, 140, 60, 50), width=30)

    # power LED
    thick_ellipse(draw, (590, 710, 600, 720), "#33FF33", INK, 2)

    # brand badge on CRT
    thick_rect(draw, (660, 710, 820, 735), "#555555", INK, 3)
    draw.text((675, 709), "BALANCE", fill="#999999", font=fmono_xs)

def draw_panel_divider(draw):
    """Vertical dashed comic panel divider."""
    cy = 120
    while cy < 820:
        draw.line([(510, cy), (510, cy+18)], fill=INK, width=4)
        cy += 36

def draw_flying_money(draw):
    """Money symbols flying out of the CRT screen."""
    src_x, src_y = 740, 350
    targets = [
        (840, 140),  # top right
        (780, 90),   # very top
        (880, 200),  # far right
        (810, 110),  # top-mid
        (920, 150),  # far top-right
    ]
    for tx, ty in targets:
        # trail
        for i in range(4):
            px = src_x + (tx - src_x) * i / 4
            py = src_y + (ty - src_y) * i / 4
            draw.line([(px-2, py-2), (px+2, py+2)], fill=GOLD, width=3)

        # ¥ symbol
        r = 16
        draw.line([(tx, ty-r), (tx, ty+r)], fill=GOLD2, width=5)
        draw.line([(tx-12, ty-r//2), (tx+6, ty-r//2)], fill=GOLD2, width=4)
        draw.line([(tx-9, ty+r//2), (tx+3, ty+r//2)], fill=GOLD2, width=4)
        # glow
        draw.ellipse((tx-12, ty-12, tx+12, ty+12), fill=None, outline=GOLD2, width=2)

    # speed lines (horizontal lines showing fast movement)
    for i in range(6):
        lx = 770 + i*18
        ly = 300 - i*10
        draw.line([(lx, ly), (lx+20, ly+10)], fill=INK2, width=3)

def draw_banner(draw):
    """Bottom banner with title."""
    lw = 7
    thick_rect(draw, (30, 830, 994, 990), BAN_BG, INK, lw)
    # top accent line
    draw.rectangle((30, 830, 994, 840), fill=RED)

    # Title text
    txt = "MODEL COST MONITOR"
    bbox = draw.textbbox((0, 0), txt, font=fbold)
    tw = bbox[2] - bbox[0]
    tx = (1024 - tw) // 2
    draw.text((tx, 880), txt, fill=BAN_TXT, font=fbold)

    # Subtitle
    sub = "AI 余额监控"
    bbox = draw.textbbox((0, 0), sub, font=fbold_sm)
    tw = bbox[2] - bbox[0]
    tx = (1024 - tw) // 2
    draw.text((tx, 945), sub, fill=RED, font=fbold_sm)

def draw_comic_frame(draw):
    """Outer comic frame."""
    lw = 12
    draw.rectangle((15, 15, 1009, 1009), fill=None, outline=INK, width=lw)
    # inner thin frame
    draw.rectangle((34, 34, 990, 990), fill=None, outline=INK2, width=2)

# ───────────────────────────────────────────
# MAIN
# ───────────────────────────────────────────
img = Image.new("RGBA", (SIZE, SIZE), BG)
draw = ImageDraw.Draw(img)

draw_comic_frame(draw)
draw_panel_divider(draw)
draw_person(draw)
draw_crt(draw)
draw_flying_money(draw)
draw_banner(draw)

# ── rounded rectangle mask (macOS icon style) ──
mask = Image.new("L", (SIZE, SIZE), 0)
mask_draw = ImageDraw.Draw(mask)
r = int(SIZE * 0.22)
mask_draw.rounded_rectangle((0, 0, SIZE-1, SIZE-1), r, fill=255)

final = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
final.paste(img, (0, 0), mask)

# ── add drop shadow ──
shadow = Image.new("RGBA", (SIZE + 80, SIZE + 80), (0, 0, 0, 0))
shadow_mask = Image.new("L", (SIZE + 80, SIZE + 80), 0)
sm = ImageDraw.Draw(shadow_mask)
sm.rounded_rectangle((40, 40, SIZE+39, SIZE+39), r, fill=70)
for i in range(3):
    shadow.paste((0, 0, 0, 20), (40, 40), shadow_mask)
shadow = shadow.filter(ImageFilter.GaussianBlur(24))

result = Image.new("RGBA", (SIZE + 80, SIZE + 80), (0, 0, 0, 0))
result.paste(shadow, (0, 0))
result.paste(final, (40, 40))
result = result.crop((40, 40, SIZE+40, SIZE+40))

# ── save ──
result.save(OUT, "PNG")
os.system(f"open {OUT}")
print(f"Done → {OUT}")
