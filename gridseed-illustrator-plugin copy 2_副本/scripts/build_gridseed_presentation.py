#!/usr/bin/env python3
"""
Build GridSeed teaching deck — bilingual EN|ZH: intent, problems, features, steps, demos,
key messages (speed, Starter Kit quality, versatility, transformation).

Run:  .pptx_venv/bin/pip install -r scripts/pptx_requirements.txt
      .pptx_venv/bin/python scripts/build_gridseed_presentation.py
Outputs: GridSeed-Plugin-Overview-Bilingual.pptx
Figures: scripts/_pptx_build_cache/*.png (regenerated each build; Needs Pillow)
"""
from __future__ import annotations

import os
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

VOID = RGBColor(0x03, 0x05, 0x08)
DEEP = RGBColor(0x0C, 0x12, 0x20)
TEXT = RGBColor(0xE6, 0xF4, 0xFF)
MUTED = RGBColor(0x7A, 0x8F, 0xA3)
CYAN = RGBColor(0x00, 0xF0, 0xFF)
WHITE = RGBColor(0xF5, 0xF7, 0xFA)
SLATE = RGBColor(0x62, 0x76, 0x8E)

FONT_EN = "Helvetica Neue"
FONT_ZH = "PingFang SC"  # falls back to system CJK in PowerPoint on Windows / Mac

# Full-slide grid watermark PNG path (set in build() after render_figure_assets).
_SLIDE_GRID_TEXTURE: str | None = None

# PNG figures (generated per build) — match CEP palette
_FIG_BG = (0x03, 0x05, 0x08)
_FIG_CYAN = (0x00, 0xF0, 0xFF)
_FIG_WHITE = (0xE6, 0xF4, 0xFF)
_FIG_MUTED = (0x7A, 0x8F, 0xA3)
_FIG_ORANGE = (0xFF, 0xC8, 0x78)
_FIG_MAG = (0xFF, 0x40, 0xB0)
_FIG_TRIM = (0xFF, 0xA5, 0x33)


def _pptx_asset_dir(root: str) -> Path:
    d = Path(root) / "scripts" / "_pptx_build_cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _dashed_hline(draw, y, x0, x1, fill, width, dash=14, gap=8):
    x = x0
    while x < x1:
        xe = min(x + dash, x1)
        draw.line((x, y, xe, y), fill=fill, width=width)
        x = xe + gap


def _dashed_vline(draw, x, y0, y1, fill, width, dash=14, gap=8):
    y = y0
    while y < y1:
        ye = min(y + dash, y1)
        draw.line((x, y, x, ye), fill=fill, width=width)
        y = ye + gap


def _dashed_rect(draw, box, fill, width):
    x0, y0, x1, y1 = box
    _dashed_hline(draw, y0, x0, x1, fill, width)
    _dashed_hline(draw, y1, x0, x1, fill, width)
    _dashed_vline(draw, x0, y0, y1, fill, width)
    _dashed_vline(draw, x1, y0, y1, fill, width)


