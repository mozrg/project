import math
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_TEX = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\textures_v3"
OUT_UI = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\ui_assets"
os.makedirs(OUT_TEX, exist_ok=True)
os.makedirs(OUT_UI, exist_ok=True)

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


F_MONO_SM = lambda sz: load_font(["consolab.ttf", "consola.ttf", "arialbd.ttf"], sz)
F_SANS_BD = lambda sz: load_font(["segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"], sz)
F_SANS = lambda sz: load_font(["segoeui.ttf", "arial.ttf"], sz)


def save_pbr(prefix, albedo_img, metal_img, rough_img):
    a_rgb = albedo_img.convert("RGB")
    m_l = metal_img.convert("L")
    r_l = rough_img.convert("L")
    a_rgb.save(os.path.join(OUT_TEX, f"{prefix}_albedo.png"))
    m_l.save(os.path.join(OUT_TEX, f"{prefix}_metal.png"))
    r_l.save(os.path.join(OUT_TEX, f"{prefix}_rough.png"))
    # Combined glTF 2.0 ORM (R=AO 255, G=Roughness, B=Metallic) eliminates multi-sampler warning!
    ao = Image.new("L", a_rgb.size, 255)
    orm = Image.merge("RGB", (ao, r_l, m_l))
    orm.save(os.path.join(OUT_TEX, f"{prefix}_orm.png"))


