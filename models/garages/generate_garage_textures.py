"""Generate 1024x1024 PBR texture triplets (*_albedo.png, *_orm.png, *_normal.png) for Tier1_ConcreteGSK."""

import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SIZE = 1024
FONT_DIR = Path(r"C:\Windows\Fonts")


def load_font(names, size):
    for n in names:
        p = FONT_DIR / n
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
    return ImageFont.load_default()


F_MONO = lambda sz: load_font(["consolab.ttf", "consola.ttf", "arialbd.ttf"], sz)
F_SANS = lambda sz: load_font(["segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"], sz)


def fbm_noise(shape, octaves=(16, 64, 192), seed=42):
    rng = np.random.default_rng(seed)
    acc = np.zeros(shape, dtype=np.float32)
    weight = 1.0
    total_w = 0.0
    for grid in octaves:
        small = rng.normal(0.0, 1.0, (grid, grid)).astype(np.float32)
        im = Image.fromarray(small, mode="F").resize((shape[1], shape[0]), resample=Image.Resampling.BILINEAR)
        acc += np.asarray(im, dtype=np.float32) * weight
        total_w += weight
        weight *= 0.55
    return acc / total_w


def height_to_normal(height_map, strength=2.2):
    h = height_map.astype(np.float32)
    gx = np.zeros_like(h)
    gy = np.zeros_like(h)
    gx[:, 1:-1] = (h[:, 2:] - h[:, :-2]) * 0.5
    gy[1:-1, :] = (h[2:, :] - h[:-2, :]) * 0.5
    nx = -gx * strength
    ny = gy * strength
    nz = np.ones_like(h)
    length = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx /= length
    ny /= length
    nz /= length
    rgb = np.stack([
        np.clip((nx * 0.5 + 0.5) * 255.0, 0, 255),
        np.clip((ny * 0.5 + 0.5) * 255.0, 0, 255),
        np.clip((nz * 0.5 + 0.5) * 255.0, 0, 255),
    ], axis=-1).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


KEEP_1024 = {"gsk_breaker_face", "gsk_oscl_face", "gsk_monitor_ui", "gsk_esd_mat"}


def save_triplet(name, albedo_rgb, ao_l, rough_l, metal_l, height_f, norm_strength=2.2):
    alb_img = Image.fromarray(np.clip(albedo_rgb, 0, 255).astype(np.uint8), mode="RGB")
    orm = np.stack([
        np.clip(ao_l, 0, 255).astype(np.uint8),
        np.clip(rough_l, 0, 255).astype(np.uint8),
        np.clip(metal_l, 0, 255).astype(np.uint8),
    ], axis=-1)
    orm_img = Image.fromarray(orm, mode="RGB")
    norm_img = height_to_normal(height_f, strength=norm_strength)

    if name not in KEEP_1024:
        alb_img = alb_img.resize((512, 512), Image.Resampling.LANCZOS)
        orm_img = orm_img.resize((512, 512), Image.Resampling.LANCZOS)
        norm_img = norm_img.resize((512, 512), Image.Resampling.LANCZOS)

    alb_img.save(OUT_DIR / f"{name}_albedo.png", optimize=True)
    orm_img.save(OUT_DIR / f"{name}_orm.png", optimize=True)
    norm_img.save(OUT_DIR / f"{name}_normal.png", optimize=True)
    print(f"[TEX OK] {name} ({alb_img.size[0]}px)")


