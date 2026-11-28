import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT_TEX = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\textures_v5"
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


def add_speckle(albedo, rough, box, base_rgb, base_r, amp_c, amp_r, seed):
    x0, y0, x1, y1 = box
    rng = random.Random(seed)
    pa = albedo.load()
    pr = rough.load()
    for y in range(y0, y1, 2):
        for x in range(x0, x1, 2):
            dc = rng.randint(-amp_c, amp_c)
            dr = rng.randint(-amp_r, amp_r)
            col = (
                max(0, min(255, base_rgb[0] + dc)),
                max(0, min(255, base_rgb[1] + dc)),
                max(0, min(255, base_rgb[2] + dc)),
            )
            rv = max(10, min(250, base_r + dr))
            for dy in range(2):
                for dx in range(2):
                    if x + dx < x1 and y + dy < y1:
                        pa[x + dx, y + dy] = col
                        pr[x + dx, y + dy] = rv


def add_brushed_metal(albedo, rough, metal, box, base_rgb, base_m, base_r, horiz=True, seed=101):
    x0, y0, x1, y1 = box
    rng = random.Random(seed)
    da = ImageDraw.Draw(albedo)
    dr = ImageDraw.Draw(rough)
    dm = ImageDraw.Draw(metal)
    da.rectangle([x0, y0, x1, y1], fill=base_rgb)
    dm.rectangle([x0, y0, x1, y1], fill=base_m)
    dr.rectangle([x0, y0, x1, y1], fill=base_r)
    if horiz:
        for _ in range((y1 - y0) * 2):
            yy = rng.randint(y0, y1 - 1)
            d = rng.randint(-10, 10)
            col = (max(0, min(255, base_rgb[0] + d)), max(0, min(255, base_rgb[1] + d)), max(0, min(255, base_rgb[2] + d)))
            da.line([(x0, yy), (x1, yy)], fill=col, width=1)
            dr.line([(x0, yy), (x1, yy)], fill=max(20, min(240, base_r - d)), width=1)
    else:
        for _ in range((x1 - x0) * 2):
            xx = rng.randint(x0, x1 - 1)
            d = rng.randint(-10, 10)
            col = (max(0, min(255, base_rgb[0] + d)), max(0, min(255, base_rgb[1] + d)), max(0, min(255, base_rgb[2] + d)))
            da.line([(xx, y0), (xx, y1)], fill=col, width=1)
            dr.line([(xx, y0), (xx, y1)], fill=max(20, min(240, base_r - d)), width=1)


