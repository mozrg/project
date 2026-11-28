import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT_TEX = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\textures_v4"
os.makedirs(OUT_TEX, exist_ok=True)

FONT_DIR = r"C:\Windows\Fonts"


def load_font(names, size):
    for n in names:
        p = os.path.join(FONT_DIR, n)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


F_MONO = lambda sz: load_font(["consolab.ttf", "consola.ttf", "arialbd.ttf"], sz)
F_SANS_BD = lambda sz: load_font(["segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"], sz)


def save_pbr(prefix, albedo_img, metal_img, rough_img):
    a_rgb = albedo_img.convert("RGB")
    m_l = metal_img.convert("L")
    r_l = rough_img.convert("L")
    a_rgb.save(os.path.join(OUT_TEX, f"{prefix}_albedo.png"))
    m_l.save(os.path.join(OUT_TEX, f"{prefix}_metal.png"))
    r_l.save(os.path.join(OUT_TEX, f"{prefix}_rough.png"))
    ao = Image.new("L", a_rgb.size, 255)
    orm = Image.merge("RGB", (ao, r_l, m_l))
    orm.save(os.path.join(OUT_TEX, f"{prefix}_orm.png"))


def draw_centered_text(draw, box, text, font, fill):
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = (x0 + x1 - tw) * 0.5 - bb[0]
    ty = (y0 + y1 - th) * 0.5 - bb[1]
    draw.text((tx, ty), text, font=font, fill=fill)


