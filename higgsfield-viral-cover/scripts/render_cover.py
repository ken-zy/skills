#!/usr/bin/env python3
"""Mode B (zero-quota) local Higgsfield-style viral cover renderer via headless Chrome.

Supports 4 native visual archetypes (`quote`, `editorial`, `spectacle`, `split`) and
all 5 platform ratios (`3x4`, `9x16`, `6x7`, `4x3`, `16x9`), strictly enforcing
multi-platform safe-zone rules (zero stretching, zero black bars, zero spoilers).
"""

from __future__ import annotations

import argparse
import base64
import html
import mimetypes
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

RATIOS: dict[str, tuple[int, int, str]] = {
    "3x4": (1080, 1440, "cover_3x4.png"),
    "9x16": (1080, 1920, "cover_9x16.png"),
    "6x7": (1080, 1260, "cover_6x7.png"),
    "4x3": (1200, 900, "cover_4x3.png"),
    "16x9": (1280, 720, "cover_16x9.png"),
}

FOUR_PLATFORM_SET = ("3x4", "9x16", "6x7", "4x3")


def find_chrome() -> str:
    env_chrome = os.environ.get("CHROME_PATH")
    if env_chrome and Path(env_chrome).exists():
        return env_chrome
    mac_chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if Path(mac_chrome).exists():
        return mac_chrome
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    raise FileNotFoundError("Google Chrome / Chromium not found; set CHROME_PATH.")


def render_html_to_png(html_text: str, out_path: Path, width: int, height: int) -> None:
    chrome = find_chrome()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hf_cover_") as tmp:
        html_path = Path(tmp) / "cover.html"
        html_path.write_text(html_text, encoding="utf-8")
        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            f"--screenshot={out_path.resolve()}",
            f"--window-size={width},{height}",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"file://{html_path.resolve()}",
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Chrome screenshot failed:\n{res.stderr[-1500:]}")


def file_to_data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(path.name)
    mime = mime or "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def format_subtitle_html(sub: str, accent_word: str) -> str:
    if not sub:
        return ""
    esc = html.escape(sub)
    if accent_word and accent_word in sub:
        esc_acc = html.escape(accent_word)
        esc = esc.replace(esc_acc, f'<span class="accent">{esc_acc}</span>', 1)
    return esc