# =========================================================================
# 1. 4 NEW COMPONENT PBR TEXTURES (1024x1024 each)
# =========================================================================
def build_component_textures_v5():
    W, H = 1024, 1024

    # 1) SMDFuse (Littelfuse Nano2 2410 SMD Ceramic Fuse)
    #    u in [0.00..0.60]: Ceramic ivory body w/ emerald band & laser print
    #    u in [0.64..1.00]: Satin matte-Sn tinned end-caps
    al = Image.new("RGB", (W, H), (240, 236, 224))
    me = Image.new("L", (W, H), 0)
    ro = Image.new("L", (W, H), 160)
    add_speckle(al, ro, (0, 0, 640, H), (238, 234, 222), 160, 5, 10, 2410)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    # Emerald identification band across top center
    da.rectangle([255, 0, 365, H], fill=(16, 132, 82))
    dr.rectangle([255, 0, 365, H], fill=135)
    # Sharp laser etching in top zone (y = 220..800, x = 30..590)
    da.rectangle([38, 220, 225, 360], outline=(38, 42, 46), width=5)
    draw_centered_text(da, (38, 220, 225, 360), "LF", F_SANS_BD(96), (34, 38, 44))
    draw_centered_text(da, (30, 410, 600, 590), "5A", F_SANS_BD(168), (24, 28, 32))
    draw_centered_text(da, (30, 610, 600, 740), "125V NANO2", F_MONO(66), (48, 54, 60))
    # Brushed tin end caps (right 640..1024)
    add_brushed_metal(al, ro, me, (640, 0, W, H), (212, 218, 228), 240, 68, horiz=False, seed=2411)
    save_pbr("comp_smbfuse_v5", al, me, ro)

    # 2) GaNFet (GS66508T GaNPX Power Switch)
    #    u in [0.00..0.60], v in [0..1]: Speckled black epoxy w/ laser mark + Pin-1 dot at (-X, +Y Blender => small X, small Y in PIL!)
    #    u in [0.64..1.00], top (y=0..512): Brushed nickel top thermal pad
    #    u in [0.64..1.00], bot (y=512..1024): Tin-copper bottom/edge terminals
    al = Image.new("RGB", (W, H), (24, 27, 32))
    me = Image.new("L", (W, H), 0)
    ro = Image.new("L", (W, H), 165)
    add_speckle(al, ro, (0, 0, 620, H), (25, 28, 34), 165, 6, 12, 66508)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    # Chamfered Pin-1 amber/white dot near (-X, +Y Blender) => u ~ 0.11, v ~ 0.87 => px (112, 130)
    da.ellipse([86, 102, 146, 162], fill=(246, 198, 72), outline=(255, 240, 180), width=3)
    dr.ellipse([86, 102, 146, 162], fill=80)
    da.text((54, 240), "GaNPX", font=F_SANS_BD(68), fill=(195, 204, 214))
    da.text((52, 360), "GS66508T", font=F_MONO(64), fill=(224, 230, 238))
    da.text((52, 480), "650V 30A", font=F_MONO(56), fill=(176, 186, 198))
    da.text((52, 595), "TF 2648K", font=F_MONO(50), fill=(148, 158, 170))
    add_brushed_metal(al, ro, me, (640, 0, W, 512), (196, 205, 218), 235, 58, horiz=True, seed=66509)
    da.rectangle([668, 28, W - 28, 484], outline=(156, 166, 178), width=4)
    add_brushed_metal(al, ro, me, (640, 512, W, H), (218, 224, 234), 245, 48, horiz=False, seed=66510)
    save_pbr("comp_ganfet_v5", al, me, ro)

    # 3) TransformerHF (ETD24 Switch-Mode Flyback Transformer)
    #    TL (0..512, 0..512): Dull charcoal MnZn ferrite ceramic
    #    BL (0..512, 512..1024): Dark phenolic bakelite bobbin
    #    TR (512..1024, 0..768): Glossy amber-yellow Kapton tape w/ 4 compact repeated badges (zero stretch!)
    #    BR (512..1024, 768..1024): Shiny tinned through-hole pins
    al = Image.new("RGB", (W, H), (38, 40, 44))
    me = Image.new("L", (W, H), 10)
    ro = Image.new("L", (W, H), 185)
    add_speckle(al, ro, (0, 0, 512, 512), (40, 42, 47), 188, 6, 12, 2401)
    add_speckle(al, ro, (0, 512, 512, H), (28, 22, 18), 145, 4, 8, 2402)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    dm.rectangle([0, 0, 512, H], fill=8)
    da.rectangle([512, 0, W, 768], fill=(232, 172, 22))
    dm.rectangle([512, 0, W, 768], fill=8)
    dr.rectangle([512, 0, W, 768], fill=58)
    for ty in range(36, 750, 96):
        da.rectangle([512, ty, W, ty + 14], fill=(208, 138, 14))
        dr.rectangle([512, ty, W, ty + 14], fill=46)
        da.line([(512, ty + 15), (W, ty + 15)], fill=(248, 198, 54), width=3)
    f_tr_sm = F_MONO(18)
    for bx0 in (512, 640, 768, 896):
        draw_centered_text(da, (bx0 + 4, 210, bx0 + 124, 290), "ETD24-100W", f_tr_sm, (48, 30, 8))
        draw_centered_text(da, (bx0 + 4, 330, bx0 + 124, 410), "240uH PRI", f_tr_sm, (62, 38, 10))
        draw_centered_text(da, (bx0 + 4, 450, bx0 + 124, 530), "HI-POT 4KV", f_tr_sm, (62, 38, 10))
    add_brushed_metal(al, ro, me, (512, 768, W, H), (216, 224, 234), 248, 46, horiz=False, seed=2403)
    save_pbr("comp_transhf_v5", al, me, ro)

    # 4) GyroIMU (TDK ICM-42688-P LGA-14 6-Axis IMU)
    #    Left (0..620, 0..1024): Dark graphite mold w/ crisp white -X nose stripe, Pin-1 dot, TDK ICM-42688-P
    #    TR (640..1024, 0..512): Brushed stainless MEMS shield cap inset
    #    BR (640..1024, 512..1024): ENIG gold LGA pads
    al = Image.new("RGB", (W, H), (28, 32, 38))
    me = Image.new("L", (W, H), 8)
    ro = Image.new("L", (W, H), 158)
    add_speckle(al, ro, (0, 0, 620, H), (29, 33, 40), 158, 5, 10, 42688)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    # Crisp white forward orientation bar on -X side (left UV edge)
    da.rectangle([20, 120, 74, 904], fill=(242, 246, 252))
    dr.rectangle([20, 120, 74, 904], fill=110)
    # Pin 1 white circular marker + small directional arrow
    da.ellipse([105, 130, 165, 190], fill=(242, 246, 252))
    da.polygon([(115, 512), (160, 472), (160, 552)], fill=(56, 189, 248))
    da.text((195, 220), "TDK", font=F_SANS_BD(94), fill=(214, 224, 236))
    da.text((175, 390), "ICM-42688", font=F_MONO(76), fill=(235, 240, 246))
    da.text((185, 520), "6-AXIS IMU", font=F_MONO(64), fill=(168, 180, 194))
    da.text((185, 645), "REV-P SPI", font=F_MONO(56), fill=(138, 150, 166))
    add_brushed_metal(al, ro, me, (640, 0, W, 512), (118, 126, 138), 185, 76, horiz=True, seed=42689)
    add_brushed_metal(al, ro, me, (640, 512, W, H), (228, 186, 74), 248, 50, horiz=False, seed=42690)
    save_pbr("comp_gyro_v5", al, me, ro)