# =========================================================================
# 1. PCB v3 PBR MAPS (2048 x 1280) -> Zero Z-fighting, Sub-mask Copper Traces
# =========================================================================
def build_pcb_textures():
    W, H = 2048, 1280
    # Blender board coordinates: x in [-0.320, +0.320], y in [-0.200, +0.200]
    # Top face UV: u = (x + 0.320) / 0.640, v = (y + 0.200) / 0.400 -> PIL (px = u*W, py = (1-v)*H)
    def xy2px(x, y):
        px = ((x + 0.320) / 0.640) * W
        py = (1.0 - (y + 0.200) / 0.400) * H
        return (px, py)

    def r2px(r_m):
        return (r_m / 0.640) * W

    # Reserve bottom-left UV strip (px < 120, py > 1190? Wait: corner (-0.292,-0.172) is px=90, py=1190!)
    # Instead, UV-map FR4 edge sides cleanly to margin band inside corners (e.g. px in [6, 30], py in [6, 30])
    # Wait: leave actual board corners emerald with mounting holes at 90,90; place tiny edge core swatch at (0..18, 0..18)
    albedo = Image.new("RGB", (W, H), (14, 86, 44))
    metal = Image.new("L", (W, H), 0)
    rough = Image.new("L", (W, H), 125)

    # Subtle woven FR4 diagonal fiberglass microstructure inside solder mask
    rng = random.Random(42)
    px_a = albedo.load()
    px_r = rough.load()
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            v = ((x // 4 + y // 4) % 2) * 3 + rng.randint(-2, 2)
            col = (max(0, 14 + v), max(0, 86 + v * 2), max(0, 44 + v))
            rval = 124 + (v * 2)
            for dy in range(2):
                for dx in range(2):
                    if x + dx < W and y + dy < H:
                        px_a[x + dx, y + dy] = col
                        px_r[x + dx, y + dy] = rval

    da = ImageDraw.Draw(albedo)
    dm = ImageDraw.Draw(metal)
    dr = ImageDraw.Draw(rough)

    # Corner FR4 core swatch for board outer thickness rim UV (kept safely inside 16x16 margin away from board pad)
    da.rectangle([0, 0, 18, 18], fill=(138, 128, 86))
    dr.rectangle([0, 0, 18, 18], fill=185)

    # Ground plane copper pour outline & darkened ground islands under mask (matching step_8_shot_1)
    # Dark copper-free channels vs slightly brighter copper pours under solder mask
    c_trace_mask = (28, 134, 66)
    c_pour_mask = (20, 108, 54)
    c_gold = (228, 186, 74)
    c_gold_inner = (204, 160, 56)
    c_via_ring = (176, 152, 92)
    c_hole = (18, 22, 26)
    c_silk = (240, 245, 242)

    # Large under-mask power copper pours
    p0 = xy2px(-0.29, 0.16)
    p1 = xy2px(0.28, -0.16)
    da.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=26, fill=c_pour_mask)
    dr.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=26, fill=104)

    def draw_submask_trace(pts_m, width_m):
        pts_px = [xy2px(x, y) for x, y in pts_m]
        w_px = max(4, int(round(r2px(width_m))))
        da.line(pts_px, fill=c_trace_mask, width=w_px, joint="curve")
        dr.line(pts_px, fill=86, width=w_px, joint="curve")
        for x, y in pts_px:
            r = w_px * 0.5
            da.ellipse([x - r, y - r, x + r, y + r], fill=c_trace_mask)

    # Realistic 45-degree routed PCB tracks connecting every socket and test pad cleanly
    # 1. Bat1 (-0.1493, +0.0907): B1+ right (-0.030, +0.0907) -> VIN & IC1; B1- left (-0.268, +0.0907) -> Ground bus
    draw_submask_trace([(-0.030, 0.0907), (0.022, 0.0907), (0.036, 0.076), (0.036, 0.018)], 0.015)
    # 2. Bat2 (-0.1493, -0.0907): B2+ left (-0.268, -0.0907) -> bottom VIN bus -> VIN pad (+0.064, -0.1173) -> IC1
    draw_submask_trace([(-0.268, -0.0907), (-0.268, -0.135), (0.045, -0.135), (0.064, -0.1173)], 0.015)
    draw_submask_trace([(0.064, -0.1173), (0.064, -0.075)], 0.013)
    # Bat1- / Bat2- return bus
    draw_submask_trace([(-0.268, 0.0907), (-0.268, 0.142), (-0.020, 0.142), (0.005, 0.1173), (0.046, 0.1173)], 0.014)
    draw_submask_trace([(-0.030, -0.0907), (-0.005, -0.0907), (0.012, -0.074), (0.012, -0.0267)], 0.014)
    # 3. IC1 -> SW pad (+0.1547, -0.0693) -> L1 Inductor (+0.160, +0.128) -> VBUS (+0.176, +0.0427) -> USB-C (+0.200, 0)
    draw_submask_trace([(0.120, -0.040), (0.140, -0.0693), (0.1547, -0.0693), (0.195, -0.0693), (0.208, -0.056), (0.208, 0.110), (0.190, 0.128), (0.160, 0.128)], 0.013)
    draw_submask_trace([(0.160, 0.128), (0.160, 0.060), (0.176, 0.0427), (0.202, 0.018)], 0.014)
    # Differential D+/D- & CC lines from IC1 to USB-C
    for dy in (-0.014, -0.004, 0.006, 0.016):
        draw_submask_trace([(0.122, dy - 0.015), (0.155, dy), (0.202, dy)], 0.0038)
    # Cap1 (+0.082, +0.1173) -> L1 & IC1
    draw_submask_trace([(0.082, 0.1173), (0.130, 0.1173)], 0.011)
    # MLCC & SOC LED traces along bottom edge
    for idx, lx in enumerate((0.085, 0.115, 0.145, 0.175)):
        draw_submask_trace([(0.080 + idx * 0.008, -0.080), (lx, -0.145), (lx, -0.168)], 0.0035)
    # Tactile button SW1 (+0.255, -0.145) trace
    draw_submask_trace([(0.124, -0.068), (0.220, -0.145), (0.255, -0.145)], 0.004)

    def gold_circle(x, y, r_outer_m, hole_r_m=0.0):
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

    def gold_rect(x, y, w_m, h_m, rad=4):
        cx, cy = xy2px(x, y)
        hw, hh = r2px(w_m) * 0.5, r2px(h_m) * 0.5
        box = [cx - hw, cy - hh, cx + hw, cy + hh]
        da.rounded_rectangle(box, radius=rad, fill=c_gold, outline=(182, 144, 48), width=1)
        dm.rounded_rectangle(box, radius=rad, fill=248)
        dr.rounded_rectangle(box, radius=rad, fill=54)

    # 4 corner mounting rings
    for hx in (-0.292, 0.292):
        for hy in (-0.172, 0.172):
            gold_circle(hx, hy, 0.0185, 0.0095)

    # Exposed ENIG gold pads for sockets & SolderPads (Boards.lua coords!)
    # Battery end pads
    for by in (0.0907, -0.0907):
        gold_rect(-0.268, by, 0.022, 0.040, 5)
        gold_rect(-0.030, by, 0.022, 0.040, 5)
    # Capacitor pads
    gold_rect(0.044, 0.1173, 0.016, 0.026, 4)
    gold_rect(0.084, 0.1173, 0.016, 0.026, 4)
    # QFP-28 IC1 footprint + center thermal pad + thermal vias
    icx, icy = 0.0693, -0.0267
    gold_rect(icx, icy, 0.056, 0.056, 4)
    for vx in (-0.016, 0.0, 0.016):
        for vy in (-0.016, 0.0, 0.016):
            gold_circle(icx + vx, icy + vy, 0.004, 0.0022)
    for p in (-0.033, -0.022, -0.011, 0.0, 0.011, 0.022, 0.033):
        gold_rect(icx - 0.056, icy + p, 0.017, 0.0068, 2)
        gold_rect(icx + 0.056, icy + p, 0.017, 0.0068, 2)
        gold_rect(icx + p, icy - 0.056, 0.0068, 0.017, 2)
        gold_rect(icx + p, icy + 0.056, 0.0068, 0.017, 2)

    # Exact SolderPads: VIN (+0.064, -0.1173), SW (+0.1547, -0.0693), VBUS (+0.176, +0.0427)
    for sx, sy in ((0.0640, -0.1173), (0.1547, -0.0693), (0.1760, 0.0427)):
        gold_circle(sx, sy, 0.0155, 0.003)

    # USB-C 12 fine rear signal fingers + 4 THT shield slot holes
    for py in (-0.022, -0.013, -0.004, 0.004, 0.013, 0.022):
        gold_rect(0.200, py, 0.018, 0.0048, 1)
    for tx in (0.221, 0.263):
        for ty in (-0.052, 0.052):
            gold_rect(tx, ty, 0.016, 0.012, 3)

    # Pre-mounted SMD footprints underneath L1, SW1, LEDs, MLCCs
    gold_rect(0.134, 0.128, 0.014, 0.044, 3)
    gold_rect(0.186, 0.128, 0.014, 0.044, 3)
    for rx, ry in ((0.180, -0.022), (0.180, -0.038), (-0.015, -0.155), (0.040, -0.155), (0.068, -0.155)):
        gold_rect(rx - 0.009, ry, 0.007, 0.012, 2)
        gold_rect(rx + 0.009, ry, 0.007, 0.012, 2)
    for lx in (0.085, 0.115, 0.145, 0.175):
        gold_rect(lx - 0.007, -0.168, 0.005, 0.009, 1)
        gold_rect(lx + 0.007, -0.168, 0.005, 0.009, 1)

    # Micro-vias scattered realistically along copper pours (keep clear of silkscreen text!)
    vias = [
        (-0.24, 0.184), (-0.17, 0.184), (-0.10, 0.184), (-0.03, 0.184),
        (-0.24, -0.184), (-0.17, -0.184), (-0.10, -0.184), (-0.03, -0.184),
        (0.01, 0.06), (0.01, -0.06), (0.135, 0.05), (0.135, -0.005),
        (0.24, 0.18), (0.28, -0.10),
    ]
    for vx, vy in vias:
        cx, cy = xy2px(vx, vy)
        ro = r2px(0.0052)
        ri = r2px(0.0022)
        da.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=c_via_ring)
        dm.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=215)
        dr.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=68)
        da.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=c_hole)
        dm.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=0)

    # Crisp Silkscreen Outlines & Labels — positioned cleanly WITHOUT crossing pads or vias!
    def silk_rect(x0, y0, x1, y1, w=4):
        a = xy2px(x0, y0)
        b = xy2px(x1, y1)
        da.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], outline=c_silk, width=w)
        dr.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=150)

    # Bat1 & Bat2 outer silkscreen cradles (skip pad X ends so zero pad overlap!)
    for by in (0.0907, -0.0907):
        t = xy2px(-0.246, by + 0.036)
        u = xy2px(-0.052, by + 0.036)
        t2 = xy2px(-0.246, by - 0.036)
        u2 = xy2px(-0.052, by - 0.036)
        da.line([t, u], fill=c_silk, width=5)
        da.line([t2, u2], fill=c_silk, width=5)

    # Cap1 circular silkscreen courtyard + cathode hatched half on -X left!
    cap_c = xy2px(0.0640, 0.1173)
    cap_r = r2px(0.038)
    da.arc([cap_c[0] - cap_r, cap_c[1] - cap_r, cap_c[0] + cap_r, cap_c[1] + cap_r], start=25, end=335, fill=c_silk, width=4)
    # Minus polarity arc hatch inside left side of circle
    da.pieslice([cap_c[0] - cap_r + 4, cap_c[1] - cap_r + 4, cap_c[0] + cap_r - 4, cap_c[1] + cap_r - 4], start=130, end=230, fill=(210, 224, 214))

    # IC1 courtyard corner ticks & Pin-1 dot
    ic_tl = xy2px(icx - 0.048, icy + 0.048)
    ic_br = xy2px(icx + 0.048, icy - 0.048)
    da.rectangle([ic_tl[0], ic_tl[1], ic_br[0], ic_br[1]], outline=c_silk, width=3)
    p1 = xy2px(icx - 0.064, icy + 0.056)
    da.ellipse([p1[0] - 5, p1[1] - 5, p1[0] + 5, p1[1] + 5], fill=c_silk)

    # Silkscreen Typography (verified zero collision with pads/vias!)
    f_md = F_MONO_SM(20)
    f_sm = F_MONO_SM(16)
    da.text(xy2px(-0.235, 0.156), "TECH FOUNDRY // POWERBANK 20K PD REV 3.0", font=f_md, fill=c_silk)
    da.text(xy2px(-0.235, 0.036), "BT1  18650 CELL (+) -->", font=f_sm, fill=c_silk)
    da.text(xy2px(-0.235, -0.025), "BT2  <-- (+) 18650 CELL", font=f_sm, fill=c_silk)
    da.text(xy2px(-0.015, 0.145), "C1 +", font=f_sm, fill=c_silk)
    da.text(xy2px(0.018, 0.056), "U1 IP5356", font=f_sm, fill=c_silk)
    da.text(xy2px(0.142, 0.175), "L1 2R2", font=f_sm, fill=c_silk)
    da.text(xy2px(0.220, 0.088), "J1 USB-C", font=f_sm, fill=c_silk)
    da.text(xy2px(0.082, -0.142), "25  50  75  100%", font=f_sm, fill=c_silk)
    da.text(xy2px(0.240, -0.114), "SW1", font=f_sm, fill=c_silk)
    da.text(xy2px(0.022, -0.142), "VIN", font=f_sm, fill=c_silk)
    da.text(xy2px(0.142, -0.100), "SW", font=f_sm, fill=c_silk)
    da.text(xy2px(0.142, 0.024), "VBUS", font=f_sm, fill=c_silk)

    save_pbr("pcb_v3", albedo, metal, rough)