def build_cover_html(
    *,
    ratio: str,
    archetype: str,
    photo_uri: str,
    photo_right_uri: str | None,
    line1: str,
    line2: str,
    sub: str,
    accent_word: str,
    note: str,
    badge: str,
    accent_color: str,
    photo_pos_x: int,
    photo_pos_y: int,
    photo_scale: float,
) -> str:
    w, h, _ = RATIOS[ratio]
    is_landscape = w > h
    is_tall = ratio == "9x16"
    is_compact = ratio == "6x7"

    l1 = html.escape(line1)
    l2 = html.escape(line2)
    sub_html = format_subtitle_html(sub, accent_word)
    note_esc = html.escape(note)
    badge_esc = html.escape(badge)

    # Safe-zone margins strictly aligned with AGENTS.md
    if ratio == "9x16":
        safe_top, safe_bot, safe_x = 268, 285, 68
    elif ratio == "3x4":
        safe_top, safe_bot, safe_x = 68, 84, 68
    elif ratio == "6x7":
        safe_top, safe_bot, safe_x = 54, 64, 62
    elif ratio == "4x3":
        # Lock strictly inside centered 16:9 safe box (y=112..788) with generous top/bottom breathing room
        safe_top, safe_bot, safe_x = 172, 152, 76
    else:  # 16x9
        safe_top, safe_bot, safe_x = 68, 72, 68

    # Base photo styling per orientation
    if archetype == "split" and photo_right_uri:
        photo_block = f"""
        <div class="split-bg">
          <div class="half left"><img src="{photo_uri}" style="object-position:{photo_pos_x}% {photo_pos_y}%;" /></div>
          <div class="half right"><img src="{photo_right_uri}" style="object-position:{photo_pos_x}% {photo_pos_y}%;" /></div>
          <div class="split-seam"></div>
        </div>
        <div class="scrim-bottom"></div>
        """
    else:
        if is_landscape:
            # Native horizontal recomposition: dark architectural studio on left, crisp real-shot portrait on right!
            img_css = (
                f"position:absolute; right:0; top:0; width:64%; height:100%; "
                f"object-fit:cover; object-position:{photo_pos_x}% {photo_pos_y}%; "
                f"transform:scale({photo_scale}); transform-origin:65% 40%;"
            )
            scrim_html = """
            <div class="scrim-h-left"></div>
            <div class="scrim-h-vignette"></div>
            """
        else:
            # In quote mode, push the live-shot portrait down into the lower 62% so the creator's
            # face stays brightly lit below the dark top typography zone on 3:4, 6:7, and 9:16!
            if archetype == "quote":
                top_push = "23%" if is_tall else ("17%" if is_compact else "19%")
                img_css = (
                    f"position:absolute; left:0; top:{top_push}; width:100%; height:100%; "
                    f"object-fit:cover; object-position:{photo_pos_x}% {photo_pos_y}%; "
                    f"transform:scale({photo_scale}); transform-origin:60% 30%;"
                )
                scrim_html = '<div class="scrim-v-top"></div><div class="scrim-v-left"></div><div class="scrim-vignette"></div>'
            else:
                img_css = (
                    f"position:absolute; inset:0; width:100%; height:100%; "
                    f"object-fit:cover; object-position:{photo_pos_x}% {photo_pos_y}%; "
                    f"transform:scale({photo_scale}); transform-origin:58% 58%;"
                )
                scrim_html = '<div class="scrim-bottom"></div><div class="scrim-vignette"></div>'
        photo_block = f"""
        <div class="photo-layer">
          <img class="photo" src="{photo_uri}" style="{img_css}" />
        </div>
        {scrim_html}
        """

    # Archetype-specific foreground typography & accents
    if archetype == "quote":
        f1 = 84 if is_landscape else (104 if is_compact else 116)
        f2 = 90 if is_landscape else (112 if is_compact else 124)
        sub_sz = 23 if is_landscape else (29 if is_compact else 31)
        note_sz = 34 if is_landscape else 44
        arrow_svg = (
            f"""
            <div class="arrow-wrap">
              <svg class="arrow-svg" viewBox="0 0 340 200" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M 52 16 C 48 104, 112 152, 260 138"
                      stroke="rgba(255,255,255,0.92)" stroke-width="6.5"
                      stroke-linecap="round" stroke-linejoin="round" />
                <path d="M 234 116 L 266 137 L 238 163"
                      stroke="rgba(255,255,255,0.92)" stroke-width="6.5"
                      stroke-linecap="round" stroke-linejoin="round" />
              </svg>
              {f'<div class="hand-note" style="font-size:{note_sz}px;">{note_esc}</div>' if note_esc else ''}
            </div>
            """
            if note_esc
            else ""
        )
        fg_html = f"""
        <div class="quote-block">
          <div class="q-line1" style="font-size:{f1}px;"><span class="q-open">“</span>{l1}</div>
          {f'<div class="q-line2-wrap"><span class="lime-box" style="font-size:{f2}px;">{l2}</span><span class="q-close" style="font-size:{f1}px;">”</span></div>' if l2 else ''}
          {f'<div class="terms-sub" style="font-size:{sub_sz}px;">{sub_html}</div>' if sub_html else ''}
          {arrow_svg}
        </div>
        """
    elif archetype == "spectacle":
        f1 = 86 if is_landscape else (106 if is_compact else 118)
        f2 = 86 if is_landscape else (106 if is_compact else 118)
        sub_sz = 24 if is_landscape else 30
        fg_html = f"""
        {f'<div class="top-badge">{badge_esc}</div>' if badge_esc else ''}
        <div class="spectacle-block">
          <div class="lime-bar"></div>
          <div class="spec-lines">
            <div class="spec-l1" style="font-size:{f1}px;">{l1}</div>
            {f'<div class="spec-l2" style="font-size:{f2}px;">{l2}</div>' if l2 else ''}
            {f'<div class="terms-sub" style="font-size:{sub_sz}px;margin-top:12px;">{sub_html}</div>' if sub_html else ''}
          </div>
        </div>
        """
    else:  # editorial or split
        f1 = 92 if is_landscape else (122 if is_compact else 138)
        f2 = 96 if is_landscape else (128 if is_compact else 146)
        sub_sz = 25 if is_landscape else 32
        fg_html = f"""
        {f'<div class="top-badge">{badge_esc}</div>' if badge_esc else ''}
        <div class="editorial-block {'ed-landscape' if is_landscape and archetype != 'split' else 'ed-bottom'}">
          {f'<div class="terms-sub" style="font-size:{sub_sz}px;margin-bottom:14px;">{sub_html}</div>' if sub_html else ''}
          <div class="ed-l1" style="font-size:{f1}px;">{l1}</div>
          {f'<div class="ed-l2" style="font-size:{f2}px;">{l2}</div>' if l2 else ''}
        </div>
        """

    # Top/left scrim percentages adapt cleanly so the creator's face stays 100% bright and un-dimmed
    v_top_stop1 = "30%" if is_tall else "21%"
    v_top_stop2 = "39%" if is_tall else "31%"
    v_top_stop3 = "49%" if is_tall else "43%"

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: {w}px;
    height: {h}px;
    overflow: hidden;
    background: #0B0F11;
    position: relative;
    font-family: "PingFang SC", "Hiragino Sans GB", "Heiti SC", -apple-system, sans-serif;
  }}

  .photo-layer {{ position: absolute; inset: 0; overflow: hidden; background: #0B0F11; }}
  .photo {{ filter: contrast(1.07) saturate(0.95) brightness(1.03); display: block; }}

  /* Split 50/50 */
  .split-bg {{ position: absolute; inset: 0; display: flex; }}
  .split-bg .half {{ width: 50%; height: 100%; overflow: hidden; position: relative; }}
  .split-bg .half img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .split-bg .half.left img {{ filter: saturate(0.65) contrast(0.96) brightness(0.92) hue-rotate(-8deg); }}
  .split-bg .half.right img {{ filter: saturate(1.08) contrast(1.08) brightness(1.04); }}
  .split-seam {{
    position: absolute; top: 0; bottom: 0; left: 50%; width: 4px;
    margin-left: -2px; background: rgba(255,255,255,0.82); z-index: 4;
  }}

  /* Scrims (vertical) */
  .scrim-v-top {{
    position: absolute; inset: 0;
    background: linear-gradient(174deg,
      rgba(10,14,16,0.98) 0%,
      rgba(10,14,16,0.94) {v_top_stop1},
      rgba(10,14,16,0.62) {v_top_stop2},
      rgba(10,14,16,0.00) {v_top_stop3},
      rgba(10,14,16,0.18) 100%);
  }}
  .scrim-v-left {{
    position: absolute; inset: 0;
    background: linear-gradient(104deg,
      rgba(10,14,16,0.95) 0%,
      rgba(10,14,16,0.82) 22%,
      rgba(10,14,16,0.28) 38%,
      rgba(10,14,16,0.00) 50%);
  }}
  .scrim-bottom {{
    position: absolute; inset: 0;
    background: linear-gradient(180deg,
      rgba(10,14,16,0.16) 0%,
      rgba(10,14,16,0.00) 44%,
      rgba(10,14,16,0.64) 74%,
      rgba(10,14,16,0.94) 100%);
  }}
  .scrim-vignette {{
    position: absolute; inset: 0;
    background: radial-gradient(ellipse 58% 54% at 62% 60%, rgba(0,0,0,0) 46%, rgba(8,12,14,0.40) 100%);
  }}

  /* Scrims (horizontal 4:3 / 16:9) */
  .scrim-h-left {{
    position: absolute; inset: 0;
    background: linear-gradient(90deg,
      rgba(10,14,16,1.00) 0%,
      rgba(10,14,16,0.98) 36%,
      rgba(10,14,16,0.86) 49%,
      rgba(10,14,16,0.28) 63%,
      rgba(10,14,16,0.00) 76%);
  }}
  .scrim-h-vignette {{
    position: absolute; inset: 0;
    background: radial-gradient(ellipse 54% 70% at 74% 48%, rgba(0,0,0,0) 45%, rgba(8,12,14,0.42) 100%);
  }}

  /* Film grain */
  .grain {{
    position: absolute; inset: 0; opacity: 0.04; pointer-events: none; mix-blend-mode: overlay; z-index: 20;
  }}

  /* Quote archetype */
  .quote-block {{
    position: absolute;
    top: {safe_top}px;
    left: {safe_x}px;
    width: {'620px' if is_landscape else f'{w - safe_x * 2}px'};
    z-index: 10;
  }}
  .q-line1 {{
    font-weight: 900; line-height: 1.06; letter-spacing: -0.02em;
    color: #FFFFFF; -webkit-text-stroke: 2px #FFFFFF; margin-bottom: 18px;
  }}
  .q-open {{ margin-left: -0.32em; margin-right: 4px; }}
  .q-close {{
    line-height: 1; color: #FFFFFF; -webkit-text-stroke: 2px #FFFFFF;
    margin-left: 10px; align-self: flex-start;
  }}
  .q-line2-wrap {{ display: flex; align-items: center; margin-bottom: 22px; }}
  .lime-box {{
    display: inline-block;
    background: {accent_color};
    color: #090B0C;
    font-weight: 900;
    -webkit-text-stroke: 2.2px #090B0C;
    line-height: 1.04;
    letter-spacing: -0.015em;
    padding: 8px 22px 12px 20px;
  }}
  .terms-sub {{
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", sans-serif;
    font-weight: 600; letter-spacing: 0.025em; color: rgba(255,255,255,0.85);
  }}
  .terms-sub .accent {{ color: {accent_color}; font-weight: 700; }}
  .arrow-wrap {{ position: relative; margin-top: 12px; height: 210px; }}
  .arrow-svg {{ width: {'260px' if is_landscape else '320px'}; height: {'150px' if is_landscape else '195px'}; display: block; }}
  .hand-note {{
    position: absolute; top: {'134px' if is_landscape else '168px'}; left: 6px;
    font-family: "Kaiti SC", "STKaiti", "PingFang SC", cursive;
    font-weight: 700; color: rgba(255,255,255,0.94); transform: rotate(-4deg); letter-spacing: 0.05em;
  }}

  /* Editorial & Split archetype */
  .editorial-block {{
    position: absolute;
    left: {safe_x}px;
    right: {safe_x}px;
    z-index: 10;
  }}
  .ed-bottom {{
    bottom: {safe_bot}px;
    text-align: center;
  }}
  .ed-landscape {{
    top: 50%;
    transform: translateY(-50%);
    width: 620px;
    text-align: left;
  }}
  .ed-l1 {{
    font-weight: 900; line-height: 1.06; letter-spacing: -0.02em;
    color: #FFFFFF; -webkit-text-stroke: 3px #0A0B0C; paint-order: stroke fill;
    text-shadow: 0 6px 24px rgba(0,0,0,0.45);
  }}
  .ed-l2 {{
    font-weight: 900; line-height: 1.06; letter-spacing: -0.02em;
    color: {accent_color}; -webkit-text-stroke: 3px #0A0B0C; paint-order: stroke fill;
    text-shadow: 0 6px 24px rgba(0,0,0,0.45);
    margin-top: 8px;
  }}

  /* Cinematic Spectacle archetype */
  .top-badge {{
    position: absolute; top: {safe_top}px; right: {safe_x}px; z-index: 12;
    padding: 8px 20px; border-radius: 10px;
    border: 2px solid rgba(255,255,255,0.68);
    background: rgba(10,14,16,0.52);
    color: #FFFFFF; font-size: 28px; font-weight: 700; letter-spacing: 0.08em;
  }}
  .spectacle-block {{
    position: absolute;
    left: {safe_x}px;
    bottom: {safe_bot}px;
    max-width: {'680px' if is_landscape else f'{w - safe_x * 2}px'};
    display: flex;
    align-items: stretch;
    gap: 24px;
    z-index: 10;
  }}
  .lime-bar {{
    width: 16px;
    background: {accent_color};
    flex-shrink: 0;
  }}
  .spec-l1, .spec-l2 {{
    font-weight: 900; line-height: 1.04; letter-spacing: -0.02em;
    color: #FFFFFF; -webkit-text-stroke: 2px #FFFFFF;
    text-shadow: 0 6px 26px rgba(0,0,0,0.55);
  }}
  .spec-l2 {{ margin-top: 6px; }}
</style>
</head><body>
  {photo_block}
  {fg_html}
  <svg class="grain" width="{w}" height="{h}">
    <filter id="g">
      <feTurbulence type="fractalNoise" baseFrequency="0.78" numOctaves="3" stitchTiles="stitch" />
    </filter>
    <rect width="100%" height="100%" filter="url(#g)" />
  </svg>
</body></html>"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Render local Higgsfield-style viral covers via headless Chrome.")
    parser.add_argument("--photo", required=True, help="Primary live-shot photo path")
    parser.add_argument("--photo-right", default="", help="Right photo path (for --archetype split)")
    parser.add_argument("--archetype", choices=("quote", "editorial", "spectacle", "split"), default="quote")
    parser.add_argument("--line1", required=True, help="Headline line 1 (4–8 chars recommended)")
    parser.add_argument("--line2", default="", help="Headline line 2 (highlighted in acid-lime)")
    parser.add_argument("--sub", default="", help="Optional compact subtitle / keyword list")
    parser.add_argument("--accent-word", default="", help="Word inside --sub to highlight in acid-lime")
    parser.add_argument("--note", default="", help="Optional handwritten note next to curved arrow (quote mode)")
    parser.add_argument("--badge", default="", help="Optional small top-right badge (spectacle/editorial mode)")
    parser.add_argument("--accent-color", default="#D4FF00", help="Primary highlight color (default #D4FF00)")
    parser.add_argument("--photo-pos-x", type=int, default=55, help="CSS object-position X percent (default 55)")
    parser.add_argument("--photo-pos-y", type=int, default=28, help="CSS object-position Y percent (default 28)")
    parser.add_argument("--photo-scale", type=float, default=1.08, help="Subtle photo zoom scale (default 1.08)")
    parser.add_argument("--ratio", choices=tuple(RATIOS.keys()), default="3x4", help="Single ratio to render")
    parser.add_argument("--all-platforms", action="store_true", help="Output 3x4, 9x16, 6x7, 4x3 in --out-dir")
    parser.add_argument("--out", default="", help="Exact output PNG path (for single ratio)")
    parser.add_argument("--out-dir", default="", help="Output directory (used with --all-platforms or default filename)")
    args = parser.parse_args()

    photo_path = Path(args.photo).expanduser().resolve()
    if not photo_path.is_file():
        raise FileNotFoundError(f"Photo not found: {photo_path}")
    photo_uri = file_to_data_uri(photo_path)

    photo_right_uri = None
    if args.photo_right:
        pr = Path(args.photo_right).expanduser().resolve()
        if not pr.is_file():
            raise FileNotFoundError(f"Right photo not found: {pr}")
        photo_right_uri = file_to_data_uri(pr)

    ratios_to_run = FOUR_PLATFORM_SET if args.all_platforms else (args.ratio,)
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else photo_path.parent

    for r in ratios_to_run:
        w, h, default_name = RATIOS[r]
        target = Path(args.out).expanduser().resolve() if (args.out and not args.all_platforms) else (out_dir / default_name)
        html_doc = build_cover_html(
            ratio=r,
            archetype=args.archetype,
            photo_uri=photo_uri,
            photo_right_uri=photo_right_uri,
            line1=args.line1,
            line2=args.line2,
            sub=args.sub,
            accent_word=args.accent_word,
            note=args.note,
            badge=args.badge,
            accent_color=args.accent_color,
            photo_pos_x=args.photo_pos_x,
            photo_pos_y=args.photo_pos_y,
            photo_scale=args.photo_scale,
        )
        render_html_to_png(html_doc, target, w, h)
        print(f"Rendered [{r} {w}x{h}]: {target}")


if __name__ == "__main__":
    main()