def build_wood_bench():
    n1 = fbm_noise((SIZE, SIZE), octaves=(8, 32, 128), seed=11)
    # Strong horizontal butcher-block planks (8 planks) + fine stretched grain
    grain_raw = fbm_noise((SIZE, 128), octaves=(16, 64), seed=17)
    grain = np.asarray(Image.fromarray(grain_raw, mode="F").resize((SIZE, SIZE), Image.Resampling.BILINEAR), dtype=np.float32)

    y_idx = np.arange(SIZE)[:, None]
    plank_h = SIZE // 8
    plank_id = (y_idx // plank_h)
    plank_shift = (plank_id * 11.0 - 40.0) % 18.0 - 9.0
    seam_mask = ((y_idx % plank_h) < 3) | ((y_idx % plank_h) > plank_h - 3)

    x_idx = np.arange(SIZE)[None, :]
    base_tone = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    base_tone[..., 0] = 148.0 + plank_shift * 1.4 + grain * 18.0 + n1 * 8.0
    base_tone[..., 1] = 104.0 + plank_shift * 1.0 + grain * 13.0 + n1 * 6.0
    base_tone[..., 2] = 64.0 + plank_shift * 0.7 + grain * 8.0 + n1 * 5.0

    # Oil stains & workshop solder burn marks
    oil = np.clip(-n1 - 0.85, 0.0, 1.0)
    base_tone *= (1.0 - oil[..., None] * 0.32)
    base_tone[seam_mask[:, 0]] *= 0.42

    h = grain * 0.45 + n1 * 0.25
    h[seam_mask[:, 0]] -= 2.2
    rough = np.full((SIZE, SIZE), 148.0, dtype=np.float32) + grain * 22.0 - oil * 35.0
    rough[seam_mask[:, 0]] = 230.0
    ao = np.full((SIZE, SIZE), 255.0, dtype=np.float32)
    ao[seam_mask[:, 0]] = 115.0
    metal = np.zeros((SIZE, SIZE), dtype=np.float32)
    save_triplet("gsk_wood_bench", base_tone, ao, rough, metal, h, norm_strength=2.0)


def build_steel_dark():
    n = fbm_noise((SIZE, SIZE), octaves=(12, 48, 192), seed=21)
    brush_raw = fbm_noise((256, 32), octaves=(8, 32), seed=23)
    brush = np.asarray(Image.fromarray(brush_raw, mode="F").resize((SIZE, SIZE), Image.Resampling.BILINEAR), dtype=np.float32)
    wear = np.clip(n - 1.15, 0.0, 1.0)

    rgb = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    rgb[..., 0] = 52.0 + brush * 7.0 + n * 6.0 + wear * 55.0
    rgb[..., 1] = 57.0 + brush * 7.0 + n * 6.0 + wear * 58.0
    rgb[..., 2] = 63.0 + brush * 8.0 + n * 7.0 + wear * 60.0

    rough = 118.0 + n * 24.0 - wear * 45.0
    metal = 195.0 + wear * 50.0
    ao = 248.0 + n * 6.0
    h = brush * 0.35 + n * 0.35
    save_triplet("gsk_steel_dark", rgb, ao, rough, metal, h, norm_strength=1.4)


def build_rust_blue():
    n = fbm_noise((SIZE, SIZE), octaves=(8, 24, 96, 256), seed=31)
    rust_n = fbm_noise((SIZE, SIZE), octaves=(12, 40, 140), seed=33)
    chip_mask = (n + 0.55 * rust_n) > 1.05
    chip_edge = ((n + 0.55 * rust_n) > 0.86) & (~chip_mask)

    rgb = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    rgb[..., 0] = 74.0 + n * 10.0
    rgb[..., 1] = 94.0 + n * 10.0
    rgb[..., 2] = 108.0 + n * 11.0
    # Dark gunmetal / oxidized rust where paint peeled
    rgb[chip_mask] = np.array([104.0, 62.0, 42.0]) + rust_n[chip_mask, None] * 14.0
    rgb[chip_edge] = np.array([56.0, 62.0, 68.0])

    rough = np.full((SIZE, SIZE), 145.0, dtype=np.float32) + n * 20.0
    rough[chip_mask] = 218.0
    metal = np.full((SIZE, SIZE), 110.0, dtype=np.float32)
    metal[chip_mask] = 175.0
    ao = np.full((SIZE, SIZE), 250.0, dtype=np.float32)
    ao[chip_edge] = 155.0
    h = n * 0.35
    h[chip_mask] -= 1.2
    save_triplet("gsk_rust_blue", rgb, ao, rough, metal, h, norm_strength=2.5)


def build_galv_duct():
    # Voronoi-like spangle approximation via stepped multi-frequency noise
    n1 = fbm_noise((SIZE, SIZE), octaves=(24, 64, 192), seed=41)
    n2 = fbm_noise((SIZE, SIZE), octaves=(32, 96), seed=43)
    spangle = np.round((n1 * 0.7 + n2 * 0.5) * 2.2) / 2.2

    rgb = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    rgb[..., 0] = 158.0 + spangle * 15.0 + n2 * 6.0
    rgb[..., 1] = 165.0 + spangle * 15.0 + n2 * 6.0
    rgb[..., 2] = 171.0 + spangle * 16.0 + n2 * 6.0

    rough = 95.0 + spangle * 22.0 + n1 * 12.0
    metal = np.full((SIZE, SIZE), 225.0, dtype=np.float32)
    ao = np.full((SIZE, SIZE), 252.0, dtype=np.float32)
    h = n2 * 0.28 + spangle * 0.20
    save_triplet("gsk_galv_duct", rgb, ao, rough, metal, h, norm_strength=1.1)


def build_red_chest():
    n = fbm_noise((SIZE, SIZE), octaves=(10, 40, 160), seed=51)
    scuff = np.clip(n - 1.35, 0.0, 1.0)
    rgb = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    rgb[..., 0] = 168.0 + n * 8.0 - scuff * 20.0
    rgb[..., 1] = 44.0 + n * 5.0 + scuff * 45.0
    rgb[..., 2] = 36.0 + n * 5.0 + scuff * 55.0

    rough = 82.0 + n * 18.0 + scuff * 70.0
    metal = 95.0 + scuff * 90.0
    ao = np.full((SIZE, SIZE), 252.0, dtype=np.float32)
    h = n * 0.22
    save_triplet("gsk_red_chest", rgb, ao, rough, metal, h, norm_strength=1.0)


def build_cardboard():
    n = fbm_noise((SIZE, SIZE), octaves=(12, 48, 192), seed=61)
    y_idx = np.arange(SIZE)[:, None]
    flute = np.sin(y_idx * 0.45) * 4.5
    rgb = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    rgb[..., 0] = 162.0 + n * 11.0 + flute
    rgb[..., 1] = 128.0 + n * 9.0 + flute * 0.8
    rgb[..., 2] = 84.0 + n * 7.0 + flute * 0.5

    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")
    d = ImageDraw.Draw(im)
    # Packing tape strip across top/middle + white shipping label + stencils
    d.rectangle([0, 440, SIZE, 560], fill=(138, 102, 58))
    d.rectangle([80, 140, 390, 320], fill=(228, 224, 214), outline=(70, 66, 60), width=3)
    d.text((100, 162), "LOT #TF-204", font=F_MONO(30), fill=(26, 28, 32))
    d.text((100, 208), "SMD / CAP / MOSFET", font=F_MONO(24), fill=(48, 52, 58))
    for i in range(14):
        w_bar = 6 if i % 3 == 0 else 12
        d.rectangle([104 + i * 18, 255, 104 + i * 18 + w_bar, 298], fill=(24, 24, 26))
    d.text((540, 210), "ХРУПКОЕ", font=F_SANS(36), fill=(68, 48, 32))

    rough = np.full((SIZE, SIZE), 215.0, dtype=np.float32) + n * 16.0
    rough[440:560, :] = 78.0  # Glossy packing tape
    metal = np.zeros((SIZE, SIZE), dtype=np.float32)
    ao = np.full((SIZE, SIZE), 248.0, dtype=np.float32)
    h = n * 0.4 + flute * 0.12
    save_triplet("gsk_cardboard", np.asarray(im, dtype=np.float32), ao, rough, metal, h, norm_strength=1.8)


def build_tote(name, base_rgb, label_title, seed):
    n = fbm_noise((SIZE, SIZE), octaves=(16, 64, 220), seed=seed)
    rgb = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    for c in range(3):
        rgb[..., c] = base_rgb[c] + n * 8.0
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")
    d = ImageDraw.Draw(im)
    # Molded structural ribs & inventory sticker
    for y in (120, 240, 780, 900):
        d.rectangle([0, y, SIZE, y + 18], fill=tuple(max(0, int(c - 18)) for c in base_rgb))
    d.rectangle([280, 390, 744, 620], fill=(228, 232, 236), outline=(52, 56, 62), width=4)
    d.text((312, 430), label_title, font=F_SANS(42), fill=(26, 30, 36))
    d.text((312, 505), "QTY: 48 PCS", font=F_MONO(32), fill=(58, 66, 74))

    rough = np.full((SIZE, SIZE), 125.0, dtype=np.float32) + n * 14.0
    metal = np.zeros((SIZE, SIZE), dtype=np.float32)
    ao = np.full((SIZE, SIZE), 250.0, dtype=np.float32)
    h = n * 0.25
    save_triplet(name, np.asarray(im, dtype=np.float32), ao, rough, metal, h, norm_strength=1.2)


def build_esd_mat():
    im = Image.new("RGB", (SIZE, SIZE), (38, 86, 126))
    d = ImageDraw.Draw(im)
    # Subtle rubber grain
    n = fbm_noise((SIZE, SIZE), octaves=(24, 96, 256), seed=81)
    arr = np.asarray(im, dtype=np.float32) + n[..., None] * 4.5
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    d = ImageDraw.Draw(im)
    # Precision grid & solder pad cutouts + ruler edge
    for x in range(64, SIZE, 64):
        d.line([(x, 40), (x, SIZE - 40)], fill=(58, 114, 158), width=2)
    for y in range(64, SIZE, 64):
        d.line([(40, y), (SIZE - 40, y)], fill=(58, 114, 158), width=2)
    d.rectangle([12, 12, SIZE - 12, SIZE - 12], outline=(76, 138, 186), width=6)
    d.rectangle([60, 60, 280, 175], fill=(32, 72, 108), outline=(72, 134, 182), width=3)
    d.text((78, 84), "ESD SAFE", font=F_SANS(30), fill=(192, 224, 246))
    d.text((78, 128), "10^6 OHM", font=F_MONO(24), fill=(160, 204, 232))
    # Component pockets on right margin
    for py in (220, 410, 600, 790):
        d.rectangle([820, py, 960, py + 120], fill=(28, 66, 98), outline=(70, 128, 174), width=3)

    rough = np.full((SIZE, SIZE), 165.0, dtype=np.float32) + n * 10.0
    metal = np.zeros((SIZE, SIZE), dtype=np.float32)
    ao = np.full((SIZE, SIZE), 252.0, dtype=np.float32)
    save_triplet("gsk_esd_mat", np.asarray(im, dtype=np.float32), ao, rough, metal, n * 0.25, norm_strength=1.1)


def build_cast_iron():
    n = fbm_noise((SIZE, SIZE), octaves=(16, 64, 256), seed=91)
    rgb = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    rgb[..., 0] = 66.0 + n * 10.0
    rgb[..., 1] = 68.0 + n * 10.0
    rgb[..., 2] = 72.0 + n * 10.0
    rough = 212.0 + n * 22.0
    metal = np.full((SIZE, SIZE), 165.0, dtype=np.float32)
    ao = np.full((SIZE, SIZE), 240.0, dtype=np.float32) + n * 12.0
    save_triplet("gsk_cast_iron", rgb, ao, rough, metal, n * 0.65, norm_strength=3.0)


def build_breaker_face():
    im = Image.new("RGB", (SIZE, SIZE), (212, 216, 220))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SIZE, 96], fill=(42, 46, 52))
    d.text((34, 26), "ЩИТ ГСК · 220В / 32А", font=F_SANS(40), fill=(236, 206, 82))
    # Yellow 220V warning triangle
    d.polygon([(870, 120), (960, 270), (780, 270)], fill=(232, 186, 42), outline=(24, 24, 26))
    d.text((852, 178), "!", font=F_SANS(68), fill=(24, 24, 26))
    # DIN rail & 6 miniature circuit breakers
    d.rectangle([60, 320, 960, 620], fill=(46, 50, 56), outline=(88, 94, 102), width=4)
    d.rectangle([90, 440, 930, 500], fill=(154, 160, 168))
    labels = ["ВВОД", "СВЕТ", "ПК", "ПАЙКА", "ВЫТЯЖКА", "РЕЗЕРВ"]
    for i, lbl in enumerate(labels):
        bx = 105 + i * 136
        d.rectangle([bx, 345, bx + 116, 595], fill=(228, 232, 236), outline=(64, 68, 74), width=3)
        col_sw = (176, 48, 42) if i == 0 else (38, 122, 68)
        d.rectangle([bx + 26, 445, bx + 90, 495], fill=col_sw, outline=(28, 30, 34), width=2)
        d.text((bx + 10, 545), lbl, font=F_MONO(20), fill=(32, 36, 42))
    # Lower terminal busbar & colored wires
    d.rectangle([80, 720, 940, 920], fill=(184, 190, 196), outline=(92, 98, 104), width=3)
    for idx, col in enumerate(((42, 106, 178), (156, 78, 42), (62, 146, 68))):
        d.rectangle([130 + idx * 240, 760, 320 + idx * 240, 815], fill=col)

    rough = np.full((SIZE, SIZE), 140.0, dtype=np.float32)
    metal = np.full((SIZE, SIZE), 70.0, dtype=np.float32)
    ao = np.full((SIZE, SIZE), 250.0, dtype=np.float32)
    h = np.zeros((SIZE, SIZE), dtype=np.float32)
    save_triplet("gsk_breaker_face", np.asarray(im, dtype=np.float32), ao, rough, metal, h, norm_strength=1.0)