# =========================================================================
# 2. 18650 LITHIUM CELL WRAP TEXTURES (1024 x 1024) matching step_8_shot_2
# =========================================================================
def build_18650_textures():
    W, H = 1024, 1024
    # Horizontal U (0..1) runs along barrel length (-X negative base -> +X positive top); V (0..1) wraps circumference!
    albedo = Image.new("RGB", (W, H), (88, 162, 228))
    metal = Image.new("L", (W, H), 8)
    rough = Image.new("L", (W, H), 72)

    da = ImageDraw.Draw(albedo)
    # Subtle cylindrical gradient lighting & dark clean spec text band on top face (V center ~ 0.5)
    f_big = F_MONO_SM(44)
    f_med = F_SANS_BD(28)
    f_sm = F_MONO_SM(22)

    # Inkjet markings centered around V = 0.5 (top face facing camera!)
    cy = H // 2
    da.text((195, cy - 82), "INR18650/35E   3.5Ah", font=f_big, fill=(18, 26, 36))
    da.text((195, cy - 28), "LI-ION 3.7V  12.95Wh  TF-CELL", font=f_med, fill=(22, 32, 46))
    # Printed Barcode lines
    rng = random.Random(18650)
    bx = 200
    while bx < 780:
        bw = rng.choice([3, 5, 8, 11])
        da.rectangle([bx, cy + 16, bx + bw, cy + 68], fill=(18, 24, 34))
        bx += bw + rng.choice([4, 6, 9])
    da.text((200, cy + 74), "FNF 1D3X091095J   DO NOT CRUSH / HEAT >100C", font=f_sm, fill=(24, 34, 48))

    # Crisp + and - polarity stamps near ends
    da.ellipse([830, cy - 30, 895, cy + 35], outline=(18, 24, 34), width=5)
    da.text((846, cy - 22), "CCC", font=F_SANS_BD(22), fill=(18, 24, 34))
    da.text((920, cy - 26), "+", font=F_SANS_BD(52), fill=(18, 24, 34))
    da.text((95, cy - 26), "-", font=F_SANS_BD(56), fill=(18, 24, 34))

    # Also mirror markings on opposite face (V ~ 0.15) just in case rotated
    da.text((220, 120), "INR18650/35E  3.5Ah  3.7V  +", font=F_SANS_BD(30), fill=(18, 26, 36))

    save_pbr("comp_18650_v3", albedo, metal, rough)


