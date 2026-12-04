#!/usr/bin/env python3
"""Local zero-quota commercial frequency-separation portrait retoucher via headless Chrome Canvas.

Softens under-eye troughs, nasolabial folds, forehead creases, and sallow shadows while
preserving razor-sharp eyes, glasses frames, hair strands, text, and background.
Zero third-party Python dependencies (pure stdlib + headless Google Chrome).
"""

from __future__ import annotations

import argparse
import base64
import mimetypes
import os
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

STRENGTH_PRESETS = {
    "light": {"smooth_base": 0.42, "smooth_boost": 0.24, "pore_keep": 0.52, "lift": 0.035, "shadow_boost": 0.075},
    "medium": {"smooth_base": 0.58, "smooth_boost": 0.34, "pore_keep": 0.42, "lift": 0.055, "shadow_boost": 0.115},
    "strong": {"smooth_base": 0.72, "smooth_boost": 0.24, "pore_keep": 0.32, "lift": 0.075, "shadow_boost": 0.145},
}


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


def probe_image_size(path: Path) -> tuple[int, int]:
    """Read PNG or JPEG dimensions using Python stdlib (no Pillow required)."""
    data = path.read_bytes()
    # PNG
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return int(w), int(h)
    # JPEG
    if data[:2] == b"\xff\xd8":
        i = 2
        n = len(data)
        while i < n:
            if data[i] != 0xFF:
                i += 1
                continue
            while i < n and data[i] == 0xFF:
                i += 1
            if i >= n:
                break
            marker = data[i]
            i += 1
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                continue
            if i + 2 > n:
                break
            seg_len = struct.unpack(">H", data[i : i + 2])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                return int(w), int(h)
            i += seg_len
    # Fallback via sips on macOS
    res = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)], capture_output=True, text=True)
    w = h = 0
    for line in res.stdout.splitlines():
        if "pixelWidth:" in line:
            w = int(line.split(":")[-1].strip())
        elif "pixelHeight:" in line:
            h = int(line.split(":")[-1].strip())
    if w and h:
        return w, h
    raise ValueError(f"Could not detect dimensions for {path}")


def render_html_to_png(html_text: str, out_path: Path, width: int, height: int) -> None:
    chrome = find_chrome()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hf_retouch_") as tmp:
        html_path = Path(tmp) / "retouch.html"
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
            raise RuntimeError(f"Chrome retouch failed:\n{res.stderr[-1500:]}")