# =========================================================================
# 2. 2 NEW PCB TEXTURES (2048x1280) EXACT / 3.75 ALIGNMENT
# =========================================================================
def build_pcb_canvas(mask_rgb, pour_rgb, trace_rgb, pads, circles, vias, traces, silk_lines, silk_texts, silk_rects, courtyards, extra_fn=None):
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

    da.rectangle([0, 0, 18, 18], fill=(138, 128, 86))
    dr.rectangle([0, 0, 18, 18], fill=185)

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

    if extra_fn:
        extra_fn(da, dm, dr, xy2px, r2px)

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


def build_pcb_gan_v5():
    # Sockets: Fuse1(-0.2533,+0.1013), Cap1(-0.1120,+0.1067), Cap2(-0.1973,-0.0960), GaN1(-0.0480,-0.0267), Tr1(+0.1013,+0.0693), IC1(+0.1120,-0.0800), USBC1(+0.2720,-0.0053)
    # Pads: F1(-0.1867,+0.1013), HV+(-0.0480,+0.1120), C2(-0.1227,-0.0960), GATE(-0.0480,-0.1280), SW(+0.0213,-0.0960), PRI(+0.0320,+0.0267), SEC(+0.1813,+0.1173), PD_CC(+0.1813,-0.1280), VBUS(+0.2187,+0.0160)
    traces = [
        ([(-0.2533, 0.1013), (-0.1867, 0.1013), (-0.1120, 0.1067)], 0.015),
        ([(-0.1120, 0.1067), (-0.0480, 0.1120), (0.0320, 0.0267)], 0.015),
        ([(-0.1973, -0.0960), (-0.1227, -0.0960), (-0.0480, -0.1280)], 0.015),
        ([(-0.0480, -0.1280), (-0.0480, -0.060)], 0.011),
        ([(-0.012, -0.040), (0.0213, -0.0960), (0.0320, 0.0267)], 0.014),
        ([(0.135, 0.105), (0.1813, 0.1173), (0.2187, 0.0160), (0.242, -0.0053)], 0.015),
        ([(0.160, -0.0800), (0.1813, -0.1280), (0.2187, 0.0160)], 0.011),
    ]
    for dy in (-0.012, -0.004, 0.004, 0.012):
        traces.append(([(0.160, -0.080 + dy), (0.242, -0.0053 + dy * 0.7)], 0.0038))

    circles = []
    for hx in (-0.292, 0.292):
        for hy in (-0.172, 0.172):
            circles.append((hx, hy, 0.0185, 0.0095))
    for sx, sy in ((-0.1867, 0.1013), (-0.0480, 0.1120), (-0.1227, -0.0960), (-0.0480, -0.1280), (0.0213, -0.0960), (0.0320, 0.0267), (0.1813, 0.1173), (0.1813, -0.1280), (0.2187, 0.0160)):
        circles.append((sx, sy, 0.0145, 0.0028))

    icx, icy = 0.1120, -0.0800
    for vx in (-0.016, 0.0, 0.016):
        for vy in (-0.016, 0.0, 0.016):
            circles.append((icx + vx, icy + vy, 0.004, 0.0022))

    pads = [
        (-0.278, 0.1013, 0.018, 0.024, 3), (-0.228, 0.1013, 0.018, 0.024, 3),
        (-0.0480, -0.0267, 0.068, 0.068, 5),  # GaNFet center thermal land
        (icx, icy, 0.052, 0.052, 4),
    ]
    # Tr1 4+4 bobbin pads
    for tx in (0.060, 0.142):
        for ty in (-0.024, -0.008, 0.008, 0.024):
            pads.append((tx, 0.0693 + ty * 1.4, 0.014, 0.010, 2))
    # IC1 QFP pads
    for p in (-0.030, -0.020, -0.010, 0.0, 0.010, 0.020, 0.030):
        pads.extend([(icx - 0.052, icy + p, 0.015, 0.006, 2), (icx + 0.052, icy + p, 0.015, 0.006, 2),
                     (icx + p, icy - 0.052, 0.006, 0.015, 2), (icx + p, icy + 0.052, 0.006, 0.015, 2)])
    # USB-C 6 pads
    for py in (-0.015, -0.009, -0.003, 0.003, 0.009, 0.015):
        pads.append((0.242, -0.0053 + py, 0.015, 0.0040, 1))

    vias = [(-0.24, 0.18), (-0.15, 0.18), (0.00, 0.18), (0.14, 0.18), (-0.24, -0.18), (-0.12, -0.18), (0.04, -0.18)]

    def draw_hv_isolation(da, dm, dr, xy2px, r2px):
        # Clear FR-4 HV creepage slot & milled white warning dashed bar at x = +0.048
        p_top = xy2px(0.045, 0.165)
        p_bot = xy2px(0.045, -0.165)
        da.rectangle([p_top[0] - 8, p_top[1], p_top[0] + 8, p_bot[1]], fill=(14, 16, 20))
        for yk in range(int(p_top[1]) + 10, int(p_bot[1]) - 10, 28):
            da.line([(p_top[0], yk), (p_top[0], yk + 14)], fill=(246, 196, 62), width=4)

    silk_rects = [(-0.095, 0.020, -0.001, -0.074, 3), (0.052, 0.120, 0.152, 0.018, 3), (icx - 0.044, icy + 0.044, icx + 0.044, icy - 0.044, 3)]
    courtyards = [(-0.1120, 0.1067, 0.038, "left"), (-0.1973, -0.0960, 0.038, "right")]
    silk_texts = [
        (-0.235, 0.162, "TECH FOUNDRY // GaN 100W PD 3.1 PSU", True),
        (-0.275, 0.132, "F1 5A", False),
        (-0.145, 0.145, "C1 HV", False),
        (-0.232, -0.142, "C2 FLT", False),
        (-0.095, -0.090, "Q1 GaN650V", False),
        (0.064, 0.135, "T1 ETD24", False),
        (0.072, -0.028, "U1 PD3.1", False),
        (0.205, 0.068, "J1 USB-C", False),
        (-0.030, 0.125, "HV+", False),
        (0.148, 0.130, "SEC", False),
        (0.145, -0.145, "PD_CC", False),
    ]
    a, m, r = build_pcb_canvas((20, 22, 28), (30, 34, 42), (46, 54, 68), pads, circles, vias, traces, [], silk_texts, silk_rects, courtyards, extra_fn=draw_hv_isolation)
    save_pbr("pcb_gan_v5", a, m, r)