# =========================================================================
# 1. KEYCHRON 75% ANSI + SCULPTED WIRELESS MOUSE ATLAS (2048 x 1024)
#    Exact 16.0u across all 6 rows (16 * 96 = 1536 px)
# =========================================================================
def build_keyboard_v4():
    W, H = 2048, 1024
    albedo = Image.new("RGB", (W, H), (40, 45, 54))
    metal = Image.new("L", (W, H), 8)
    rough = Image.new("L", (W, H), 135)

    da = ImageDraw.Draw(albedo)
    dm = ImageDraw.Draw(metal)
    dr = ImageDraw.Draw(rough)

    ROWS = [
        [("ESC", 1.0, "acc"), ("", 0.25, "gap"),
         ("F1", 1.0, "lt"), ("F2", 1.0, "lt"), ("F3", 1.0, "lt"), ("F4", 1.0, "lt"), ("", 0.25, "gap"),
         ("F5", 1.0, "dk"), ("F6", 1.0, "dk"), ("F7", 1.0, "dk"), ("F8", 1.0, "dk"), ("", 0.25, "gap"),
         ("F9", 1.0, "lt"), ("F10", 1.0, "lt"), ("F11", 1.0, "lt"), ("F12", 1.0, "lt"), ("", 0.25, "gap"),
         ("", 1.0, "knob")],
        [("~", 1.0, "dk"), ("1", 1.0, "lt"), ("2", 1.0, "lt"), ("3", 1.0, "lt"), ("4", 1.0, "lt"), ("5", 1.0, "lt"),
         ("6", 1.0, "lt"), ("7", 1.0, "lt"), ("8", 1.0, "lt"), ("9", 1.0, "lt"), ("0", 1.0, "lt"), ("-", 1.0, "lt"),
         ("=", 1.0, "lt"), ("BACK", 2.0, "dk"), ("DEL", 1.0, "dk")],
        [("TAB", 1.5, "dk"), ("Q", 1.0, "lt"), ("W", 1.0, "lt"), ("E", 1.0, "lt"), ("R", 1.0, "lt"), ("T", 1.0, "lt"),
         ("Y", 1.0, "lt"), ("U", 1.0, "lt"), ("I", 1.0, "lt"), ("O", 1.0, "lt"), ("P", 1.0, "lt"), ("[", 1.0, "lt"),
         ("]", 1.0, "lt"), ("\\", 1.5, "dk"), ("PGUP", 1.0, "dk")],
        [("CAPS", 1.75, "dk"), ("A", 1.0, "lt"), ("S", 1.0, "lt"), ("D", 1.0, "lt"), ("F", 1.0, "lt"), ("G", 1.0, "lt"),
         ("H", 1.0, "lt"), ("J", 1.0, "lt"), ("K", 1.0, "lt"), ("L", 1.0, "lt"), (";", 1.0, "lt"), ("'", 1.0, "lt"),
         ("ENTER", 2.25, "acc2"), ("PGDN", 1.0, "dk")],
        [("SHIFT", 2.25, "dk"), ("Z", 1.0, "lt"), ("X", 1.0, "lt"), ("C", 1.0, "lt"), ("V", 1.0, "lt"), ("B", 1.0, "lt"),
         ("N", 1.0, "lt"), ("M", 1.0, "lt"), (",", 1.0, "lt"), (".", 1.0, "lt"), ("/", 1.0, "lt"),
         ("SHIFT", 1.75, "dk"), ("^", 1.0, "acc2"), ("END", 1.0, "dk")],
        [("CTRL", 1.25, "dk"), ("WIN", 1.25, "dk"), ("ALT", 1.25, "dk"), ("", 6.25, "dk"),
         ("ALT", 1.0, "dk"), ("FN", 1.0, "dk"), ("CTRL", 1.0, "dk"),
         ("<", 1.0, "acc2"), ("v", 1.0, "acc2"), (">", 1.0, "acc2")],
    ]

    PAL = {
        "lt": ((176, 182, 192), (126, 132, 142), (24, 28, 36)),
        "dk": ((54, 60, 72), (36, 40, 48), (240, 244, 250)),
        "acc": ((228, 84, 48), (176, 56, 30), (255, 255, 255)),
        "acc2": ((42, 128, 224), (28, 88, 168), (250, 252, 255)),
    }

    U_PX = 96.0
    ROW_H = 168.0
    f_1ch = F_SANS_BD(42)
    f_2ch = F_SANS_BD(30)
    f_word = F_SANS_BD(22)

    for r_i, cols in enumerate(ROWS):
        y0 = int(r_i * ROW_H) + 6
        y1 = int((r_i + 1) * ROW_H) - 6
        cur_u = 0.0
        for label, wu, kind in cols:
            x0 = int(cur_u * U_PX) + 4
            cur_u += wu
            x1 = int(cur_u * U_PX) - 4
            if kind in ("gap", "knob"):
                continue
            bg, skirt, fg = PAL[kind]
            # Fill outer cell with darker skirt hue for crisp inter-key depth
            da.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=skirt)
            # Clean matte PBT top keycap dish inside [x0+10, y0+10 .. x1-10, y1-10]
            dish = [x0 + 10, y0 + 10, x1 - 10, y1 - 10]
            da.rounded_rectangle(dish, radius=8, fill=bg)
            dr.rounded_rectangle(dish, radius=8, fill=142)
            dm.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=0)
            if label:
                f = f_1ch if len(label) == 1 else (f_2ch if len(label) <= 3 else f_word)
                draw_centered_text(da, dish, label, f, fg)
            elif wu >= 6.0:
                # Subtle stabilizer bar glyph on spacebar
                cx = (dish[0] + dish[2]) // 2
                cy = (dish[1] + dish[3]) // 2
                da.rounded_rectangle([cx - 56, cy - 3, cx + 56, cy + 3], radius=3, fill=(92, 100, 114))

    # Right Zone (x = 1536..2048)
    # 1) Brushed Dark-Gunmetal CNC Aluminum Frame (y = 0..340)
    da.rectangle([1536, 0, W, 340], fill=(46, 52, 62))
    dm.rectangle([1536, 0, W, 340], fill=225)
    dr.rectangle([1536, 0, W, 340], fill=82)
    rng = random.Random(75)
    for _ in range(400):
        yy = rng.randint(4, 336)
        d = rng.randint(-5, 5)
        da.line([(1536, yy), (W, yy)], fill=(46 + d, 52 + d, 62 + d), width=1)

    # 2) Matte Charcoal Switch Plate (y = 340..512)
    da.rectangle([1536, 340, W, 512], fill=(14, 16, 20))
    dm.rectangle([1536, 340, W, 512], fill=15)
    dr.rectangle([1536, 340, W, 512], fill=185)

    # 3) Sculpted Matte Charcoal Wireless Mouse (y = 512..1024)
    da.rectangle([1536, 512, W, H], fill=(28, 32, 40))
    dm.rectangle([1536, 512, W, H], fill=10)
    dr.rectangle([1536, 512, W, H], fill=132)
    mx, my = 1792, 835
    da.ellipse([mx - 24, my - 24, mx + 24, my + 24], outline=(56, 189, 248), width=4)
    draw_centered_text(da, (mx - 22, my - 20, mx + 22, my + 20), "TF", F_SANS_BD(22), (56, 189, 248))

    save_pbr("kb_v4", albedo, metal, rough)