def build_oscl_face():
    im = Image.new("RGB", (SIZE, SIZE), (62, 68, 74))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, SIZE - 16, SIZE - 16], fill=(56, 62, 68), outline=(146, 154, 162), width=6)
    # Green oscilloscope CRT screen
    d.rectangle([48, 72, 620, 620], fill=(18, 42, 28), outline=(32, 36, 40), width=8)
    for gx in range(96, 600, 64):
        d.line([(gx, 80), (gx, 612)], fill=(34, 88, 56), width=2)
    for gy in range(128, 600, 64):
        d.line([(56, gy), (612, gy)], fill=(34, 88, 56), width=2)
    pts = [(64 + x * 4, int(346 + 110 * np.sin(x * 0.22))) for x in range(136)]
    d.line(pts, fill=(96, 232, 142), width=5)
    # Right side dials & BNC connectors
    d.text((664, 72), "DSO-100 · TF LAB", font=F_MONO(32), fill=(214, 222, 228))
    for ky in (190, 340, 490):
        for kx in (710, 860):
            d.ellipse([kx - 46, ky - 46, kx + 46, ky + 46], fill=(38, 42, 46), outline=(168, 174, 180), width=4)
            d.line([(kx, ky), (kx + 24, ky - 24)], fill=(224, 186, 62), width=4)
    # Bottom power/BNC jack bar
    for jx in (140, 320, 500, 740, 880):
        d.ellipse([jx - 32, 750 - 32, jx + 32, 750 + 32], fill=(176, 182, 188), outline=(28, 30, 34), width=4)
        d.ellipse([jx - 14, 750 - 14, jx + 14, 750 + 14], fill=(22, 24, 26))
    d.rectangle([80, 855, 940, 935], fill=(38, 42, 48))
    d.text((104, 874), "CH1: 5.0V/div   CH2: 2.0V/div   TIME: 20us   TRIG: AUTO", font=F_MONO(26), fill=(166, 214, 186))

    rough = np.full((SIZE, SIZE), 130.0, dtype=np.float32)
    metal = np.full((SIZE, SIZE), 140.0, dtype=np.float32)
    ao = np.full((SIZE, SIZE), 252.0, dtype=np.float32)
    h = np.zeros((SIZE, SIZE), dtype=np.float32)
    save_triplet("gsk_oscl_face", np.asarray(im, dtype=np.float32), ao, rough, metal, h, norm_strength=1.0)