def build_pcb_drone_v5():
    # Sockets: Fuse1(-0.2560,+0.1013), Cap1(-0.2453,-0.1013), IMU1(-0.1280,+0.0053), IC1(-0.0053,+0.0373), Coil1(-0.0053,-0.1173), Mos1(+0.1440,+0.1173), Mos2(+0.1440,-0.1173), USBC1(+0.2720,0.0)
    # Pads: VBAT(-0.1973,+0.1013), BEC(-0.1813,-0.1013), SDA(-0.1280,+0.1120), SCL(-0.1120,-0.0853), 5V(-0.0053,+0.1333), M1(-0.0053,-0.0533), M4(+0.0747,-0.1173), M2(+0.1280,+0.0480), M3(+0.1440,-0.0480), USB(+0.2133,+0.0213)
    traces = [
        ([(-0.2560, 0.1013), (-0.1973, 0.1013), (-0.1973, 0.040), (-0.055, 0.040)], 0.015),
        ([(-0.2453, -0.1013), (-0.1813, -0.1013), (-0.070, -0.1173), (-0.0053, -0.1173)], 0.015),
        ([(-0.1280, 0.1120), (-0.1280, 0.045), (-0.055, 0.045)], 0.009),
        ([(-0.1120, -0.0853), (-0.1120, -0.025), (-0.045, 0.015)], 0.009),
        ([(-0.0053, 0.1333), (-0.0053, 0.075)], 0.014),
        ([(-0.0053, -0.005), (-0.0053, -0.0533)], 0.011),
        ([(-0.0053, -0.1173), (0.0747, -0.1173), (0.1440, -0.1173)], 0.015),
        ([(0.045, 0.0480), (0.1280, 0.0480), (0.1440, 0.1173)], 0.013),
        ([(0.045, 0.015), (0.1440, -0.0480), (0.1440, -0.1173)], 0.013),
        ([(0.045, 0.032), (0.2133, 0.0213), (0.242, 0.0)], 0.011),
    ]
    for dy in (-0.010, -0.003, 0.004, 0.011):
        traces.append([((-0.095, 0.0053 + dy), (-0.042, 0.0373 + dy)), 0.0036])

    circles = []
    for hx in (-0.292, 0.292):
        for hy in (-0.172, 0.172):
            circles.append((hx, hy, 0.0195, 0.0100))
    for sx, sy in ((-0.1973, 0.1013), (-0.1813, -0.1013), (-0.1280, 0.1120), (-0.1120, -0.0853), (-0.0053, 0.1333), (-0.0053, -0.0533), (0.0747, -0.1173), (0.1280, 0.0480), (0.1440, -0.0480), (0.2133, 0.0213)):
        circles.append((sx, sy, 0.0145, 0.0028))

    icx, icy = -0.0053, 0.0373
    for vx in (-0.016, 0.0, 0.016):
        for vy in (-0.016, 0.0, 0.016):
            circles.append((icx + vx, icy + vy, 0.004, 0.0022))

    pads = [
        (icx, icy, 0.052, 0.052, 4),
        (-0.1280, 0.0053, 0.046, 0.046, 3),  # IMU land
        (-0.030, -0.1173, 0.018, 0.018, 3), (0.020, -0.1173, 0.018, 0.018, 3),
    ]
    for p in (-0.030, -0.020, -0.010, 0.0, 0.010, 0.020, 0.030):
        pads.extend([(icx - 0.052, icy + p, 0.015, 0.006, 2), (icx + 0.052, icy + p, 0.015, 0.006, 2),
                     (icx + p, icy - 0.052, 0.006, 0.015, 2), (icx + p, icy + 0.052, 0.006, 0.015, 2)])
    for mp in (-0.020, 0.0, 0.020):
        pads.append((0.1440 + mp, 0.1173, 0.012, 0.016, 2))
        pads.append((0.1440 + mp, -0.1173, 0.012, 0.016, 2))
    for py in (-0.015, -0.009, -0.003, 0.003, 0.009, 0.015):
        pads.append((0.242, py, 0.015, 0.0040, 1))

    vias = [(-0.24, 0.18), (-0.14, 0.18), (0.04, 0.18), (0.20, 0.18), (-0.24, -0.18), (0.04, -0.18), (0.20, -0.18)]
    silk_rects = [(-0.176, 0.053, -0.080, -0.043, 3), (icx - 0.044, icy + 0.044, icx + 0.044, icy - 0.044, 3)]
    courtyards = [(-0.2453, -0.1013, 0.038, "left")]
    silk_texts = [
        (-0.235, 0.162, "TECH FOUNDRY // F722 PRO FPV FC", True),
        (-0.175, 0.072, ">>> FRONT / ICM42688", False),
        (-0.045, 0.095, "U1 STM32F722", False),
        (-0.238, -0.145, "C1 ESC", False),
        (-0.048, -0.155, "L1 BEC 5V", False),
        (0.095, 0.142, "Q1 M1/M2", False),
        (0.095, -0.148, "Q2 M3/M4", False),
        (0.205, 0.068, "J1 USB-C", False),
    ]
    a, m, r = build_pcb_canvas((14, 24, 62), (20, 34, 86), (34, 58, 128), pads, circles, vias, traces, [], silk_texts, silk_rects, courtyards)
    save_pbr("pcb_drone_v5", a, m, r)