# =========================================================================
# 2. SHARED PCB PBR HELPER + 3 PCBs (Powerbank, AudioAmp, MiniUPS)
# =========================================================================
def build_pcb_canvas(mask_rgb, pour_rgb, trace_rgb, pads, circles, vias, traces, silk_lines, silk_texts, silk_rects, courtyards):
    W, H = 2048, 1280

    def xy2px(x, y):
        return (((x + 0.320) / 0.640) * W, (1.0 - (y + 0.200) / 0.400) * H)

    def r2px(r_m):
        return (r_m / 0.640) * W

    albedo = Image.new("RGB", (W, H), mask_rgb)
    metal = Image.new("L", (W, H), 0)
    rough = Image.new("L", (W, H), 125)

    rng = random.Random(42)
    px_a = albedo.load()
    px_r = rough.load()
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            v = ((x // 4 + y // 4) % 2) * 3 + rng.randint(-2, 2)
            col = (max(0, min(255, mask_rgb[0] + v)), max(0, min(255, mask_rgb[1] + v * 2)), max(0, min(255, mask_rgb[2] + v)))
            rv = 124 + v * 2
            for dy in range(2):
                for dx in range(2):
                    if x + dx < W and y + dy < H:
                        px_a[x + dx, y + dy] = col
                        px_r[x + dx, y + dy] = rv

    da = ImageDraw.Draw(albedo)
    dm = ImageDraw.Draw(metal)
    dr = ImageDraw.Draw(rough)

    # FR4 core swatch corner for outer thickness edge
    da.rectangle([0, 0, 18, 18], fill=(138, 128, 86))
    dr.rectangle([0, 0, 18, 18], fill=185)

    # Copper pour under mask
    p0 = xy2px(-0.295, 0.165)
    p1 = xy2px(0.288, -0.165)
    da.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=26, fill=pour_rgb)
    dr.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=26, fill=104)

    for pts_m, width_m in traces:
        pts_px = [xy2px(x, y) for x, y in pts_m]
        w_px = max(4, int(round(r2px(width_m))))
        da.line(pts_px, fill=trace_rgb, width=w_px, joint="curve")
        dr.line(pts_px, fill=86, width=w_px, joint="curve")
        for x, y in pts_px:
            r = w_px * 0.5
            da.ellipse([x - r, y - r, x + r, y + r], fill=trace_rgb)

    c_gold = (228, 186, 74)
    c_via_ring = (176, 152, 92)
    c_hole = (18, 22, 26)
    c_silk = (240, 245, 242)

    for x, y, r_outer_m, hole_r_m in circles:
        cx, cy = xy2px(x, y)
        ro = r2px(r_outer_m)
        da.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=c_gold, outline=(182, 144, 48), width=2)
        dm.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=250)
        dr.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=52)
        if hole_r_m > 0:
            ri = r2px(hole_r_m)
            da.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=c_hole)
            dm.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=20)
            dr.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=200)

    for x, y, w_m, h_m, rad in pads:
        cx, cy = xy2px(x, y)
        hw, hh = r2px(w_m) * 0.5, r2px(h_m) * 0.5
        box = [cx - hw, cy - hh, cx + hw, cy + hh]
        da.rounded_rectangle(box, radius=rad, fill=c_gold, outline=(182, 144, 48), width=1)
        dm.rounded_rectangle(box, radius=rad, fill=248)
        dr.rounded_rectangle(box, radius=rad, fill=54)

    for vx, vy in vias:
        cx, cy = xy2px(vx, vy)
        ro = r2px(0.0052)
        ri = r2px(0.0022)
        da.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=c_via_ring)
        dm.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=215)
        dr.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=68)
        da.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=c_hole)
        dm.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=0)

    for p_a, p_b, w in silk_lines:
        da.line([xy2px(*p_a), xy2px(*p_b)], fill=c_silk, width=w)
    for x0, y0, x1, y1, w in silk_rects:
        a, b = xy2px(x0, y0), xy2px(x1, y1)
        da.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], outline=c_silk, width=w)

    for cx_m, cy_m, rad_m, cathode_dir in courtyards:
        cc = xy2px(cx_m, cy_m)
        cr = r2px(rad_m)
        da.arc([cc[0] - cr, cc[1] - cr, cc[0] + cr, cc[1] + cr], start=25, end=335, fill=c_silk, width=4)
        if cathode_dir == "left":
            da.pieslice([cc[0] - cr + 4, cc[1] - cr + 4, cc[0] + cr - 4, cc[1] + cr - 4], start=130, end=230, fill=(200, 214, 218))
        elif cathode_dir == "right":
            da.pieslice([cc[0] - cr + 4, cc[1] - cr + 4, cc[0] + cr - 4, cc[1] + cr - 4], start=310, end=410, fill=(200, 214, 218))

    f_md = F_MONO(20)
    f_sm = F_MONO(16)
    for x, y, txt, is_big in silk_texts:
        da.text(xy2px(x, y), txt, font=f_md if is_big else f_sm, fill=c_silk)

    return albedo, metal, rough