def render_figure_assets(out_dir: Path) -> dict[str, Path]:
    """Raster diagrams for the deck (no external image files in repo)."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as e:
        raise SystemExit(
            "Pillow is required for figure generation. Install: pip install Pillow\n" + str(e)
        ) from e

    assets: dict[str, Path] = {}
    W, H = 1280, 720
    font = ImageFont.load_default()
    fontsm = ImageFont.load_default()

    # 1 — Composer / preview style board
    im = Image.new("RGB", (W, H), _FIG_BG)
    dr = ImageDraw.Draw(im)
    pad = 56
    inner = (pad, pad, W - pad, H - pad)
    _dashed_rect(dr, inner, _FIG_CYAN, 3)
    dr.text((pad + 8, pad - 28), "Browser preview · SVG mock", fill=_FIG_MUTED, font=font)
    iw = inner[2] - inner[0]
    ih = inner[3] - inner[1]
    # Golden-ish four slots
    gx0, gy0 = inner[0] + 12, inner[1] + 12
    cells = [
        (gx0, gy0, gx0 + int(iw * 0.58), gy0 + int(ih * 0.58)),
        (gx0 + int(iw * 0.62), gy0, inner[2] - 12, gy0 + int(ih * 0.34)),
        (gx0 + int(iw * 0.62), gy0 + int(ih * 0.38), inner[2] - 12, gy0 + int(ih * 0.58)),
        (gx0, gy0 + int(ih * 0.62), inner[2] - 12, inner[3] - 12),
    ]
    for i, c in enumerate(cells):
        dr.rectangle(c, outline=_FIG_ORANGE, width=2)
        dr.text((c[0] + 10, c[1] + 8), f"Photo {i + 1}", fill=_FIG_ORANGE, font=fontsm)
    p = out_dir / "fig_composer_preview.png"
    im.save(p, "PNG")
    assets["composer"] = p

    # 2 — Grid columns (construction)
    im2 = Image.new("RGB", (W, H), _FIG_BG)
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle((40, 40, W - 40, H - 40), outline=_FIG_MUTED, width=1)
    cols = 12
    for ci in range(cols + 1):
        x = 80 + ci * (W - 160) // cols
        dr2.line((x, 60, x, H - 60), fill=_FIG_CYAN, width=1 if ci % 3 else 2)
    dr2.text((60, 20), "GridSeed Grid · 12-column construction", fill=_FIG_WHITE, font=font)
    p2 = out_dir / "fig_grid_12col.png"
    im2.save(p2, "PNG")
    assets["grid12"] = p2

    # 3 — Bleed / trim / safe
    im3 = Image.new("RGB", (W, H), _FIG_BG)
    dr3 = ImageDraw.Draw(im3)
    outer = (80, 80, W - 80, H - 80)
    trim = (120, 120, W - 120, H - 120)
    safe = (180, 180, W - 180, H - 180)
    dr3.rectangle(outer, outline=_FIG_MAG, width=3)
    dr3.text((outer[0] + 8, outer[1] - 22), "Bleed zone", fill=_FIG_MAG, font=fontsm)
    dr3.rectangle(trim, outline=_FIG_TRIM, width=2)
    dr3.text((trim[0] + 8, trim[1] - 22), "Trim / artboard", fill=_FIG_TRIM, font=fontsm)
    dr3.rectangle(safe, outline=_FIG_CYAN, width=2)
    dr3.text((safe[0] + 8, safe[3] + 8), "Safe margin (content)", fill=_FIG_CYAN, font=fontsm)
    dr3.text((W // 2 - 120, 30), "Print setup — bleed expands the artboard", fill=_FIG_WHITE, font=font)
    p3 = out_dir / "fig_bleed_trim.png"
    im3.save(p3, "PNG")
    assets["bleed"] = p3

    # 4 — Starter kit abstract
    im4 = Image.new("RGB", (W, H), _FIG_BG)
    dr4 = ImageDraw.Draw(im4)
    dr4.ellipse((100, 120, 420, 360), fill=(26, 54, 93))
    dr4.ellipse((480, 80, 900, 280), fill=(42, 157, 143))
    dr4.rectangle((720, 320, 1180, 620), fill=(74, 25, 66))
    dr4.text((60, 30), "Starter Kit — theme swatches & shapes (schematic)", fill=_FIG_MUTED, font=font)
    p4 = out_dir / "fig_starter_abstract.png"
    im4.save(p4, "PNG")
    assets["starter"] = p4

    # 5 — CEP / pipeline
    im5 = Image.new("RGB", (W, H), _FIG_BG)
    dr5 = ImageDraw.Draw(im5)
    cx = [200, 500, 800, 1100]
    lab = ["Panel\n(HTML/JS)", "JSX\nhost", "Illustrator\nDOM", "Layers +\nvectors"]
    for i, x in enumerate(cx):
        dr5.ellipse((x - 55, 300, x + 55, 410), outline=_FIG_CYAN, width=3)
        dr5.text((x - 40, 330), str(i + 1), fill=_FIG_CYAN, font=font)
        for j, line in enumerate(lab[i].split("\n")):
            dr5.text((x - 48, 420 + j * 14), line, fill=_FIG_MUTED, font=fontsm)
        if i < len(cx) - 1:
            dr5.line((x + 60, 355, cx[i + 1] - 60, 355), fill=_FIG_MUTED, width=2)
    dr5.text((60, 40), "Architecture — CEP panel talks to ExtendScript host", fill=_FIG_WHITE, font=font)
    p5 = out_dir / "fig_arch_pipeline.png"
    im5.save(p5, "PNG")
    assets["arch"] = p5

    # Slide background — faint uniform mesh on transparent layer (tiny light cells).
    gw, gh = 1600, 900
    gim = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    gdr = ImageDraw.Draw(gim)
    step = 20
    # Cool gray, very low alpha so it reads as a soft watermark over VOID / DEEP fills.
    fine_a = 9
    fine = (140, 158, 178, fine_a)
    gi = 0
    while gi * step <= gw:
        x = gi * step
        gdr.line((x, 0, x, gh), fill=fine, width=1)
        gi += 1
    gj = 0
    while gj * step <= gh:
        y = gj * step
        gdr.line((0, y, gw, y), fill=fine, width=1)
        gj += 1
    pgrid = out_dir / "fig_slide_grid_texture.png"
    gim.save(pgrid, "PNG")
    assets["slide_grid"] = pgrid

    return assets


def add_slide_visual_split(
    slide,
    img_path: str | Path,
    title_en: str,
    title_zh: str,
    pairs: list[tuple[str, str]],
    *,
    image_left: bool = True,
) -> None:
    slide_bg(slide)
    accent_bar(slide)
    wt = slide.shapes.add_textbox(Inches(0.85), Inches(0.42), Inches(11.6), Inches(0.9))
    wtp = wt.text_frame
    h0 = wtp.paragraphs[0]
    h0.text = title_en
    h0.font.size = Pt(26)
    h0.font.bold = True
    h0.font.color.rgb = WHITE
    h0.font.name = FONT_EN
    hz = wtp.add_paragraph()
    hz.text = title_zh
    hz.font.size = Pt(17)
    hz.font.color.rgb = CYAN
    hz.font.name = FONT_ZH

    pic_w = Inches(6.15)
    pic_top = Inches(1.38)
    pic_x_l = Inches(0.5)
    pic_x_r = Inches(6.95)
    tx_x_l = Inches(6.85)
    tx_x_r = Inches(0.6)
    if image_left:
        slide.shapes.add_picture(str(img_path), pic_x_l, pic_top, width=pic_w)
        tx = tx_x_l
    else:
        slide.shapes.add_picture(str(img_path), pic_x_r, pic_top, width=pic_w)
        tx = tx_x_r

    box = slide.shapes.add_textbox(tx, Inches(1.38), Inches(5.95), Inches(5.45))
    tf = box.text_frame
    tf.word_wrap = True
    for i, (en, zh) in enumerate(pairs):
        if i == 0:
            pe = tf.paragraphs[0]
        else:
            pe = tf.add_paragraph()
        pe.text = "• " + en
        pe.font.size = Pt(13)
        pe.font.color.rgb = TEXT
        pe.font.name = FONT_EN
        pe.space_after = Pt(2)
        pz = tf.add_paragraph()
        pz.text = "  " + zh
        pz.font.size = Pt(12)
        pz.font.color.rgb = MUTED
        pz.font.name = FONT_ZH
        pz.space_after = Pt(10)


def add_slide_visual_full_bleed(
    slide,
    img_path: str | Path,
    title_en: str,
    title_zh: str,
    caption_en: str,
    caption_zh: str,
) -> None:
    slide_bg(slide)
    accent_bar(slide)
    wt = slide.shapes.add_textbox(Inches(0.85), Inches(0.38), Inches(11.6), Inches(0.85))
    tfp = wt.text_frame.paragraphs[0]
    tfp.text = title_en
    tfp.font.size = Pt(24)
    tfp.font.bold = True
    tfp.font.color.rgb = WHITE
    tfp.font.name = FONT_EN
    hz = wt.text_frame.add_paragraph()
    hz.text = title_zh
    hz.font.size = Pt(16)
    hz.font.color.rgb = CYAN
    hz.font.name = FONT_ZH

    # Keep image + caption within 7.5\" slide (16:9 assets).
    pic = slide.shapes.add_picture(
        str(img_path),
        Inches(1.0),
        Inches(1.18),
        width=Inches(10.6),
    )
    try:
        max_h = Inches(5.15)
        if pic.height > max_h:
            pic.height = max_h
    except Exception:
        pass
    cap = slide.shapes.add_textbox(Inches(0.9), Inches(6.38), Inches(11.5), Inches(1.05))
    ctf = cap.text_frame
    ctf.word_wrap = True
    c1 = ctf.paragraphs[0]
    c1.text = caption_en
    c1.font.size = Pt(12)
    c1.font.color.rgb = TEXT
    c1.font.name = FONT_EN
    c2 = ctf.add_paragraph()
    c2.text = caption_zh
    c2.font.size = Pt(11)
    c2.font.color.rgb = MUTED
    c2.font.name = FONT_ZH


def slide_bg(slide, color: RGBColor = VOID) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color
    if _SLIDE_GRID_TEXTURE and os.path.isfile(_SLIDE_GRID_TEXTURE):
        try:
            slide.shapes.add_picture(
                _SLIDE_GRID_TEXTURE,
                Inches(0),
                Inches(0),
                width=Inches(13.333333),
                height=Inches(7.5),
            )
        except Exception:
            pass


def accent_bar(slide) -> None:
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.06)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = CYAN
    bar.line.fill.background()


def add_bilingual_hero(
    slide,
    en: str,
    zh: str,
    *,
    y_en: float = 2.35,
    en_size: int = 38,
    zh_size: int = 22,
    deep_bg: bool = False,
) -> None:
    if deep_bg:
        slide_bg(slide, DEEP)
    else:
        slide_bg(slide)
    accent_bar(slide)
    box = slide.shapes.add_textbox(
        Inches(0.95), Inches(y_en), Inches(11.4), Inches(3.2)
    )
    tf = box.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = en
    p1.font.size = Pt(en_size)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.font.name = FONT_EN
    p1.alignment = PP_ALIGN.CENTER
    p1.space_after = Pt(12)
    p2 = tf.add_paragraph()
    p2.text = zh
    p2.font.size = Pt(zh_size)
    p2.font.bold = False
    p2.font.color.rgb = MUTED
    p2.font.name = FONT_ZH
    p2.alignment = PP_ALIGN.CENTER


def add_bilingual_sub(
    slide, en: str, zh: str, *, y_in: float, en_pt: int = 17, zh_pt: int = 15
) -> None:
    box = slide.shapes.add_textbox(Inches(1.1), Inches(y_in), Inches(11.1), Inches(1.9))
    tf = box.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = en
    p1.font.size = Pt(en_pt)
    p1.font.color.rgb = TEXT
    p1.font.name = FONT_EN
    p1.alignment = PP_ALIGN.CENTER
    p1.space_after = Pt(6)
    p2 = tf.add_paragraph()
    p2.text = zh
    p2.font.size = Pt(zh_pt)
    p2.font.color.rgb = MUTED
    p2.font.name = FONT_ZH
    p2.alignment = PP_ALIGN.CENTER


def add_bilingual_bullets(
    slide,
    title_en: str,
    title_zh: str,
    pairs: list[tuple[str, str]],
    *,
    y0: float = 1.05,
) -> None:
    slide_bg(slide)
    accent_bar(slide)
    box = slide.shapes.add_textbox(
        Inches(1.15), Inches(y0), Inches(11.0), Inches(6.0)
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p0 = tf.paragraphs[0]
    p0.text = title_en
    p0.font.size = Pt(26)
    p0.font.bold = True
    p0.font.color.rgb = WHITE
    p0.font.name = FONT_EN
    p0.space_after = Pt(4)
    pz = tf.add_paragraph()
    pz.text = title_zh
    pz.font.size = Pt(17)
    pz.font.bold = False
    pz.font.color.rgb = CYAN
    pz.font.name = FONT_ZH
    pz.space_after = Pt(14)
    for en, zh in pairs:
        pe = tf.add_paragraph()
        pe.text = en
        pe.font.size = Pt(15)
        pe.font.color.rgb = TEXT
        pe.font.name = FONT_EN
        pe.space_after = Pt(2)
        pz2 = tf.add_paragraph()
        pz2.text = zh
        pz2.font.size = Pt(14)
        pz2.font.color.rgb = MUTED
        pz2.font.name = FONT_ZH
        pz2.space_after = Pt(10)


def add_bilingual_columns(
    slide,
    left_title_en: str,
    left_title_zh: str,
    left_pairs: list[tuple[str, str]],
    right_title_en: str,
    right_title_zh: str,
    right_pairs: list[tuple[str, str]],
    *,
    banner_en: str = "What’s inside",
    banner_zh: str = "功能一览",
) -> None:
    slide_bg(slide)
    accent_bar(slide)
    wt = slide.shapes.add_textbox(Inches(0.95), Inches(0.48), Inches(11.4), Inches(0.88))
    wtf = wt.text_frame
    tfp = wtf.paragraphs[0]
    tfp.text = banner_en
    tfp.font.size = Pt(26)
    tfp.font.bold = True
    tfp.font.color.rgb = WHITE
    tfp.font.name = FONT_EN
    tfp.space_after = Pt(2)
    tzh = wtf.add_paragraph()
    tzh.text = banner_zh
    tzh.font.size = Pt(15)
    tzh.font.bold = False
    tzh.font.color.rgb = CYAN
    tzh.font.name = FONT_ZH

    def col(x, t_en, t_zh, pairs):
        box = slide.shapes.add_textbox(Inches(x), Inches(1.35), Inches(5.45), Inches(5.65))
        tf = box.text_frame
        tf.word_wrap = True
        h = tf.paragraphs[0]
        h.text = t_en
        h.font.size = Pt(18)
        h.font.bold = True
        h.font.color.rgb = CYAN
        h.font.name = FONT_EN
        h.space_after = Pt(2)
        h2 = tf.add_paragraph()
        h2.text = t_zh
        h2.font.size = Pt(13)
        h2.font.color.rgb = MUTED
        h2.font.name = FONT_ZH
        h2.space_after = Pt(10)
        for en, zh in pairs:
            e = tf.add_paragraph()
            e.text = "• " + en
            e.font.size = Pt(12)
            e.font.color.rgb = TEXT
            e.font.name = FONT_EN
            e.space_after = Pt(1)
            z = tf.add_paragraph()
            z.text = "  " + zh
            z.font.size = Pt(11)
            z.font.color.rgb = MUTED
            z.font.name = FONT_ZH
            z.space_after = Pt(6)
            z.level = 0

    col(0.85, left_title_en, left_title_zh, left_pairs)
    col(6.95, right_title_en, right_title_zh, right_pairs)


def add_bilingual_steps(
    slide,
    title_en: str,
    title_zh: str,
    steps: list[tuple[str, str, str, str]],
) -> None:
    """Each step: (head_en, head_zh, detail_en, detail_zh)"""
    slide_bg(slide)
    accent_bar(slide)
    box = slide.shapes.add_textbox(
        Inches(1.05), Inches(0.88), Inches(11.2), Inches(6.35)
    )
    tf = box.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title_en
    p0.font.size = Pt(24)
    p0.font.bold = True
    p0.font.color.rgb = WHITE
    p0.font.name = FONT_EN
    p0.space_after = Pt(2)
    pz = tf.add_paragraph()
    pz.text = title_zh
    pz.font.size = Pt(16)
    pz.font.color.rgb = CYAN
    pz.font.name = FONT_ZH
    pz.space_after = Pt(12)
    n = 1
    for h_en, h_zh, d_en, d_zh in steps:
        ph = tf.add_paragraph()
        ph.text = "%d. %s — %s" % (n, h_en, h_zh)
        ph.font.size = Pt(15)
        ph.font.bold = True
        ph.font.color.rgb = CYAN
        ph.font.name = FONT_ZH
        ph.space_after = Pt(2)
        n += 1
        pd = tf.add_paragraph()
        pd.text = d_en
        pd.font.size = Pt(12)
        pd.font.color.rgb = TEXT
        pd.font.name = FONT_EN
        pd.space_after = Pt(1)
        pd2 = tf.add_paragraph()
        pd2.text = d_zh
        pd2.font.size = Pt(11)
        pd2.font.color.rgb = MUTED
        pd2.font.name = FONT_ZH
        pd2.space_after = Pt(10)


def add_compare_bilingual(
    slide,
    left_en: str,
    left_zh: str,
    left_items: list[tuple[str, str]],
    right_en: str,
    right_zh: str,
    right_items: list[tuple[str, str]],
) -> None:
    slide_bg(slide)
    accent_bar(slide)

    def block(x, te, tz, items):
        box = slide.shapes.add_textbox(Inches(x), Inches(1.2), Inches(5.5), Inches(5.4))
        tf = box.text_frame
        tf.word_wrap = True
        h = tf.paragraphs[0]
        h.text = te
        h.font.size = Pt(20)
        h.font.bold = True
        h.font.color.rgb = CYAN
        h.font.name = FONT_EN
        h.space_after = Pt(2)
        h2 = tf.add_paragraph()
        h2.text = tz
        h2.font.size = Pt(14)
        h2.font.color.rgb = MUTED
        h2.font.name = FONT_ZH
        h2.space_after = Pt(12)
        for e, z in items:
            pe = tf.add_paragraph()
            pe.text = "• " + e
            pe.font.size = Pt(14)
            pe.font.color.rgb = TEXT
            pe.font.name = FONT_EN
            pe.space_after = Pt(1)
            pz = tf.add_paragraph()
            pz.text = "  " + z
            pz.font.size = Pt(12)
            pz.font.color.rgb = MUTED
            pz.font.name = FONT_ZH
            pz.space_after = Pt(8)

    block(0.85, left_en, left_zh, left_items)
    block(6.95, right_en, right_zh, right_items)


def build() -> Presentation:
    global _SLIDE_GRID_TEXTURE
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fig = render_figure_assets(_pptx_asset_dir(root))
    _SLIDE_GRID_TEXTURE = str(fig["slide_grid"])

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # 1 Title
    s = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(s)
    accent_bar(s)
    tbox = s.shapes.add_textbox(Inches(0.9), Inches(2.35), Inches(11.5), Inches(3.15))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.text = "GridSeed"
    p.font.size = Pt(54)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = FONT_EN
    p.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph()
    p2.text = "Illustrator 网格与排版插件"
    p2.font.size = Pt(26)
    p2.font.color.rgb = MUTED
    p2.font.name = FONT_ZH
    p2.alignment = PP_ALIGN.CENTER
    p2.space_after = Pt(16)
    p3 = tf.add_paragraph()
    p3.text = "制作者"
    p3.font.size = Pt(14)
    p3.font.color.rgb = SLATE
    p3.font.name = FONT_ZH
    p3.alignment = PP_ALIGN.CENTER
    p3.space_after = Pt(4)
    p4 = tf.add_paragraph()
    p4.text = "Tina 赖紫傲 · Sheryn 王筱钰"
    p4.font.size = Pt(17)
    p4.font.color.rgb = MUTED
    p4.font.name = FONT_ZH
    p4.alignment = PP_ALIGN.CENTER
    add_bilingual_sub(
        s,
        "Teach & pitch deck: intent, problems solved, features, steps, demos — for new designers through experts.",
        "教学与宣讲稿：初衷、解决的问题、功能与步骤、演示案例——从新手到资深都适用。",
        y_in=5.35,
        en_pt=16,
        zh_pt=15,
    )
    foot = s.shapes.add_textbox(Inches(1.0), Inches(6.6), Inches(11.3), Inches(0.55))
    fp = foot.text_frame.paragraphs[0]
    fp.text = "Bilingual EN | ZH · Instant professional grids · Starter Kit consistency · Versatile outputs"
    fp.font.size = Pt(11)
    fp.font.color.rgb = SLATE
    fp.font.name = FONT_EN
    fp.alignment = PP_ALIGN.CENTER

    # 2 Intention
    add_bilingual_bullets(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "Our intention — why GridSeed exists",
        "我们的初衷 —— GridSeed 因何而生",
        [
            (
                "Give every designer—especially beginners—a fast path to professional layout in Illustrator without starting from a blank artboard.",
                "让每位设计师（尤其是新手）不必从空白画板起步，也能在 Illustrator 内快速获得专业级版式骨架。",
            ),
            (
                "Replace long sessions of manual frames, borders, shadows, and ad-hoc styles with one guided, repeatable workflow.",
                "用一条可复现的引导式流程，取代长时间手动画框、描边、阴影与即兴样式。",
            ),
            (
                "Keep structure and look aligned so deliverables stay polished even on tight deadlines.",
                "让结构与视觉同步到位，即便赶稿也能维持精致交付。",
            ),
        ],
    )

    # 3 Problem
    add_bilingual_bullets(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "Problems this plugin solves",
        "插件要解决的核心问题",
        [
            (
                "Manual scaffolding is painfully slow: guides, frames, borders, shadows, and local styles built block by block.",
                "手工搭建令人耗时：参考线、画框、描边、阴影与逐块样式，一步步堆叠。",
            ),
            (
                "Beginners stall between “looking pro” and “shipping on time”; veterans still repeat the same setup artboard after artboard.",
                "新手卡在「显得专业」与「按时交稿」之间；熟手仍在每张画板重复相同前置工作。",
            ),
            (
                "Piecemeal work creates uneven spacing and styling—bad for brand, editorial quality, and client trust.",
                "零碎作业导致间距与风格不一——不利于品牌、编辑质感与客户信任。",
            ),
            (
                "Print and campaign workflows need bleed, trim, and safe zones—easy to forget without a systematic tool.",
                "印刷与活动物料需要出血、裁切与安全区——缺少体系化工具便容易遗忘。",
            ),
        ],
    )

    # 4 Solution
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_bilingual_hero(
        s,
        "Instant professional grids—\nnot pixel-by-pixel craft.",
        "专业网格瞬间就绪——\n而非逐块手工堆砌。",
        y_en=1.85,
        en_size=28,
        zh_size=18,
        deep_bg=True,
    )
    add_bilingual_sub(
        s,
        "One action lays down construction grids, layout frames, optional print guides, and Starter Kit artwork—ready to edit.",
        "一步即可生成构建网格、版式占位、可选印前参考线及 Starter Kit 图形——均已可编辑。",
        y_in=4.95,
    )

    # 5 Features (overview)
    add_bilingual_columns(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "Grid Composer",
        "网格编排器",
        [
            ("Themes + paper/screen formats, portrait/landscape", "主题、纸张/屏幕幅面与横竖方向"),
            ("Live preview = true canvas aspect ratio", "实时预览与真实画布长宽比一致"),
            ("Layouts: golden ratio, modular, masonry, columns…", "版式：黄金比、模块、瀑布流、分栏等"),
            ("Image slots: count, scale %, gap %", "图片槽：数量、缩放与间距（百分比）"),
            ("Print: bleed & safe margins from the panel", "印刷：面板设定出血与安全边距"),
            ("Place on Artboard / regenerate + optional preview PNG", "置入画板 / 重新生成，并可导出预览 PNG"),
        ],
        "Templates · grid construction · Starter Kit",
        "模板 · 网格构建 · Starter Kit",
        [
            ("Format chips: social, poster, editorial, custom px", "幅面芯片：社交、海报、编辑、自定义像素"),
            ("Per-format grid systems & layout levels L1–L6", "按幅面的网格体系与 L1–L6 层级"),
            ("Browser “layout plan” shows image vs text zones", "浏览器「布局示意」区分图区与文区"),
            ("Cyan construction guides: columns & modules in AI", "Illustrator 内青色构建参考线：栏与模块"),
            ("Trim / safe guides when bleed > 0", "出血大于 0 时生成裁切/安全参考线"),
            ("Starter Kit: polished styles; type scales with artboard", "Starter Kit 精致样式；文字随画板自适应"),
        ],
        banner_en="Feature map — what the plugin does today",
        banner_zh="功能地图 —— 插件当前能力一览",
    )

    # 6 Feature detail & value
    add_bilingual_bullets(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "What you get, in practice",
        "实际交付内容（详解）",
        [
            (
                "Professional-looking grid and layout frames in seconds—not hours of hand-drawn boxes and effects.",
                "数秒内得到专业观感的网格与版式框架——无需数小时手动画框与效果。",
            ),
            (
                "Purpose-built presets (social, poster, editorial…) plus custom sizes so the canvas matches the brief immediately.",
                "按用途预设（社交、海报、编辑等）与自定义尺寸，画板即刻对齐简报。",
            ),
            (
                "Print-ready path: panel sends bleed/safe values; host expands artboard and draws trim guides.",
                "印前路径：面板传入出血/安全值；宿主扩展画板并绘制裁切相关参考线。",
            ),
            (
                "Starter Kit layers give a polished visual baseline—swap content, keep the rhythm.",
                "Starter Kit 图层提供精致视觉基线——替换内容即可，节奏由网格锁定。",
            ),
            (
                "Two entry points: quick format chips (Templates tab) or full Composer flow for guided builds.",
                "两条入口：「模板」标签的快速幅面芯片，或完整「网格编排器」引导式搭建。",
            ),
        ],
    )

    # 6b Figure — composer / slots
    s_f0 = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_visual_split(
        s_f0,
        fig["composer"],
        "Figure — image slots in the plan",
        "插图 — 版式中的图片占位",
        [
            (
                "Orange frames = layout rects placed before you swap in photos.",
                "橙色线框 = 置入真实照片前由插件生成的占位区域。",
            ),
            (
                "The dashed frame tracks bleed-safe content logic in the panel.",
                "虚线外框对应面板内「可排版区域」的示意（与画布比例一致）。",
            ),
            (
                "Changing grid preset reshapes these slots — preview updates.",
                "更换网格预设会重算槽位几何 — 预览随之变化。",
            ),
        ],
        image_left=True,
    )

    # 7 Starter Kit
    add_bilingual_bullets(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "Starter Kit — why results look “designed”",
        "Starter Kit —— 成品为何像「精心设计过」",
        [
            (
                "Every theme is curated: color relationships, shape language, and type stacks—not arbitrary gray boxes.",
                "每个主题经筛选：配色关系、形状语言与字体栈——而非随意灰框。",
            ),
            (
                "Consistency is built in: the same rules apply across headline, subhead, body, and accents.",
                "一致性写进体系：标题、副标、正文与点缀遵循同一套规则。",
            ),
            (
                "Beginners get a credible visual baseline immediately; experts use it as a fast mood prototype.",
                "新手立刻获得可信的视觉基线；熟手则用它作快速情绪板原型。",
            ),
            (
                "Swap the theme—keep the grid—iterate for clients without rebuilding scaffolding.",
                "换主题、留网格——在不动骨架的前提下做多方案迭代。",
            ),
        ],
    )

    # 7b Figure — construction grid
    s_f1 = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_visual_split(
        s_f1,
        fig["grid12"],
        "Figure — cyan construction grid",
        "插图 — 青色构建网格",
        [
            (
                "Heavy ticks every three columns for quick alignment with copy blocks.",
                "每三栏加粗刻度，便于与段落栏宽对齐。",
            ),
            (
                "This layer stays editable: lock or hide it after client sign-off.",
                "该构建层可复制后锁定或隐藏，适合定稿后清理。",
            ),
            (
                "Different format specs swap module count (e.g. 6-col editorial).",
                "不同幅面可切换模块数量（如 6 栏编辑网格）。",
            ),
        ],
        image_left=False,
    )

    # 7c Figure — Starter look
    s_f1b = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_visual_split(
        s_f1b,
        fig["starter"],
        "Figure — Starter Kit visual language",
        "插图 — Starter Kit 视觉语言（示意）",
        [
            (
                "Themes bundle fills, accents, and typographic stacks — not flat gray boxes.",
                "主题打包了色面、点缀与字体栈——不是灰色占位块。",
            ),
            (
                "Use the kit as a mood anchor; replace shapes while keeping guides.",
                "可把套件当作情绪板锚点；替换图形时保留参考线体系。",
            ),
            (
                "Switching theme in the panel regenerates coordinated artwork.",
                "在面板中切换主题会生成协调一致的艺术元素组合。",
            ),
        ],
        image_left=True,
    )

    # 8 Time — core promise
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_bilingual_hero(
        s,
        "Professional grids in an instant—\nnot one-by-one frames & styles.",
        "专业网格瞬间生成——\n而非逐框逐样式手搓。",
        y_en=2.15,
        en_size=32,
        zh_size=20,
        deep_bg=True,
    )
    add_bilingual_sub(
        s,
        "Instead of manually building frames, borders, shadows, and local styles block by block,"
        "\nGridSeed drops a complete, good-looking scaffold you can edit immediately.",
        "无需再逐块手动画框、描边、阴影与零散样式；"
        "\nGridSeed 直接铺好完整、耐看、可马上编辑的结构。",
        y_in=4.55,
        en_pt=16,
        zh_pt=14,
    )

    # 9 Beauty — Starter Kit
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_bilingual_hero(
        s,
        "Consistent, polished looks.",
        "一致且精致的外观。",
        y_en=2.45,
        en_size=40,
        zh_size=22,
        deep_bg=False,
    )
    add_bilingual_sub(
        s,
        "Because every layout is paired with a refined Starter Kit, beginners still get cohesive typography, color, and shapes.",
        "每次生成均搭配精心打磨的 Starter Kit，新手也能得到统一的字体层级、色彩与图形语气。",
        y_in=4.45,
    )

    # 10 Versatility
    add_bilingual_bullets(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "High flexibility — one plugin, many deliverables",
        "高度灵活 —— 同一插件，多种交付物",
        [
            ("Mood boards & rapid photo collages", "氛围板与快速照片拼贴"),
            ("Portfolio spreads & case-study layouts", "作品集跨页与案例版式"),
            ("Instagram carousels & social crops", "Instagram 轮播与社交裁切尺寸"),
            ("Product grids, lookbooks, campaign posters", "产品陈列格、造型册、活动海报"),
            ("Editorial modules, pitch decks, client option sets", "编辑模块、提案幻灯、客户多方案"),
        ],
    )

    # 10b Key messages (summary)
    add_bilingual_bullets(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "Key messages — remember these four",
        "关键信息 —— 请记住这四点",
        [
            (
                "Speed: instant professional grids vs. slow manual scaffolding.",
                "速度：专业网格瞬间就绪，对手工搭建的缓慢流程。",
            ),
            (
                "Quality: polished Starter Kit styles keep results attractive and on-brand.",
                "质量：Starter Kit 样式让成品耐看、易保持品牌感。",
            ),
            (
                "Versatility: equally suited to collages, portfolios, social, product, editorial work.",
                "灵活：同样适用于拼贴、作品集、社交、产品与编辑类项目。",
            ),
            (
                "Transformation: repetitive, error-prone tasks become fast, easy, high-confidence workflows.",
                "转变：重复、易错的前置劳动，变为快速、轻松、高信心的流程。",
            ),
        ],
    )

    # 11 Transform
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_bilingual_hero(
        s,
        "From slow repetition\nto fast, quality delivery.",
        "从缓慢重复\n到快速高质交付。",
        y_en=2.35,
        en_size=36,
        zh_size=22,
        deep_bg=True,
    )
    add_bilingual_sub(
        s,
        "GridSeed turns the traditional grind of layout setup into something beginners can finish—and seniors can delegate—with reliable output.",
        "GridSeed 把传统上冗长的版式前置工作，变成新手也能完成、资深者亦愿转交的可预期高质量流程。",
        y_in=4.95,
    )

    # 12 How-to — clear steps
    add_bilingual_steps(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "How to use the plugin — step by step",
        "如何使用插件 —— 清晰步骤",
        [
            (
                "Install & open",
                "安装并打开",
                "Install the CEP extension, restart Illustrator if required, open Window ▸ Extensions ▸ [GridSeed].",
                "安装 CEP 扩展；必要时重启 Illustrator；通过「窗口 ▸ 扩展」打开 GridSeed 面板。",
            ),
            (
                "Choose your path",
                "选择路径",
                "Templates tab: pick a format chip + layout level. Or Grid Composer: theme, size, layout preset.",
                "「模板」标签：选幅面芯片与版式层级。或「网格编排器」：主题、尺寸、版式预设。",
            ),
            (
                "Dial in settings",
                "调整设置",
                "Set portrait/landscape, grid type, image slots, scale/gap; add bleed/safe for print jobs.",
                "设置横竖、网格类型、图片槽与缩放/间距；印刷项目则填出血与安全区。",
            ),
            (
                "Preview",
                "预览",
                "Watch the live panel preview; export PNG to share with stakeholders before placing vectors.",
                "查看面板实时预览；在置入矢量前可导出 PNG 供评审。",
            ),
            (
                "Create in Illustrator",
                "在 Illustrator 中生成",
                "Click Place / Create: construction guides, Starter Kit artwork, and layout frames land on the artboard.",
                "点击置入/生成：参考线、Starter Kit 与版式占位将出现在画板上。",
            ),
            (
                "Customize & ship",
                "替换与交付",
                "Swap photos and type inside the structure; export print PDFs or social assets to spec.",
                "在结构内替换图片与文字；按规格导出印刷 PDF 或社交成品。",
            ),
        ],
    )

    # 13 Demo mood
    add_bilingual_steps(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "Demo — beginner → quality mood board",
        "演示 —— 新手快速做出高质量氛围板",
        [
            (
                "Preset first",
                "先选预设",
                "Pick social or poster preset—aspect and columns are decided for you.",
                "选社交或海报预设——比例与分栏已替你决定。",
            ),
            (
                "Theme second",
                "再选主题",
                "Starter Kit drops background shapes, accents, and headline pairing instantly.",
                "Starter Kit 瞬间铺上背景图形、点缀与标题气质。",
            ),
            (
                "Place once",
                "一键置入",
                "Guides + orange frames show safe placement without guesswork.",
                "参考线与橙色占位框标明安全落位，减少试错。",
            ),
            (
                "Finish fast",
                "快速完成",
                "Swap imagery/copy—proportion and polish remain because the grid enforces rhythm.",
                "替换图与字——网格维持节奏与精致度，成品仍显专业。",
            ),
        ],
    )

    # 14 Demo carousel
    add_bilingual_steps(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "Demo — Instagram / portfolio strip",
        "演示 —— Instagram / 作品集条形版",
        [
            (
                "Match the canvas",
                "对齐画布",
                "Square or vertical format; preview mirrors the final artboard.",
                "方形或竖幅；预览与最终画板一致。",
            ),
            (
                "Pick the rhythm",
                "选定节奏",
                "Modular or editorial grids balance imagery and typography automatically.",
                "模块或编辑网格自动平衡图与文。",
            ),
            (
                "Tune, don’t redraw",
                "微调不重画",
                "Nudge image scale/gap—no manual frame rebuild.",
                "微调图片缩放与间距——无需重画框架。",
            ),
            (
                "Batch consistency",
                "批量一致",
                "Duplicate the artboard recipe for every carousel page—spacing stays coherent.",
                "将同一套设定复制到每张轮播——间距保持统一。",
            ),
        ],
    )

    # 14b Figure — bleed / trim / safe
    s_fb = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_visual_full_bleed(
        s_fb,
        fig["bleed"],
        "Print deep-dive — bleed, trim, safe",
        "印刷深入 — 出血、裁切线与安全区",
        "When bleed mm > 0 the artboard expands; magenta guides show full bleed, orange marks trim, cyan marks safe text keep-out.",
        "出血大于 0 时画板外扩；洋红线示出血范围，橙色为裁切线，青色为正文安全避让区。",
    )

    # 15 Compare
    add_compare_bilingual(
        prs.slides.add_slide(prs.slide_layouts[6]),
        "Traditional manual setup",
        "传统手工搭建",
        [
            ("Hours of frames, borders, shadows, one-off styles", "数小时画框、描边、阴影与一次性样式"),
            ("Inconsistent spacing across boards & exports", "跨画板与导出物间距不一致"),
            ("Guides rebuilt after every client tweak", "客户一改就要重画参考线"),
            ("Bleed / safe zones missed under pressure", "赶稿时易漏出血与安全区"),
        ],
        "With GridSeed",
        "使用 GridSeed",
        [
            ("Seconds to a ready-made professional grid", "数秒得到可用的专业网格"),
            ("Starter Kit keeps typography & color coherent", "Starter Kit 保持字体与色彩协调"),
            ("Structure locked—swap themes or content freely", "骨架锁定——随意换主题或内容"),
            ("Print metadata → guides on the artboard", "印前参数直达画板参考线"),
        ],
    )

    # 15b Architecture (CEP + JSX)
    s_arch = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_visual_split(
        s_arch,
        fig["arch"],
        "Architecture — for instructors & integrators",
        "架构 — 面向讲师与二次开发者",
        [
            (
                "CEP panel (HTML/CSS/JS) serializes user choices into a command string.",
                "CEP 面板（HTML/CSS/JS）将选项序列化为命令串。",
            ),
            (
                "The JSX host parses commands and drives Illustrator DOM + paths + text.",
                "JSX 宿主解析命令并驱动 Illustrator 的文档对象、路径与文字。",
            ),
            (
                "This split keeps UI iteration fast while preserving a single source in hostscript.jsx.",
                "前后端分离让界面迭代更快，版式逻辑集中于 hostscript.jsx。",
            ),
            (
                "New features normally = panel payload + one handler in the host.",
                "新增能力通常在「面板载荷 + 宿主处理函数」两处闭环即可完成。",
            ),
        ],
        image_left=True,
    )

    # 16 Closing
    s = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(s, VOID)
    accent_bar(s)
    box = s.shapes.add_textbox(Inches(0.95), Inches(2.65), Inches(11.4), Inches(2.4))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = "GridSeed"
    p.font.size = Pt(56)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = FONT_EN
    p.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph()
    p2.text = "结构数秒就绪 · 美感来自体系"
    p2.font.size = Pt(22)
    p2.font.color.rgb = MUTED
    p2.font.name = FONT_ZH
    p2.alignment = PP_ALIGN.CENTER
    add_bilingual_sub(
        s,
        "Instant grids · Starter Kit polish · Flexible deliverables · Less grind, more design. — Thank you.",
        "网格瞬达 · Starter Kit 保质感 · 交付物灵活 · 少重复劳动，多设计创作。—— 谢谢。",
        y_in=5.05,
    )

    return prs


if __name__ == "__main__":
    _root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(_root, "GridSeed-Plugin-Overview-Bilingual.pptx")
    prs = build()
    prs.save(out)
    print("Wrote:", out)