# =========================================================================
# 3. 5 DISTINCT PRODUCT CASE PBR TEXTURES (1024x1024 each)
# =========================================================================
def build_case_textures_v5():
    W, H = 1024, 1024

    # 1) case_pb_v5: Brushed silver-titanium anodized aluminum capsule + dark matte bezel + smoked strip
    al = Image.new("RGB", (W, H), (176, 184, 196))
    me = Image.new("L", (W, H), 232)
    ro = Image.new("L", (W, H), 78)
    add_brushed_metal(al, ro, me, (0, 0, W, 620), (176, 184, 196), 232, 76, horiz=True, seed=5001)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    # Matte charcoal USB-C end bezel & top strip (y = 620..880)
    da.rectangle([0, 620, W, 880], fill=(28, 32, 38))
    dm.rectangle([0, 620, W, 880], fill=12)
    dr.rectangle([0, 620, W, 880], fill=152)
    draw_centered_text(da, (40, 660, W - 40, 840), "TF POWER 20000mAh · PD 20W", F_SANS_BD(48), (195, 206, 222))
    # Brass corner insert swatch (y = 880..1024)
    add_brushed_metal(al, ro, me, (0, 880, W, H), (222, 182, 72), 248, 52, horiz=True, seed=5002)
    save_pbr("case_pb_v5", al, me, ro)

    # 2) case_amp_v5: Pure sandblasted matte-black CNC (y=0..460 -> V=0.55..1.0), dedicated etched fascia plate (y=460..640 -> V=0.38..0.55), champagne gold trim (640..840 -> V=0.18..0.38)
    al = Image.new("RGB", (W, H), (24, 26, 30))
    me = Image.new("L", (W, H), 210)
    ro = Image.new("L", (W, H), 102)
    add_speckle(al, ro, (0, 0, W, 640), (24, 27, 32), 104, 4, 8, 5011)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    dm.rectangle([0, 0, W, 640], fill=210)
    draw_centered_text(da, (40, 480, W - 40, 610), "TECH FOUNDRY AUDIO // CLASS-D 2x50W", F_SANS_BD(40), (212, 182, 114))
    add_brushed_metal(al, ro, me, (0, 640, W, 840), (218, 178, 96), 244, 52, horiz=True, seed=5012)
    add_brushed_metal(al, ro, me, (0, 840, W, H), (206, 212, 222), 242, 48, horiz=True, seed=5013)
    save_pbr("case_amp_v5", al, me, ro)

    # 3) case_ups_v5: Pure light-gray upper (0..400 -> V=0.61..1.0), dedicated nameplate (400..560 -> V=0.45..0.61), dark charcoal skirt (560..860 -> V=0.16..0.45), metal (860..1024 -> V=0..0.16)
    al = Image.new("RGB", (W, H), (192, 198, 206))
    me = Image.new("L", (W, H), 0)
    ro = Image.new("L", (W, H), 132)
    add_speckle(al, ro, (0, 0, W, 560), (190, 196, 205), 132, 3, 6, 5021)
    add_speckle(al, ro, (0, 560, W, 860), (40, 44, 52), 165, 4, 8, 5022)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    dm.rectangle([0, 0, W, 860], fill=4)
    draw_centered_text(da, (40, 420, W - 40, 540), "UPS PRO 12V · AC / BAT / FAULT", F_SANS_BD(42), (36, 44, 56))
    add_brushed_metal(al, ro, me, (0, 860, W, H), (210, 216, 224), 238, 60, horiz=True, seed=5023)
    save_pbr("case_ups_v5", al, me, ro)

    # 4) case_gan_v5: Pure obsidian stipple (0..400 -> V=0.61..1.0), dedicated badge (400..560 -> V=0.45..0.61), brushed silver collar (560..880), brass bosses (880..1024)
    al = Image.new("RGB", (W, H), (30, 34, 42))
    me = Image.new("L", (W, H), 12)
    ro = Image.new("L", (W, H), 148)
    add_speckle(al, ro, (0, 0, W, 560), (30, 34, 42), 148, 5, 10, 5031)
    da, dm, dr = ImageDraw.Draw(al), ImageDraw.Draw(me), ImageDraw.Draw(ro)
    dm.rectangle([0, 0, W, 560], fill=14)
    draw_centered_text(da, (40, 420, W - 40, 540), "GaN PRIME 100W · PD 3.1", F_SANS_BD(52), (186, 198, 216))
    add_brushed_metal(al, ro, me, (0, 560, W, 880), (168, 176, 188), 228, 68, horiz=False, seed=5032)
    add_brushed_metal(al, ro, me, (0, 880, W, H), (222, 182, 74), 245, 50, horiz=True, seed=5033)
    save_pbr("case_gan_v5", al, me, ro)

    # 5) case_drone_v5: Clean seamless 3K diagonal twill carbon fiber (0..680 -> V=0.34..1.0), crimson CNC standoffs (680..880 -> V=0.14..0.34), silicone grommets (880..1024 -> V=0.0..0.14)
    al = Image.new("RGB", (W, H), (20, 22, 26))
    me = Image.new("L", (W, H), 18)
    ro = Image.new("L", (W, H), 88)
    pa, pr, pm = al.load(), ro.load(), me.load()
    cell = 16
    for y in range(0, 680, 2):
        for x in range(0, W, 2):
            bx = x // cell
            by = y // cell
            phase = (bx + by) % 4
            is_warp = phase < 2
            sub = (x % cell) / cell if is_warp else (y % cell) / cell
            sheen = math.sin(sub * math.pi)
            base_v = 40 + int(sheen * 26) if is_warp else 18 + int(sheen * 14)
            rv = 54 + int((1.0 - sheen) * 32) if is_warp else 96 + int((1.0 - sheen) * 36)
            col = (base_v, base_v + 2, base_v + 5)
            for dy in range(2):
                for dx in range(2):
                    if y + dy < 680 and x + dx < W:
                        pa[x + dx, y + dy] = col
                        pr[x + dx, y + dy] = rv
                        pm[x + dx, y + dy] = 30 if is_warp else 14
    # Anodized crimson-red CNC aluminum standoffs (y = 680..880)
    add_brushed_metal(al, ro, me, (0, 680, W, 880), (208, 34, 44), 238, 52, horiz=True, seed=5042)
    # Matte black silicone grommet swatch (y = 880..1024)
    add_speckle(al, ro, (0, 880, W, H), (20, 22, 26), 192, 2, 6, 5043)
    save_pbr("case_drone_v5", al, me, ro)