def build_pcb_powerbank_v4():
    # Compact USB-C centered at Offset.X = 1.03 -> Blender x = +0.2747, pins at +0.236..+0.246
    # Pads exact match to Boards.List.Powerbank20k (/ 3.75):
    # Pad_Bat1(-0.0213, 0.0907), Pad_Bat2(-0.2720, -0.0907), Pad_Cap(0.1280, 0.1173)
    # Pad_IC_A(0.0640, -0.1173), Pad_IC_B(0.1547, -0.0693), Pad_USBC(0.2240, 0.0160)
    traces = [
        ([(-0.030, 0.0907), (-0.0213, 0.0907), (0.036, 0.076), (0.036, 0.018)], 0.015),
        ([(-0.2720, -0.0907), (-0.2720, -0.135), (0.045, -0.135), (0.0640, -0.1173)], 0.015),
        ([(0.0640, -0.1173), (0.0640, -0.075)], 0.013),
        ([(-0.268, 0.0907), (-0.268, 0.142), (-0.020, 0.142), (0.005, 0.1173), (0.046, 0.1173)], 0.014),
        ([(-0.030, -0.0907), (-0.005, -0.0907), (0.012, -0.074), (0.012, -0.0267)], 0.014),
        ([(0.120, -0.040), (0.140, -0.0693), (0.1547, -0.0693), (0.195, -0.0693), (0.208, -0.056), (0.208, 0.110), (0.190, 0.128), (0.160, 0.128)], 0.013),
        ([(0.160, 0.128), (0.160, 0.045), (0.2240, 0.0160), (0.242, 0.010)], 0.014),
        ([(0.082, 0.1173), (0.1280, 0.1173)], 0.011),
        ([(0.124, -0.068), (0.220, -0.145), (0.255, -0.145)], 0.004),
    ]
    for dy in (-0.012, -0.004, 0.004, 0.012):
        traces.append(([(0.122, dy - 0.015), (0.175, dy), (0.242, dy)], 0.0038))
    for idx, lx in enumerate((0.085, 0.115, 0.145, 0.175)):
        traces.append(([(0.080 + idx * 0.008, -0.080), (lx, -0.145), (lx, -0.168)], 0.0035))

    circles = []
    for hx in (-0.292, 0.292):
        for hy in (-0.172, 0.172):
            circles.append((hx, hy, 0.0185, 0.0095))
    for sx, sy in ((-0.0213, 0.0907), (-0.2720, -0.0907), (0.1280, 0.1173), (0.0640, -0.1173), (0.1547, -0.0693), (0.2240, 0.0160)):
        circles.append((sx, sy, 0.0145, 0.0028))

    icx, icy = 0.0693, -0.0267
    for vx in (-0.016, 0.0, 0.016):
        for vy in (-0.016, 0.0, 0.016):
            circles.append((icx + vx, icy + vy, 0.004, 0.0022))

    pads = [(icx, icy, 0.056, 0.056, 4), (0.044, 0.1173, 0.016, 0.026, 4), (0.084, 0.1173, 0.016, 0.026, 4)]
    for by in (0.0907, -0.0907):
        pads.extend([(-0.268, by, 0.022, 0.040, 5), (-0.030, by, 0.022, 0.040, 5)])
    for p in (-0.033, -0.022, -0.011, 0.0, 0.011, 0.022, 0.033):
        pads.extend([(icx - 0.056, icy + p, 0.017, 0.0068, 2), (icx + 0.056, icy + p, 0.017, 0.0068, 2),
                     (icx + p, icy - 0.056, 0.0068, 0.017, 2), (icx + p, icy + 0.056, 0.0068, 0.017, 2)])
    # Compact USB-C pads around x = +0.244..+0.288
    for py in (-0.015, -0.009, -0.003, 0.003, 0.009, 0.015):
        pads.append((0.242, py, 0.015, 0.0040, 1))
    for tx in (0.258, 0.289):
        for ty in (-0.036, 0.036):
            pads.append((tx, ty, 0.012, 0.010, 2))
    pads.extend([(0.134, 0.128, 0.014, 0.044, 3), (0.186, 0.128, 0.014, 0.044, 3)])
    for rx, ry in ((0.180, -0.022), (0.180, -0.038), (-0.015, -0.155), (0.040, -0.155), (0.068, -0.155)):
        pads.extend([(rx - 0.009, ry, 0.007, 0.012, 2), (rx + 0.009, ry, 0.007, 0.012, 2)])
    for lx in (0.085, 0.115, 0.145, 0.175):
        pads.extend([(lx - 0.007, -0.168, 0.005, 0.009, 1), (lx + 0.007, -0.168, 0.005, 0.009, 1)])

    vias = [(-0.24, 0.184), (-0.17, 0.184), (-0.10, 0.184), (-0.03, 0.184), (-0.24, -0.184), (-0.17, -0.184), (-0.10, -0.184), (0.01, 0.06), (0.01, -0.06), (0.135, 0.05)]
    silk_lines = [((-0.246, 0.1267), (-0.052, 0.1267), 5), ((-0.246, 0.0547), (-0.052, 0.0547), 5),
                  ((-0.246, -0.0547), (-0.052, -0.0547), 5), ((-0.246, -0.1267), (-0.052, -0.1267), 5)]
    silk_rects = [(icx - 0.048, icy + 0.048, icx + 0.048, icy - 0.048, 3)]
    courtyards = [(0.0640, 0.1173, 0.038, "left")]
    silk_texts = [
        (-0.235, 0.158, "TECH FOUNDRY // POWERBANK 20K REV 4.0", True),
        (-0.235, 0.036, "BT1  18650 CELL (+) -->", False),
        (-0.235, -0.025, "BT2  <-- (+) 18650 CELL", False),
        (-0.012, 0.145, "C1 +", False),
        (0.018, 0.056, "U1 IP5356", False),
        (0.142, 0.175, "L1 2R2", False),
        (0.215, 0.068, "J1 USB-C", False),
        (0.082, -0.142, "25  50  75  100%", False),
        (0.240, -0.114, "SW1", False),
        (0.018, -0.138, "VIN", False),
        (0.138, -0.100, "SW", False),
        (0.195, -0.018, "VBUS", False),
    ]
    a, m, r = build_pcb_canvas((14, 86, 44), (20, 108, 54), (28, 134, 66), pads, circles, vias, traces, silk_lines, silk_texts, silk_rects, courtyards)
    save_pbr("pcb_pb_v4", a, m, r)