# =========================================================================
# 3. QFP-28 IC TOP PACKAGE TEXTURES (1024 x 1024) matching step_8_shot_3
# =========================================================================
def build_ic_textures():
    W, H = 1024, 1024
    albedo = Image.new("RGB", (W, H), (26, 29, 34))
    metal = Image.new("L", (W, H), 0)
    rough = Image.new("L", (W, H), 165)

    # Fine speckled matte epoxy resin grain like step_8_shot_3
    rng = random.Random(8705)
    px_a = albedo.load()
    px_r = rough.load()
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            d = rng.randint(-6, 7)
            c = (max(0, 26 + d), max(0, 29 + d), max(0, 34 + d))
            rv = 165 + rng.randint(-15, 15)
            for dy in range(2):
                for dx in range(2):
                    px_a[x + dx, y + dy] = c
                    px_r[x + dx, y + dy] = rv

    da = ImageDraw.Draw(albedo)
    dr = ImageDraw.Draw(rough)

    # Glossy recessed Pin-1 corner dimple (top-left) & mold ejector circle (bottom-right)
    for cx, cy, rad in ((170, 170, 58), (835, 835, 48)):
        da.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(15, 17, 20), outline=(45, 48, 54), width=4)
        dr.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=82)

    # Crisp laser-etched typography matching ITE IT8705F reference
    laser = (176, 184, 194)
    da.text((285, 195), "TF", font=F_SANS_BD(170), fill=(195, 204, 214))
    da.text((220, 405), "IP5356-BMS", font=F_MONO_SM(86), fill=laser)
    da.text((220, 525), "2648-PDXS", font=F_MONO_SM(82), fill=laser)
    da.text((220, 645), "N153P0", font=F_MONO_SM(82), fill=laser)
    dr.rectangle([200, 185, 860, 760], fill=135)

    save_pbr("comp_ic_v3", albedo, metal, rough)


# =========================================================================
# 4. ELECTROLYTIC CAPACITOR TEXTURES (1024 x 1024) matching step_8_shot_4
#    Left 68% (px 0..696) = PVC wrap; Right 32% (px 696..1024) = K-vent lid!
# =========================================================================
def build_capacitor_textures():
    W, H = 1024, 1024
    SX = 696  # Split between wrap (u = 0..0.68) and aluminum lid (u = 0.68..1.0)
    albedo = Image.new("RGB", (W, H), (22, 42, 98))
    metal = Image.new("L", (W, H), 12)
    rough = Image.new("L", (W, H), 76)

    da = ImageDraw.Draw(albedo)
    dm = ImageDraw.Draw(metal)
    dr = ImageDraw.Draw(rough)

    # Wrap region (x in 0..SX, y = circumference 0..H): silver '-' polarity stripe at y = 432..592 (-X face!)
    da.rectangle([0, 442, SX, 582], fill=(214, 222, 234))
    dm.rectangle([0, 442, SX, 582], fill=195)
    dr.rectangle([0, 442, SX, 582], fill=82)
    # Navy minus ticks printed cleanly inside the silver cathode band
    for tx in range(70, SX - 50, 125):
        da.rectangle([tx, 496, tx + 52, 528], fill=(22, 42, 98))
        dm.rectangle([tx, 496, tx + 52, 528], fill=15)

    # Spec print along wrap
    f_cap = F_SANS_BD(44)
    da.text((75, 195), "470uF 25V", font=f_cap, fill=(218, 226, 238))
    da.text((75, 760), "TF-CAP 105C(M)", font=f_cap, fill=(218, 226, 238))

    # Top lid section (x in SX..W, y in 0..H -> radial brushed aluminum + K/Cross Vent!)
    da.rectangle([SX, 0, W, H], fill=(208, 216, 226))
    dm.rectangle([SX, 0, W, H], fill=242)
    dr.rectangle([SX, 0, W, H], fill=68)

    # Cross score vent etched in center of lid region (cx = (SX+W)//2, cy = H//2)
    lx, ly = (SX + W) // 2, H // 2
    # Cross / K vent grooves with subtle highlight & dark crease
    da.line([(lx - 135, ly), (lx + 135, ly)], fill=(96, 104, 114), width=14)
    da.line([(lx, ly - 135), (lx, ly + 135)], fill=(96, 104, 114), width=14)
    da.line([(lx - 135, ly + 6), (lx + 135, ly + 6)], fill=(235, 240, 248), width=4)
    dr.line([(lx - 135, ly), (lx + 135, ly)], fill=140, width=14)
    dr.line([(lx, ly - 135), (lx, ly + 135)], fill=140, width=14)

    save_pbr("comp_cap_v3", albedo, metal, rough)