def build_monitor_ui():
    im = Image.new("RGB", (SIZE, SIZE), (22, 27, 34))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SIZE, 74], fill=(32, 42, 54))
    d.text((28, 18), "TECH FOUNDRY OS v2.4   |   БОКС №1 · ГСК", font=F_SANS(30), fill=(192, 224, 248))
    # Left sidebar & order cards
    d.rectangle([24, 96, 340, SIZE - 24], fill=(28, 35, 44), outline=(56, 74, 92), width=3)
    for i, txt in enumerate(("ЗАКАЗЫ (3)", "СКЛАД ДЕТАЛЕЙ", "ПОЧТА ГСК", "СХЕМЫ ПЛАТ", "АРЕНДА: ОПЛ.")):
        y = 126 + i * 96
        col = (44, 92, 134) if i == 0 else (38, 48, 58)
        d.rectangle([42, y, 322, y + 72], fill=col)
        d.text((60, y + 20), txt, font=F_SANS(26), fill=(216, 228, 240))
    # Main schematic & order window
    d.rectangle([368, 96, SIZE - 24, SIZE - 24], fill=(26, 33, 42), outline=(64, 88, 110), width=3)
    d.text((396, 122), "АКТИВНЫЙ ЗАКАЗ #1042 — POWERBANK 20K PD", font=F_SANS(28), fill=(124, 214, 158))
    d.rectangle([396, 184, 968, 620], fill=(18, 36, 32), outline=(54, 114, 86), width=3)
    for x in range(440, 960, 64):
        d.line([(x, 192), (x, 612)], fill=(28, 56, 46), width=2)
    for y in range(230, 610, 64):
        d.line([(404, y), (960, y)], fill=(28, 56, 46), width=2)
    d.rectangle([500, 260, 860, 520], outline=(84, 212, 146), width=4)
    d.rectangle([540, 310, 660, 440], fill=(42, 118, 78))
    d.rectangle([710, 330, 820, 410], fill=(74, 162, 118))
    d.text((404, 654), "ПОЛЯРНОСТЬ: OK   |   КЗ: НЕ ОБНАРУЖЕНО   |   +250$", font=F_MONO(26), fill=(210, 224, 234))

    rough = np.full((SIZE, SIZE), 65.0, dtype=np.float32)
    metal = np.zeros((SIZE, SIZE), dtype=np.float32)
    ao = np.full((SIZE, SIZE), 255.0, dtype=np.float32)
    h = np.zeros((SIZE, SIZE), dtype=np.float32)
    save_triplet("gsk_monitor_ui", np.asarray(im, dtype=np.float32), ao, rough, metal, h, norm_strength=1.0)


def main():
    build_wood_bench()
    build_steel_dark()
    build_rust_blue()
    build_galv_duct()
    build_red_chest()
    build_cardboard()
    build_tote("gsk_tote_blue", (66, 114, 148), "IC / CAPS", seed=71)
    build_tote("gsk_tote_olive", (96, 112, 78), "CONNECTORS", seed=75)
    build_esd_mat()
    build_cast_iron()
    build_breaker_face()
    build_oscl_face()
    build_monitor_ui()
    print(f"Done generating {len(list(OUT_DIR.glob('*_albedo.png')))} PBR texture sets in {OUT_DIR}")


if __name__ == "__main__":
    main()