def build_pcb_amp_v4():
    # AudioAmpHiFi (Cobalt Blue FR4):
    # Sockets: IC1(-0.0267,+0.0107), Coil1(+0.1280,+0.0480), Cap1(-0.1920,+0.0907), Cap2(-0.1920,-0.0853), Jack1(+0.2667,-0.0427)
    # Pads: C1(-0.1280,+0.0907), C2(-0.1280,-0.0853), VCC(-0.0267,+0.1173), GND(-0.0267,-0.1013), OUT(+0.1493,+0.1173), IN(+0.1973,-0.0427)
    traces = [
        ([(-0.1920, 0.0907), (-0.1280, 0.0907), (-0.075, 0.0907), (-0.075, 0.032)], 0.016),
        ([(-0.1920, -0.0853), (-0.1280, -0.0853), (-0.075, -0.0853), (-0.075, -0.024)], 0.016),
        ([(-0.0267, 0.1173), (-0.0267, 0.068)], 0.016),
        ([(-0.0267, -0.1013), (-0.0267, -0.056)], 0.016),
        ([(0.028, 0.030), (0.095, 0.0480), (0.1280, 0.0480), (0.1493, 0.090), (0.1493, 0.1173)], 0.016),
        ([(0.1493, 0.1173), (0.205, 0.130), (0.240, 0.130)], 0.015),
        ([(0.028, -0.012), (0.140, -0.0427), (0.1973, -0.0427), (0.248, -0.0427)], 0.011),
        ([(-0.060, -0.145), (0.040, -0.145), (0.040, -0.0427), (0.1973, -0.0427)], 0.008),
    ]
    circles = []
    for hx in (-0.292, 0.292):
        for hy in (-0.172, 0.172):
            circles.append((hx, hy, 0.0185, 0.0095))
    for sx, sy in ((-0.1280, 0.0907), (-0.1280, -0.0853), (-0.0267, 0.1173), (-0.0267, -0.1013), (0.1493, 0.1173), (0.1973, -0.0427)):
        circles.append((sx, sy, 0.0145, 0.0028))
    icx, icy = -0.0267, 0.0107
    for vx in (-0.016, 0.0, 0.016):
        for vy in (-0.016, 0.0, 0.016):
            circles.append((icx + vx, icy + vy, 0.004, 0.0022))

    pads = [(icx, icy, 0.056, 0.056, 4), (0.102, 0.048, 0.018, 0.018, 3), (0.154, 0.048, 0.018, 0.018, 3)]
    for p in (-0.033, -0.022, -0.011, 0.0, 0.011, 0.022, 0.033):
        pads.extend([(icx - 0.056, icy + p, 0.017, 0.0068, 2), (icx + 0.056, icy + p, 0.017, 0.0068, 2),
                     (icx + p, icy - 0.056, 0.0068, 0.017, 2), (icx + p, icy + 0.056, 0.0068, 0.017, 2)])
    for py in (-0.025, 0.0, 0.025):
        pads.append((0.236, -0.0427 + py, 0.014, 0.010, 2))
    pads.extend([(0.220, 0.125, 0.018, 0.024, 3), (0.260, 0.125, 0.018, 0.024, 3)])

    vias = [(-0.24, 0.18), (-0.10, 0.18), (0.04, 0.18), (-0.24, -0.18), (0.10, -0.18), (0.24, 0.06)]
    silk_rects = [(icx - 0.048, icy + 0.048, icx + 0.048, icy - 0.048, 3), (0.075, 0.088, 0.182, 0.008, 3)]
    courtyards = [(-0.1920, 0.0907, 0.038, "left"), (-0.1920, -0.0853, 0.038, "right")]
    silk_texts = [
        (-0.235, 0.162, "TECH FOUNDRY // HI-FI CLASS-D AMP 2x50W", True),
        (-0.232, 0.038, "C1 470uF (- left)", False),
        (-0.232, -0.135, "C2 470uF (- right)", False),
        (-0.078, 0.080, "U1 TPA3116D2", False),
        (0.085, 0.096, "L1 TOROID", False),
        (0.215, 0.008, "J1 AUDIO 3.5", False),
        (-0.008, 0.122, "VCC", False),
        (-0.008, -0.118, "GND", False),
        (0.115, 0.136, "OUT+", False),
        (0.175, -0.070, "IN_L", False),
    ]
    a, m, r = build_pcb_canvas((16, 46, 108), (22, 62, 140), (38, 92, 186), pads, circles, vias, traces, [], silk_texts, silk_rects, courtyards)
    save_pbr("pcb_amp_v4", a, m, r)