# =========================================================================
# 5. USB-C STAINLESS + GOLD TONGUE TEXTURE (1024 x 512) matching step_8_shot_5
# =========================================================================
def build_usbc_textures():
    W, H = 1024, 512
    albedo = Image.new("RGB", (W, H), (198, 206, 214))
    metal = Image.new("L", (W, H), 245)
    rough = Image.new("L", (W, H), 72)

    rng = random.Random(31)
    da = ImageDraw.Draw(albedo)
    dr = ImageDraw.Draw(rough)
    # Brushed stainless grain streaks (u = 0..640)
    for _ in range(900):
        y = rng.randint(0, H - 1)
        x0 = rng.randint(0, 560)
        x1 = min(640, x0 + rng.randint(30, 140))
        d = rng.randint(-12, 12)
        da.line([(x0, y), (x1, y)], fill=(198 + d, 206 + d, 214 + d), width=1)
        dr.line([(x0, y), (x1, y)], fill=72 + d * 2, width=1)

    # Dark charcoal PBT tongue core swatch (x = 640..840)
    da.rectangle([640, 0, 840, H], fill=(28, 32, 38))
    dm = ImageDraw.Draw(metal)
    dm.rectangle([640, 0, 840, H], fill=0)
    dr.rectangle([640, 0, 840, H], fill=150)

    # ENIG Gold pin fingers swatch (x = 840..1024)
    da.rectangle([840, 0, W, H], fill=(226, 184, 68))
    dm.rectangle([840, 0, W, H], fill=250)
    dr.rectangle([840, 0, W, H], fill=48)

    save_pbr("comp_usbc_v3", albedo, metal, rough)