# =========================================================================
# 4. TOOLS PBR TEXTURE ATLAS (1024x1024)
#    Clean UV stripes along V so each submesh reads its dedicated finish!
# =========================================================================
def build_tools_texture_v5():
    W, H = 1024, 1024
    al = Image.new("RGB", (W, H), (36, 40, 48))
    me = Image.new("L", (W, H), 12)
    ro = Image.new("L", (W, H), 150)

    # Row bands (y=0 top -> V=1.0, y=1024 bottom -> V=0.0):
    # [0..170]   Matte charcoal rubberized JBC / Quick grip
    add_speckle(al, ro, (0, 0, W, 170), (34, 38, 44), 172, 5, 10, 7001)
    # [170..340] Brushed stainless steel barrel / shaft
    add_brushed_metal(al, ro, me, (0, 170, W, 340), (206, 214, 224), 242, 52, horiz=True, seed=7002)
    # [340..512] Copper/tinned iron heater tip
    add_brushed_metal(al, ro, me, (0, 340, W, 512), (218, 186, 138), 246, 44, horiz=True, seed=7003)
    # [512..680] Cyan PID metallic trim ring
    add_brushed_metal(al, ro, me, (0, 512, W, 680), (34, 211, 238), 160, 55, horiz=True, seed=7004)
    # [680..850] Cobalt-blue Wiha screwdriver grip
    add_speckle(al, ro, (0, 680, W, 850), (36, 98, 226), 132, 4, 8, 7005)
    # [850..1024] Cast slate stand metal & amber collar
    add_brushed_metal(al, ro, me, (0, 850, 512, H), (54, 60, 70), 190, 96, horiz=True, seed=7006)
    add_brushed_metal(al, ro, me, (512, 850, W, H), (242, 162, 24), 195, 58, horiz=True, seed=7007)

    save_pbr("tools_v5", al, me, ro)


def main():
    build_component_textures_v5()
    build_pcb_gan_v5()
    build_pcb_drone_v5()
    build_case_textures_v5()
    build_tools_texture_v5()
    files = sorted(os.listdir(OUT_TEX))
    print(f"=== V5 TEXTURES GENERATED ({len(files)} files) ===")
    print(files)


if __name__ == "__main__":
    main()