def build_pcb_ups_v4():
    # MiniUPS12V (Matte Black + Gold FR4):
    # Sockets: Bat1(-0.1547,+0.0960), Bat2(-0.1547,-0.0960), Mosfet1(+0.0533,+0.0213), Coil1(+0.0960,-0.0960), USBC1(+0.2747,+0.0160)
    # Pads: B1(-0.0267,+0.0960), B2(-0.2773,-0.0960), GATE(+0.0053,-0.0267), DRAIN(+0.1120,+0.0267), LX(+0.1760,-0.0960), VBUS(+0.2240,+0.0587)
    traces = [
        ([(-0.035, 0.0960), (-0.0267, 0.0960), (0.030, 0.0960), (0.030, 0.0213)], 0.016),
        ([(-0.2773, -0.0960), (-0.2773, -0.145), (-0.010, -0.145), (0.0053, -0.0267)], 0.016),
        ([(0.0053, -0.0267), (0.035, -0.010), (0.0533, 0.015)], 0.014),
        ([(0.0533, 0.0267), (0.1120, 0.0267), (0.145, 0.060), (0.2240, 0.0587)], 0.016),
        ([(0.1120, 0.0267), (0.1120, -0.055), (0.0960, -0.0960)], 0.015),
        ([(0.0960, -0.0960), (0.1760, -0.0960), (0.230, -0.125)], 0.015),
        ([(0.2240, 0.0587), (0.242, 0.022)], 0.013),
    ]
    circles = []
    for hx in (-0.292, 0.292):
        for hy in (-0.172, 0.172):
            circles.append((hx, hy, 0.0185, 0.0095))
    for sx, sy in ((-0.0267, 0.0960), (-0.2773, -0.0960), (0.0053, -0.0267), (0.1120, 0.0267), (0.1760, -0.0960), (0.2240, 0.0587)):
        circles.append((sx, sy, 0.0145, 0.0028))

    pads = []
    for by in (0.0960, -0.0960):
        pads.extend([(-0.252, by, 0.020, 0.040, 5), (-0.056, by, 0.020, 0.040, 5)])
    # TO-220 3 inline pin holes for Q1 MOSFET at (+0.0533, +0.0213)
    for mp in (-0.020, 0.0, 0.020):
        pads.append((0.0533 + mp, 0.0213, 0.012, 0.016, 2))
    # Coil1 2 pads
    pads.extend([(0.068, -0.0960, 0.018, 0.018, 3), (0.124, -0.0960, 0.018, 0.018, 3)])
    # USB-C 6 pads at (+0.242, +0.0160)
    for py in (-0.015, -0.009, -0.003, 0.003, 0.009, 0.015):
        pads.append((0.242, 0.0160 + py, 0.015, 0.0040, 1))

    vias = [(-0.24, 0.18), (-0.14, 0.18), (0.02, 0.18), (0.16, 0.18), (-0.24, -0.18), (0.10, -0.18)]
    silk_lines = [((-0.240, 0.132), (-0.068, 0.132), 5), ((-0.240, 0.060), (-0.068, 0.060), 5),
                  ((-0.240, -0.060), (-0.068, -0.060), 5), ((-0.240, -0.132), (-0.068, -0.132), 5)]
    silk_rects = [(0.012, 0.045, 0.092, -0.004, 3), (0.045, -0.056, 0.148, -0.136, 3)]
    silk_texts = [
        (-0.235, 0.162, "TECH FOUNDRY // MINI-UPS 12V ROUTER PRO", True),
        (-0.235, 0.040, "BT1 18650 (+)->", False),
        (-0.235, -0.032, "BT2 <-(+) 18650", False),
        (0.012, 0.060, "Q1 IRF540N", False),
        (0.048, -0.048, "L1 BOOST 47uH", False),
        (0.215, 0.090, "J1 USB-C IN", False),
        (-0.020, -0.052, "GATE", False),
        (0.105, 0.058, "DRAIN", False),
        (0.165, -0.072, "LX", False),
        (0.188, 0.078, "12V VBUS", False),
        (0.215, -0.165, "DC 12V OUT", False),
    ]
    a, m, r = build_pcb_canvas((22, 24, 30), (32, 36, 44), (48, 56, 68), pads, circles, vias, traces, silk_lines, silk_texts, silk_rects, [])
    save_pbr("pcb_ups_v4", a, m, r)