# =========================================================================
# 6. 75% KEYBOARD & MOUSE ATLAS (2048 x 1024) matching step_10_shot_2..4
#    Left (1536 x 1024) = Keycap UV grid; Right (512 x 1024) = Chassis + Mouse
# =========================================================================
def build_keyboard_textures():
    W, H = 2048, 1024
    albedo = Image.new("RGB", (W, H), (44, 49, 58))
    metal = Image.new("L", (W, H), 8)
    rough = Image.new("L", (W, H), 130)

    da = ImageDraw.Draw(albedo)
    dm = ImageDraw.Draw(metal)
    dr = ImageDraw.Draw(rough)

    # Keycap Legend Grid (x in 0..1536 -> 16 units across * 96px/u; 6 rows top-down * 170px/row)
    ROWS = [
        [("ESC", 1.0, "acc"), ("", 0.5, "gap"), ("F1", 1.0, "lt"), ("F2", 1.0, "lt"), ("F3", 1.0, "lt"), ("F4", 1.0, "lt"), ("", 0.25, "gap"),
         ("F5", 1.0, "dk"), ("F6", 1.0, "dk"), ("F7", 1.0, "dk"), ("F8", 1.0, "dk"), ("", 0.25, "gap"),
         ("F9", 1.0, "lt"), ("F10", 1.0, "lt"), ("F11", 1.0, "lt"), ("F12", 1.0, "lt"), ("DEL", 1.0, "dk")],
        [("~", 1.0, "dk"), ("1", 1.0, "lt"), ("2", 1.0, "lt"), ("3", 1.0, "lt"), ("4", 1.0, "lt"), ("5", 1.0, "lt"),
         ("6", 1.0, "lt"), ("7", 1.0, "lt"), ("8", 1.0, "lt"), ("9", 1.0, "lt"), ("0", 1.0, "lt"), ("-", 1.0, "lt"),
         ("=", 1.0, "lt"), ("BACK", 2.0, "dk"), ("HOME", 1.0, "dk")],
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
         ("ALT", 1.0, "dk"), ("FN", 1.0, "dk"), ("<", 1.0, "acc2"), ("v", 1.0, "acc2"), (">", 1.0, "acc2")],
    ]

    PAL = {
        "lt": ((142, 148, 158), (22, 26, 32)),
        "dk": ((58, 65, 78), (224, 230, 238)),
        "acc": ((224, 82, 52), (248, 250, 252)),      # Keychron Coral-Orange Esc
        "acc2": ((42, 130, 224), (242, 248, 255)),    # Cobalt accent Enter / Arrows
    }

    U_PX = 96.0
    ROW_H = 166.0
    f_key = F_SANS_BD(22)
    f_key_sm = F_SANS_BD(16)

    for r_i, cols in enumerate(ROWS):
        y0 = int(r_i * ROW_H) + 6
        y1 = int((r_i + 1) * ROW_H) - 6
        cur_u = 0.0
        for label, wu, kind in cols:
            x0 = int(cur_u * U_PX) + 4
            cur_u += wu
            x1 = int(cur_u * U_PX) - 4
            if kind == "gap":
                continue
            bg, fg = PAL[kind]
            da.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=bg)
            # Subtle concave dish highlight inside keycap
            da.rounded_rectangle([x0 + 10, y0 + 10, x1 - 10, y1 - 16], radius=6, fill=(min(255, bg[0] + 10), min(255, bg[1] + 10), min(255, bg[2] + 12)))
            dr.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=125)
            if label:
                f = f_key_sm if len(label) >= 3 else f_key
                bb = da.textbbox((0, 0), label, font=f)
                tw, th = bb[2] - bb[0], bb[3] - bb[1]
                da.text(((x0 + x1 - tw) // 2, y0 + 26), label, font=f, fill=fg)

    # Right Zone (x = 1536..2048): Aluminum Chassis (y=0..512) & Ergonomic Mouse (y=512..1024)
    da.rectangle([1536, 0, W, 512], fill=(56, 63, 74))
    dm.rectangle([1536, 0, W, 512], fill=215)
    dr.rectangle([1536, 0, W, 512], fill=88)

    da.rectangle([1536, 512, W, H], fill=(32, 36, 44))
    dm.rectangle([1536, 512, W, H], fill=12)
    dr.rectangle([1536, 512, W, H], fill=132)
    # Subtle TF cyan emblem on palm rest area of mouse texture
    mx, my = 1792, 820
    da.ellipse([mx - 28, my - 28, mx + 28, my + 28], outline=(56, 189, 248), width=5)
    da.text((mx - 17, my - 13), "TF", font=F_SANS_BD(24), fill=(56, 189, 248))

    save_pbr("kb_v3", albedo, metal, rough)


# =========================================================================
# 7. IEK DIN CIRCUIT BREAKER & ENCLOSURE ATLAS (2048 x 2048) matching step_10_shot_7..8
# =========================================================================
def build_breaker_textures():
    W, H = 2048, 2048
    albedo = Image.new("RGB", (W, H), (156, 166, 178))
    metal = Image.new("L", (W, H), 150)
    rough = Image.new("L", (W, H), 108)

    da = ImageDraw.Draw(albedo)
    dm = ImageDraw.Draw(metal)
    dr = ImageDraw.Draw(rough)

    # 1. Left Top Quadrant (0..1024, 0..1024): IEK ВА47-29 MCB Front Faceplate UV
    da.rectangle([0, 0, 1024, 1024], fill=(238, 241, 245))
    dm.rectangle([0, 0, 1024, 1024], fill=0)
    dr.rectangle([0, 0, 1024, 1024], fill=112)
    # Yellow header bar (like step_10_shot_8 IEK BA47-29)
    da.text((85, 80), "IEK", font=F_SANS_BD(84), fill=(36, 42, 52))
    da.rectangle([75, 195, 950, 255], fill=(236, 188, 24))
    da.text((90, 275), "BA47-29", font=F_SANS_BD(48), fill=(58, 66, 78))
    da.text((90, 385), "C25", font=F_SANS_BD(110), fill=(32, 38, 48))
    da.text((90, 515), "400B~", font=F_SANS_BD(56), fill=(48, 56, 68))
    da.rectangle([90, 615, 290, 695], outline=(38, 44, 54), width=5)
    da.text((112, 628), "4500", font=F_MONO_SM(54), fill=(38, 44, 54))
    # Printed schematic symbol on right of MCB face
    da.line([(680, 340), (680, 440), (740, 560), (680, 560), (680, 720)], fill=(42, 48, 58), width=7)
    da.ellipse([660, 420, 700, 460], outline=(42, 48, 58), width=5)
    # Bottom status window ("ВКЛ" / Green-Red)
    da.rectangle([340, 780, 684, 885], fill=(22, 163, 74), outline=(36, 42, 52), width=6)
    da.text((435, 804), "ВКЛ", font=F_SANS_BD(54), fill=(255, 255, 255))

    # 2. Right Top Quadrant (1024..2048, 0..1024): Terminal Screws + DIN Rail + Isolator Plate
    # Screw heads patch (1024..1536, 0..512)
    da.rectangle([1024, 0, 1536, 512], fill=(208, 178, 102))
    dm.rectangle([1024, 0, 1536, 512], fill=245)
    dr.rectangle([1024, 0, 1536, 512], fill=58)
    da.line([(1220, 256), (1340, 256)], fill=(70, 56, 26), width=22)
    da.line([(1280, 196), (1280, 316)], fill=(70, 56, 26), width=22)

    # Yellow Rotary Main Switch Plate (1536..2048, 0..512)
    da.rectangle([1536, 0, 2048, 512], fill=(242, 188, 24))
    dm.rectangle([1536, 0, 2048, 512], fill=0)
    dr.rectangle([1536, 0, 2048, 512], fill=104)
    da.text((1576, 36), "0  OFF", font=F_SANS_BD(48), fill=(24, 24, 28))
    da.text((1810, 425), "I  ON", font=F_SANS_BD(54), fill=(200, 32, 32))

    # Zinc DIN Rail + Copper Busbar swatches (1024..2048, 512..1024)
    da.rectangle([1024, 512, 1536, 1024], fill=(198, 208, 218))
    dm.rectangle([1024, 512, 1536, 1024], fill=235)
    dr.rectangle([1024, 512, 1536, 1024], fill=70)
    da.rectangle([1536, 512, 2048, 1024], fill=(210, 126, 62))
    dm.rectangle([1536, 512, 2048, 1024], fill=245)
    dr.rectangle([1536, 512, 2048, 1024], fill=58)

    # 3. Bottom Half (0..2048, 1024..2048): Powder Coated Steel Cabinet + Wires + Dark Chassis
    rng = random.Random(220)
    px_a = albedo.load()
    px_r = rough.load()
    for y in range(1024, 1536, 2):
        for x in range(0, 1024, 2):
            d = rng.randint(-4, 5)
            col = (158 + d, 168 + d, 180 + d)
            for dy in range(2):
                for dx in range(2):
                    px_a[x + dx, y + dy] = col
                    px_r[x + dx, y + dy] = 108 + d * 2
    # Dark interior chassis & cable trunking (1024..2048, 1024..1536)
    da.rectangle([1024, 1024, 2048, 1536], fill=(32, 38, 48))
    dm.rectangle([1024, 1024, 2048, 1536], fill=40)
    dr.rectangle([1024, 1024, 2048, 1536], fill=135)
    # Hazard badge (0..512, 1536..2048) + Red Switch (512..1024, 1536..2048) + Wires (1024..2048, 1536..2048)
    da.rectangle([0, 1536, 512, 2048], fill=(242, 188, 24))
    da.polygon([(256, 1600), (450, 1960), (62, 1960)], outline=(20, 20, 24), width=16)
    da.text((235, 1740), "!", font=F_SANS_BD(160), fill=(20, 20, 24))
    dm.rectangle([0, 1536, 1024, 2048], fill=0)

    da.rectangle([512, 1536, 1024, 2048], fill=(214, 42, 42))
    da.rectangle([1024, 1536, 1365, 2048], fill=(184, 92, 36))   # Live Brown
    da.rectangle([1365, 1536, 1706, 2048], fill=(36, 112, 212))  # Neutral Blue
    da.rectangle([1706, 1536, 2048, 2048], fill=(96, 184, 54))   # Ground PE Green

    save_pbr("breaker_v3", albedo, metal, rough)


# =========================================================================
# 8. BESPOKE UI ARTWORK PNGs (ui_wallpaper.png + 7 squircle vector icons)
# =========================================================================
def build_ui_artwork():
    # 1. Desktop Wallpaper (1600 x 900) — midnight glass aurora + crisp technical blueprint lines
    W, H = 1600, 900
    wp = Image.new("RGB", (W, H), (10, 15, 24))
    px = wp.load()
    for y in range(H):
        ty = y / H
        for x in range(W):
            tx = x / W
            # Diagonal radial aurora blobs
            d1 = math.hypot((tx - 0.18) * 1.4, ty - 0.25)
            d2 = math.hypot((tx - 0.84) * 1.3, ty - 0.78)
            g1 = max(0.0, 1.0 - d1 * 1.35) ** 2.2
            g2 = max(0.0, 1.0 - d2 * 1.25) ** 2.2
            r = int(10 + 18 * g1 + 8 * g2 + 8 * (1 - ty))
            g = int(16 + 78 * g1 + 42 * g2 + 12 * (1 - ty))
            b = int(28 + 106 * g1 + 98 * g2 + 18 * (1 - ty))
            px[x, y] = (min(255, r), min(255, g), min(255, b))

    dw = ImageDraw.Draw(wp, "RGBA")
    # Architectural micro-grid lines
    for gx in range(0, W, 80):
        dw.line([(gx, 0), (gx, H)], fill=(120, 185, 230, 14), width=1)
    for gy in range(0, H, 80):
        dw.line([(0, gy), (W, gy)], fill=(120, 185, 230, 14), width=1)
    # Subtle stylized circuit trace lines
    traces = [
        [(160, 720), (380, 720), (460, 640), (740, 640)],
        [(1120, 140), (1320, 140), (1410, 230), (1540, 230)],
        [(980, 820), (1180, 820), (1260, 740), (1480, 740)],
    ]
    for pts in traces:
        dw.line(pts, fill=(56, 189, 248, 36), width=3)
        for p in (pts[0], pts[-1]):
            dw.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], outline=(56, 189, 248, 55), width=2)

    wp.save(os.path.join(OUT_UI, "ui_wallpaper.png"))

    # 2. 7 Custom Squircle Vector App Icons (512 -> downsampled 256x256 RGBA)
    def make_icon(filename, c_top, c_bot, draw_glyph):
        S = 512
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Gradient squircle mask
        grad = Image.new("RGBA", (S, S))
        gp = grad.load()
        for y in range(S):
            t = y / (S - 1)
            col = (
                int(c_top[0] * (1 - t) + c_bot[0] * t),
                int(c_top[1] * (1 - t) + c_bot[1] * t),
                int(c_top[2] * (1 - t) + c_bot[2] * t),
                255,
            )
            for x in range(S):
                gp[x, y] = col
        mask = Image.new("L", (S, S), 0)
        dm = ImageDraw.Draw(mask)
        dm.rounded_rectangle([24, 24, S - 24, S - 24], radius=112, fill=255)
        im.paste(grad, (0, 0), mask)
        d = ImageDraw.Draw(im, "RGBA")
        # Inner glass bevel rim
        d.rounded_rectangle([28, 28, S - 28, S - 28], radius=108, outline=(255, 255, 255, 72), width=6)
        draw_glyph(d, S)
        im.resize((256, 256), Image.Resampling.LANCZOS).save(os.path.join(OUT_UI, filename))

    def glyph_orders(d, S):
        # Exchange candlesticks + upward trendline
        bars = [(135, 270, 360), (205, 210, 330), (275, 235, 365), (345, 145, 290)]
        for x, y0, y1 in bars:
            d.line([(x + 18, y0 - 28), (x + 18, y1 + 28)], fill=(255, 255, 255, 220), width=10)
            d.rounded_rectangle([x, y0, x + 36, y1], radius=8, fill=(255, 255, 255, 245))
        d.line([(125, 365), (225, 270), (295, 305), (390, 165)], fill=(125, 249, 255, 240), width=14)

    def glyph_shop(d, S):
        # Clean shopping bag / basket + chip mark
        d.rounded_rectangle([125, 185, 387, 388], radius=26, fill=(255, 255, 255, 242))
        d.arc([186, 108, 326, 238], start=180, end=360, fill=(255, 255, 255, 245), width=22)
        d.rounded_rectangle([206, 246, 306, 346], radius=12, fill=(16, 130, 82, 255))

    def glyph_market(d, S):
        # P2P Classifieds Price Tag + Package cube
        d.polygon([(130, 260), (256, 132), (382, 132), (382, 258), (256, 384)], fill=(255, 255, 255, 244))
        d.ellipse([306, 176, 342, 212], fill=(124, 58, 237, 255))
        d.rectangle([190, 245, 275, 268], fill=(124, 58, 237, 220))

    def glyph_news(d, S):
        # Financial Newspaper layout
        d.rounded_rectangle([118, 128, 394, 384], radius=22, fill=(255, 255, 255, 245))
        d.rectangle([150, 162, 362, 214], fill=(217, 119, 6, 255))
        d.rectangle([150, 238, 250, 342], fill=(245, 158, 11, 180))
        for ry in (240, 276, 312, 348):
            d.rounded_rectangle([272, ry, 362, ry + 16], radius=6, fill=(55, 65, 81, 210))

    def glyph_tools(d, S):
        # Precision Wrench + Power Lightning Circle
        d.ellipse([128, 128, 384, 384], outline=(255, 255, 255, 220), width=18)
        d.polygon([(274, 160), (195, 272), (254, 272), (234, 356), (322, 238), (262, 238)], fill=(255, 255, 255, 250))

    def glyph_mail(d, S):
        # Modern Envelope + Notification badge
        d.rounded_rectangle([110, 162, 402, 356], radius=24, fill=(255, 255, 255, 245))
        d.line([(122, 176), (256, 278), (390, 176)], fill=(185, 28, 28, 240), width=18)
        d.ellipse([338, 124, 412, 198], fill=(254, 226, 226, 255), outline=(185, 28, 28, 255), width=8)

    def glyph_manual(d, S):
        # Engineering Handbook / Open Book + Cog
        d.rounded_rectangle([114, 144, 248, 368], radius=16, fill=(255, 255, 255, 242))
        d.rounded_rectangle([264, 144, 398, 368], radius=16, fill=(226, 236, 248, 245))
        for ry in (190, 234, 278, 322):
            d.rounded_rectangle([136, ry, 226, ry + 14], radius=5, fill=(71, 85, 105, 210))
            d.rounded_rectangle([286, ry, 376, ry + 14], radius=5, fill=(71, 85, 105, 210))

    make_icon("icon_orders.png", (37, 99, 235), (15, 42, 118), glyph_orders)
    make_icon("icon_shop.png", (16, 185, 129), (4, 96, 68), glyph_shop)
    make_icon("icon_market.png", (168, 85, 247), (88, 28, 155), glyph_market)
    make_icon("icon_news.png", (245, 158, 11), (166, 72, 8), glyph_news)
    make_icon("icon_tools.png", (6, 182, 212), (12, 74, 110), glyph_tools)
    make_icon("icon_mail.png", (239, 68, 68), (138, 22, 32), glyph_mail)
    make_icon("icon_manual.png", (100, 116, 139), (38, 48, 66), glyph_manual)


def main():
    build_pcb_textures()
    build_18650_textures()
    build_ic_textures()
    build_capacitor_textures()
    build_usbc_textures()
    build_keyboard_textures()
    build_breaker_textures()
    build_ui_artwork()
    print("=== V3 PBR TEXTURES & UI ARTWORK GENERATED ===")
    print("Textures:", sorted(os.listdir(OUT_TEX)))
    print("UI Assets:", sorted(os.listdir(OUT_UI)))


if __name__ == "__main__":
    main()