def data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(path.name)
    mime = mime or "image/png"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def parse_xy(val: str) -> tuple[float, float]:
    parts = [float(p.strip()) for p in val.split(",")]
    if len(parts) != 2:
        raise ValueError(f"Expected 'x,y', got {val}")
    return parts[0], parts[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Natural frequency-separation portrait retoucher (zero AI quota).")
    parser.add_argument("--input", required=True, help="Input image path (PNG/JPG)")
    parser.add_argument("--output", required=True, help="Output retouched PNG path")
    parser.add_argument("--strength", choices=("light", "medium", "strong"), default="medium")
    parser.add_argument("--face-center", default="0.48,0.48", help="Normalized face center x,y (0..1, default 0.48,0.48)")
    parser.add_argument("--face-radius", default="0.22,0.20", help="Normalized face oval radius rx,ry (0..1)")
    parser.add_argument("--compare-out", default="", help="Optional path to save before/after side-by-side PNG")
    args = parser.parse_args()

    src = Path(args.input).expanduser().resolve()
    dst = Path(args.output).expanduser().resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Input image not found: {src}")

    w, h = probe_image_size(src)
    cx_n, cy_n = parse_xy(args.face_center)
    rx_n, ry_n = parse_xy(args.face_radius)
    p = STRENGTH_PRESETS[args.strength]

    src_uri = data_uri(src)
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
  * {{ margin: 0; padding: 0; }}
  html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: #111; }}
  canvas {{ display: block; width: {w}px; height: {h}px; }}
</style>
</head><body>
<canvas id="c" width="{w}" height="{h}"></canvas>
<script>
const img = new Image();
img.src = "{src_uri}";
img.onload = () => {{
  const W = {w}, H = {h};
  const c = document.getElementById('c');
  const ctx = c.getContext('2d');
  ctx.drawImage(img, 0, 0, W, H);

  const fcx = Math.round(W * {cx_n});
  const fcy = Math.round(H * {cy_n});
  const frx = Math.max(80, Math.round(W * {rx_n}));
  const fry = Math.max(80, Math.round(H * {ry_n}));

  const rx0 = Math.max(0, fcx - Math.round(frx * 1.35));
  const ry0 = Math.max(0, fcy - Math.round(fry * 1.35));
  const rx1 = Math.min(W, fcx + Math.round(frx * 1.35));
  const ry1 = Math.min(H, fcy + Math.round(fry * 1.35));
  const rw = rx1 - rx0, rh = ry1 - ry0;

  const orig = ctx.getImageData(rx0, ry0, rw, rh);
  const od = orig.data;

  function blurRGB(src, w, h, rad) {{
    const tmp = new Float32Array(w * h * 3);
    const out = new Float32Array(w * h * 3);
    const win = rad * 2 + 1;
    for (let y = 0; y < h; y++) {{
      let r = 0, g = 0, b = 0;
      for (let dx = -rad; dx <= rad; dx++) {{
        const x = Math.min(w - 1, Math.max(0, dx));
        const i = (y * w + x) * 3;
        r += src[i]; g += src[i+1]; b += src[i+2];
      }}
      for (let x = 0; x < w; x++) {{
        const o = (y * w + x) * 3;
        tmp[o] = r / win; tmp[o+1] = g / win; tmp[o+2] = b / win;
        const ia = (y * w + Math.min(w - 1, x + rad + 1)) * 3;
        const is = (y * w + Math.max(0, x - rad)) * 3;
        r += src[ia] - src[is]; g += src[ia+1] - src[is+1]; b += src[ia+2] - src[is+2];
      }}
    }}
    for (let x = 0; x < w; x++) {{
      let r = 0, g = 0, b = 0;
      for (let dy = -rad; dy <= rad; dy++) {{
        const y = Math.min(h - 1, Math.max(0, dy));
        const i = (y * w + x) * 3;
        r += tmp[i]; g += tmp[i+1]; b += tmp[i+2];
      }}
      for (let y = 0; y < h; y++) {{
        const o = (y * w + x) * 3;
        out[o] = r / win; out[o+1] = g / win; out[o+2] = b / win;
        const ia = (Math.min(h - 1, y + rad + 1) * w + x) * 3;
        const is = (Math.max(0, y - rad) * w + x) * 3;
        r += tmp[ia] - tmp[is]; g += tmp[ia+1] - tmp[is+1]; b += tmp[ia+2] - tmp[is+2];
      }}
    }}
    return out;
  }}

  // Edge-preserving bilateral filter (automatically respects dark eyes, eyebrows, glasses rims & text!)
  function bilateralSkin(src, w, h, rad, sigmaColor) {{
    const out = new Float32Array(w * h * 3);
    const inv2Sc2 = 1.0 / (2 * sigmaColor * sigmaColor);
    const inv2Ss2 = 1.0 / (2 * (rad * 0.65) * (rad * 0.65));
    const step = 2;
    for (let y = 0; y < h; y++) {{
      for (let x = 0; x < w; x++) {{
        const ci = (y * w + x) * 3;
        const cr = src[ci], cg = src[ci+1], cb = src[ci+2];
        if (cr < 85 || cr < cg + 7) {{
          out[ci] = cr; out[ci+1] = cg; out[ci+2] = cb;
          continue;
        }}
        let wr = 0, wg = 0, wb = 0, wsum = 0;
        const y0 = Math.max(0, y - rad), y1 = Math.min(h - 1, y + rad);
        const x0 = Math.max(0, x - rad), x1 = Math.min(w - 1, x + rad);
        for (let ny = y0; ny <= y1; ny += step) {{
          const dy = ny - y;
          for (let nx = x0; nx <= x1; nx += step) {{
            const dx = nx - x;
            const ni = (ny * w + nx) * 3;
            const dr = src[ni] - cr, dg = src[ni+1] - cg, db = src[ni+2] - cb;
            const wt = Math.exp(-(dr*dr + dg*dg + db*db) * inv2Sc2 - (dx*dx + dy*dy) * inv2Ss2);
            wr += src[ni] * wt; wg += src[ni+1] * wt; wb += src[ni+2] * wt; wsum += wt;
          }}
        }}
        out[ci] = wr / wsum; out[ci+1] = wg / wsum; out[ci+2] = wb / wsum;
      }}
    }}
    return out;
  }}

  const rgb = new Float32Array(rw * rh * 3);
  for (let i = 0, j = 0; i < od.length; i += 4, j += 3) {{
    rgb[j] = od[i]; rgb[j+1] = od[i+1]; rgb[j+2] = od[i+2];
  }}

  const rad1 = Math.max(8, Math.round(Math.min(W, H) * 0.011));
  const rad2 = Math.max(10, Math.round(Math.min(W, H) * 0.013));
  const smooth1 = bilateralSkin(rgb, rw, rh, rad1, 34);
  const smooth2 = bilateralSkin(smooth1, rw, rh, rad2, 38);
  const fineBlur = blurRGB(rgb, rw, rh, 2);

  // Edge magnitude map to protect crisp high-contrast edges (eyelashes, pupils, glasses frames, nostrils)
  const edgeProtect = new Float32Array(rw * rh);
  for (let y = 1; y < rh - 1; y++) {{
    for (let x = 1; x < rw - 1; x++) {{
      const lL = rgb[(y * rw + x - 1) * 3];
      const lR = rgb[(y * rw + x + 1) * 3];
      const lU = rgb[((y - 1) * rw + x) * 3];
      const lD = rgb[((y + 1) * rw + x) * 3];
      const mag = Math.hypot(lR - lL, lD - lU);
      edgeProtect[y * rw + x] = Math.min(1.0, Math.max(0.0, (mag - 28) / 42));
    }}
  }}

  for (let y = 0; y < rh; y++) {{
    const gy = ry0 + y;
    for (let x = 0; x < rw; x++) {{
      const gx = rx0 + x;
      const j = (y * rw + x) * 3;
      const oi = (y * rw + x) * 4;
      const r = rgb[j], g = rgb[j+1], b = rgb[j+2];

      const rg = r - g, gb = g - b;
      let skin = 1.0;
      skin *= Math.min(1, Math.max(0, (r - 88) / 36));
      skin *= Math.min(1, Math.max(0, (rg - 6) / 16));
      skin *= Math.min(1, Math.max(0, (gb + 6) / 18));
      skin *= Math.min(1, Math.max(0, (98 - rg) / 32)); // exclude saturated lips

      const dx = (gx - fcx) / frx;
      const dy = (gy - fcy) / fry;
      const faceEnv = Math.exp(-0.5 * (dx * dx + dy * dy));
      const sEff = skin * Math.min(1, faceEnv * 2.2) * (1.0 - edgeProtect[y * rw + x] * 0.9);
      if (sEff <= 0.01) continue;

      // Boost softening & shadow lift slightly on mid-face shadow troughs (where local pixel is darker than smooth2)
      const localDip = Math.max(0, (smooth2[j] - r) / 26);
      const dipBoost = Math.min(1.0, localDip);

      const smoothStrength = Math.min(0.92, {p['smooth_base']} + dipBoost * {p['smooth_boost']});
      const poreKeep = {p['pore_keep']} * (1.0 - dipBoost * 0.3);

      let nr = r * (1 - smoothStrength) + smooth2[j] * smoothStrength + (r - fineBlur[j]) * poreKeep;
      let ng = g * (1 - smoothStrength) + smooth2[j+1] * smoothStrength + (g - fineBlur[j+1]) * poreKeep;
      let nb = b * (1 - smoothStrength) + smooth2[j+2] * smoothStrength + (b - fineBlur[j+2]) * poreKeep;

      const lift = 1.0 + {p['lift']} + dipBoost * {p['shadow_boost']};
      nr = nr * lift + 3.5;
      ng = ng * (lift + 0.010) + 3.5;
      nb = nb * (lift + 0.020) + 3.5;

      od[oi]   = Math.min(255, Math.max(0, r * (1 - sEff) + nr * sEff));
      od[oi+1] = Math.min(255, Math.max(0, g * (1 - sEff) + ng * sEff));
      od[oi+2] = Math.min(255, Math.max(0, b * (1 - sEff) + nb * sEff));
    }}
  }}

  ctx.putImageData(orig, rx0, ry0);
}};
</script>
</body></html>"""
    render_html_to_png(html, dst, w, h)
    print(f"Retouched [{args.strength} {w}x{h}]: {dst}")

    if args.compare_out:
        cmp_path = Path(args.compare_out).expanduser().resolve()
        cmp_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 820px; height: 540px; background: #141618; color: #fff;
    font-family: -apple-system, "PingFang SC", sans-serif;
    padding: 22px; display: flex; gap: 22px; justify-content: center;
  }}
  .col {{ width: 376px; text-align: center; }}
  h3 {{ font-size: 14px; font-weight: 600; margin-bottom: 10px; color: #E5E7EB; }}
  img {{ width: 376px; height: 468px; object-fit: cover; border-radius: 10px; display: block; }}
</style>
</head><body>
  <div class="col"><h3>精修前</h3><img src="{src_uri}" /></div>
  <div class="col"><h3>自然精修后（{args.strength}）</h3><img src="{data_uri(dst)}" /></div>
</body></html>"""
        render_html_to_png(cmp_html, cmp_path, 820, 540)
        print(f"Comparison saved: {cmp_path}")


if __name__ == "__main__":
    main()
