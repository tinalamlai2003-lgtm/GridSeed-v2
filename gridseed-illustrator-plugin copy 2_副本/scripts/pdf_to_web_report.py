#!/usr/bin/env python3
"""
Convert a PDF deck to a static web slideshow (one PNG per page).

Usage:
  .web_report_venv/bin/pip install -r scripts/web_report_requirements.txt
  .web_report_venv/bin/python scripts/pdf_to_web_report.py /path/to/your-report.pdf

Opens best with a local server (avoids some browsers blocking file loads):
  cd web-report && python3 -m http.server 8765
  → http://127.0.0.1:8765/
Double-click index.html often still works because slide list is embedded inline.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path


def render_pdf(pdf_path: Path, out_dir: Path, zoom: float) -> tuple[list[str], str]:
    try:
        import fitz
    except ImportError as e:
        raise SystemExit(
            "需要 PyMuPDF。安装: pip install -r scripts/web_report_requirements.txt\n" + str(e)
        ) from e

    doc = fitz.open(pdf_path)
    title = (doc.metadata or {}).get("title") or pdf_path.stem

    slides_dir = out_dir / "slides"
    if slides_dir.is_dir():
        shutil.rmtree(slides_dir)
    slides_dir.mkdir(parents=True, exist_ok=True)

    mat = fitz.Matrix(zoom, zoom)
    names: list[str] = []
    for i in range(len(doc)):
        page = doc.load_page(i)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        name = f"slide-{i + 1:03d}.png"
        pix.save(slides_dir / name)
        names.append(name)
    doc.close()
    return names, title


def write_index(out_dir: Path, slide_names: list[str], title: str) -> None:
    data = json.dumps(slide_names, ensure_ascii=False)
    title_esc = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    html = f"""<!DOCTYPE html>
<html lang="zh-Hans">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title_esc}</title>
  <style>
    :root {{
      --void: #030508;
      --cyan: #00f0ff;
      --muted: #7a8fa3;
      --text: #e6f4ff;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      height: 100%;
      background: var(--void);
      color: var(--text);
      font-family: "Helvetica Neue", "PingFang SC", system-ui, sans-serif;
      overflow: hidden;
    }}
    .bar {{
      position: fixed;
      top: 0; left: 0; right: 0;
      height: 4px;
      background: var(--cyan);
      z-index: 20;
    }}
    .deck {{
      position: fixed;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 0.5rem 0.5rem 3rem;
    }}
    .deck img {{
      max-width: 100%;
      max-height: 100%;
      width: auto;
      height: auto;
      object-fit: contain;
      box-shadow: 0 12px 48px rgba(0,0,0,0.45);
      border-radius: 2px;
    }}
    .hud {{
      position: fixed;
      left: 0; right: 0; bottom: 0;
      padding: 0.65rem 1rem 0.9rem;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      background: linear-gradient(transparent, rgba(3,5,8,0.92));
      z-index: 10;
      font-size: 0.85rem;
      color: var(--muted);
    }}
    .hud strong {{ color: var(--text); font-weight: 600; }}
    .hud button {{
      background: rgba(0,240,255,0.12);
      border: 1px solid rgba(0,240,255,0.35);
      color: var(--cyan);
      padding: 0.35rem 0.85rem;
      border-radius: 4px;
      cursor: pointer;
      font: inherit;
    }}
    .hud button:disabled {{
      opacity: 0.35;
      cursor: not-allowed;
    }}
    .tap {{
      position: fixed;
      top: 4px; bottom: 56px;
      width: 42%;
      z-index: 5;
      cursor: pointer;
    }}
    .tap.prev {{ left: 0; }}
    .tap.next {{ right: 0; }}
    .help {{
      position: fixed;
      right: 12px;
      top: 14px;
      font-size: 0.75rem;
      color: var(--muted);
      opacity: 0.75;
      z-index: 15;
      pointer-events: none;
    }}
    @media (max-width: 600px) {{
      .help {{ display: none; }}
    }}
  </style>
</head>
<body>
  <div class="bar"></div>
  <div class="help">← → 或点击左右区域翻页</div>
  <div class="tap prev" id="tapPrev" aria-hidden="true"></div>
  <div class="tap next" id="tapNext" aria-hidden="true"></div>
  <div class="deck" id="deck">
    <img id="slide" alt="slide" src="" />
  </div>
  <div class="hud">
    <button type="button" id="btnPrev">上一页</button>
    <span><strong id="labelTitle">{title_esc}</strong> · <span id="labelPage">1 / 1</span></span>
    <button type="button" id="btnNext">下一页</button>
  </div>
  <script id="slide-data" type="application/json">{data}</script>
  <script>
(function() {{
  var el = document.getElementById("slide-data");
  var names = JSON.parse(el.textContent);
  var base = "slides/";
  var i = 0;
  var img = document.getElementById("slide");
  var labelPage = document.getElementById("labelPage");
  var btnPrev = document.getElementById("btnPrev");
  var btnNext = document.getElementById("btnNext");
  function show() {{
    img.src = base + names[i];
    labelPage.textContent = (i + 1) + " / " + names.length;
    btnPrev.disabled = i <= 0;
    btnNext.disabled = i >= names.length - 1;
  }}
  function go(delta) {{
    var n = i + delta;
    if (n < 0 || n >= names.length) return;
    i = n;
    show();
  }}
  btnPrev.addEventListener("click", function() {{ go(-1); }});
  btnNext.addEventListener("click", function() {{ go(1); }});
  document.getElementById("tapPrev").addEventListener("click", function() {{ go(-1); }});
  document.getElementById("tapNext").addEventListener("click", function() {{ go(1); }});
  document.addEventListener("keydown", function(e) {{
    if (e.key === "ArrowLeft" || e.key === "PageUp") {{ e.preventDefault(); go(-1); }}
    if (e.key === "ArrowRight" || e.key === "PageDown" || e.key === " ") {{
      e.preventDefault(); go(1);
    }}
  }});
  var sx = 0;
  document.addEventListener("touchstart", function(e) {{
    if (!e.changedTouches.length) return;
    sx = e.changedTouches[0].clientX;
  }}, {{ passive: true }});
  document.addEventListener("touchend", function(e) {{
    if (!e.changedTouches.length) return;
    var dx = e.changedTouches[0].clientX - sx;
    if (dx > 56) go(-1);
    if (dx < -56) go(1);
  }}, {{ passive: true }});
  if (!names.length) {{
    labelPage.textContent = "（无页面）";
    img.alt = "No slides";
    return;
  }}
  show();
}})();
  </script>
</body>
</html>
"""
    (out_dir / "index.html").write_text(html, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="PDF → 网页汇报（静态图幻灯）")
    ap.add_argument("pdf", type=Path, help="输入 PDF 路径")
    ap.add_argument(
        "--out",
        type=Path,
        default=None,
        help="输出目录（默认：项目根下 web-report/）",
    )
    ap.add_argument(
        "--zoom",
        type=float,
        default=2.0,
        help="渲染倍率（越大越清晰，文件越大），默认 2",
    )
    args = ap.parse_args()
    pdf_path = args.pdf.resolve()
    if not pdf_path.is_file():
        print("找不到文件:", pdf_path, file=sys.stderr)
        sys.exit(1)

    root = Path(__file__).resolve().parent.parent
    out_dir = (args.out or (root / "web-report")).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    names, title = render_pdf(pdf_path, out_dir, args.zoom)
    write_index(out_dir, names, title)
    print("已生成:", out_dir / "index.html")
    print("共", len(names), "页。本地预览建议: cd", out_dir, "&& python3 -m http.server 8765")


if __name__ == "__main__":
    main()