# =========================================================================
# 3. 3 NEW COMPONENT PBR TEXTURES (ToroidCoil, MosfetTO220, AudioJack35)
# =========================================================================
def build_new_comp_textures():
    # 1) ToroidCoil (1024x1024): Left = Yellow/White iron-powder core, Right = Enameled copper magnet wire
    W, H = 1024, 1024
    al = Image.new("RGB", (W, H), (222, 188, 58))
    me = Image.new("L", (W, H), 0)
    ro = Image.new("L", (W, H), 155)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    da.rectangle([0, 0, 512, 380], fill=(238, 242, 246))  # White bottom lacquer coat of yellow-white toroid
    da.rectangle([512, 0, W, H], fill=(198, 108, 42))    # Shiny copper enamel wire
    dm.rectangle([512, 0, W, H], fill=238)
    dr.rectangle([512, 0, W, H], fill=54)
    # Tinned wire leads bottom right swatch
    da.rectangle([768, 768, W, H], fill=(214, 222, 232))
    dm.rectangle([768, 768, W, H], fill=248)
    dr.rectangle([768, 768, W, H], fill=48)
    save_pbr("comp_coil_v4", al, me, ro)

    # 2) MosfetTO220 (1024x1024): Left = Speckled black TO-220 epoxy + "IRF540N" print; Right = Aluminum tab & leads
    al = Image.new("RGB", (W, H), (26, 29, 34))
    me = Image.new("L", (W, H), 0)
    ro = Image.new("L", (W, H), 165)
    rng = random.Random(540)
    px_a, px_r = al.load(), ro.load()
    for y in range(0, H, 2):
        for x in range(0, 640, 2):
            d = rng.randint(-5, 6)
            col = (max(0, 26 + d), max(0, 29 + d), max(0, 34 + d))
            for dy in range(2):
                for dx in range(2):
                    px_a[x + dx, y + dy] = col
                    px_r[x + dx, y + dy] = 165 + d * 2
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    da.text((70, 140), "TF", font=F_SANS_BD(130), fill=(195, 204, 214))
    da.text((65, 340), "IRF540N", font=F_MONO(96), fill=(182, 190, 200))
    da.text((65, 480), "100V  33A", font=F_MONO(74), fill=(165, 174, 186))
    da.text((65, 610), "G   D   S", font=F_MONO(80), fill=(175, 184, 194))
    da.rectangle([640, 0, W, H], fill=(208, 216, 226))
    dm.rectangle([640, 0, W, H], fill=244)
    dr.rectangle([640, 0, W, H], fill=60)
    save_pbr("comp_mosfet_v4", al, me, ro)

    # 3) AudioJack35 (1024x1024): Left = Matte black ABS cube, Right = Gold-plated threaded 3.5mm sleeve & pins
    al = Image.new("RGB", (W, H), (26, 30, 36))
    me = Image.new("L", (W, H), 0)
    ro = Image.new("L", (W, H), 145)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    da.text((65, 420), "PJ-320A", font=F_MONO(76), fill=(156, 166, 178))
    da.rectangle([512, 0, W, H], fill=(224, 182, 66))
    dm.rectangle([512, 0, W, H], fill=248)
    dr.rectangle([512, 0, W, H], fill=52)
    # Fine knurled/threaded grooves on brass sleeve
    for y in range(20, H, 28):
        da.line([(512, y), (W, y)], fill=(182, 142, 42), width=6)
    save_pbr("comp_jack_v4", al, me, ro)


def main():
    build_keyboard_v4()
    build_pcb_powerbank_v4()
    build_pcb_amp_v4()
    build_pcb_ups_v4()
    build_new_comp_textures()
    print("=== V4 TEXTURES GENERATED ===")
    print(sorted(os.listdir(OUT_TEX)))


if __name__ == "__main__":
    main()
