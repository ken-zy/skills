#!/usr/bin/env python3
"""Multi-platform mobile feed simulator & A/B cover readability checker via headless Chrome.

Two modes:
  1. `--mode compare`: Side-by-side Xiaohongshu mobile feed cards (~240px width) to compare A/B/C covers.
  2. `--mode platforms`: Single-episode 5-platform safety-zone inspection sheet showing:
     - 小红书双列 3:4 真实小图
     - 抖音/快手 9:16 播放页（含底部 UI 遮挡模拟 + y=240..1680 安全区线）
     - 抖音/快手 主页 3:4 居中裁切预览
     - 微信视频号 6:7 卡片
     - B站 4:3 手机卡片 + 居中 16:9 裁切预览（含右下角时长角标）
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
    with tempfile.TemporaryDirectory(prefix="hf_sim_") as tmp:
        html_path = Path(tmp) / "sim.html"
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
            raise RuntimeError(f"Chrome simulator failed:\n{res.stderr[-1500:]}")


def data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(path.name)
    mime = mime or "image/png"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def run_compare(items: list[str], title: str, author: str, avatar: Path | None, output: Path) -> None:
    av_html = f'<img class="av" src="{data_uri(avatar)}" />' if (avatar and avatar.is_file()) else '<span class="av-dot"></span>'
    parsed = []
    for raw in items:
        parts = raw.split("::")
        label = parts[0]
        img_path = Path(parts[1]).expanduser().resolve()
        sub = parts[2] if len(parts) > 2 else ""
        if not img_path.is_file():
            raise FileNotFoundError(f"Cover image not found: {img_path}")
        parsed.append((label, data_uri(img_path), sub))

    cols = len(parsed)
    width = max(620, cols * 282 + 56)
    blocks = []
    for label, uri, sub in parsed:
        blocks.append(f"""
        <div class="col">
          <div class="tag-title">{html.escape(label)}</div>
          <div class="tag-sub">{html.escape(sub)}</div>
          <div class="xhs-card">
            <div class="cover-wrap">
              <img class="cover" src="{uri}" />
              <div class="play-btn">▶</div>
            </div>
            <div class="meta">
              <div class="title">{html.escape(title)}</div>
              <div class="foot">
                <div class="author">{av_html}<span>{html.escape(author)}</span></div>
                <div class="like">♡ 1.2k</div>
              </div>
            </div>
          </div>
        </div>""")

    doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {width}px; height: 536px; background: #F4F5F7; color: #18181B;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
    padding: 24px 24px;
  }}
  .header {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 18px; }}
  .header h1 {{ font-size: 18px; font-weight: 700; }}
  .header span {{ font-size: 12px; color: #6B7280; }}
  .grid {{ display: grid; grid-template-columns: repeat({cols}, 1fr); gap: 20px; }}
  .col {{ display: flex; flex-direction: column; align-items: center; }}
  .tag-title {{ font-size: 14px; font-weight: 700; color: #111827; margin-bottom: 3px; }}
  .tag-sub {{ font-size: 12px; color: #6B7280; margin-bottom: 11px; min-height: 16px; }}
  .xhs-card {{
    width: 256px; background: #FFFFFF; border-radius: 12px; overflow: hidden;
    box-shadow: 0 3px 12px rgba(0,0,0,0.07);
  }}
  .cover-wrap {{ position: relative; width: 256px; height: 341px; overflow: hidden; background: #111; }}
  .cover {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .play-btn {{
    position: absolute; top: 10px; right: 10px; width: 26px; height: 26px; border-radius: 50%;
    background: rgba(0,0,0,0.42); color: #fff; font-size: 11px;
    display: flex; align-items: center; justify-content: center; padding-left: 2px;
  }}
  .meta {{ padding: 10px 12px 11px; }}
  .title {{ font-size: 14px; font-weight: 500; line-height: 1.38; color: #1F2937; margin-bottom: 8px; }}
  .foot {{ display: flex; align-items: center; justify-content: space-between; font-size: 12px; color: #6B7280; }}
  .author {{ display: flex; align-items: center; gap: 6px; }}
  .av {{ width: 18px; height: 18px; border-radius: 50%; object-fit: cover; }}
  .av-dot {{ width: 18px; height: 18px; border-radius: 50%; background: #D4FF00; display: inline-block; }}
</style>
</head><body>
  <div class="header">
    <h1>小红书手机双列信息流模拟器（真实小图 0.5 秒可读性横评）</h1>
    <span>Higgsfield Viral Cover Skill</span>
  </div>
  <div class="grid">{''.join(blocks)}</div>
</body></html>"""
    render_html_to_png(doc, output, width, 536)
    print(f"Rendered compare simulator: {output}")


def run_platforms(ep_dir: Path, title: str, author: str, avatar: Path | None, duration: str, output: Path) -> None:
    p34 = ep_dir / "cover_3x4.png"
    p916 = ep_dir / "cover_9x16.png"
    p67 = ep_dir / "cover_6x7.png"
    p43 = ep_dir / "cover_4x3.png"

    missing = [p.name for p in (p34, p916, p67, p43) if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing platform covers in {ep_dir}: {', '.join(missing)}")

    u34, u916, u67, u43 = data_uri(p34), data_uri(p916), data_uri(p67), data_uri(p43)
    av_html = f'<img class="av" src="{data_uri(avatar)}" />' if (avatar and avatar.is_file()) else '<span class="av-dot"></span>'
    t_esc = html.escape(title)
    a_esc = html.escape(author)
    d_esc = html.escape(duration)

    doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1220px; height: 640px; background: #F3F4F6; color: #111827;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
    padding: 24px 26px;
  }}
  .head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 18px; }}
  .head h1 {{ font-size: 19px; font-weight: 800; }}
  .head span {{ font-size: 12px; color: #6B7280; }}
  .row {{ display: flex; gap: 22px; align-items: flex-start; }}
  .slot {{ display: flex; flex-direction: column; align-items: center; }}
  .lbl {{ font-size: 13px; font-weight: 700; margin-bottom: 2px; }}
  .sub {{ font-size: 11px; color: #6B7280; margin-bottom: 10px; }}

  /* 1. XHS 3:4 */
  .xhs-card {{ width: 204px; background: #fff; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.07); }}
  .xhs-img {{ position: relative; width: 204px; height: 272px; }}
  .xhs-img img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .play {{ position: absolute; top: 8px; right: 8px; width: 22px; height: 22px; border-radius: 50%; background: rgba(0,0,0,0.42); color: #fff; font-size: 9px; display: flex; align-items: center; justify-content: center; padding-left: 2px; }}
  .meta {{ padding: 8px 9px; }}
  .meta .t {{ font-size: 12px; font-weight: 500; line-height: 1.35; margin-bottom: 6px; }}
  .meta .f {{ display: flex; justify-content: space-between; align-items: center; font-size: 11px; color: #6B7280; }}
  .author {{ display: flex; align-items: center; gap: 5px; }}
  .av {{ width: 16px; height: 16px; border-radius: 50%; object-fit: cover; }}
  .av-dot {{ width: 16px; height: 16px; border-radius: 50%; background: #D4FF00; display: inline-block; }}

  /* 2. Douyin/Kuaishou 9:16 with safe-zone & UI overlay */
  .dy-phone {{ position: relative; width: 210px; height: 373px; border-radius: 16px; overflow: hidden; background: #000; box-shadow: 0 3px 14px rgba(0,0,0,0.14); }}
  .dy-phone img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .safe-band {{
    position: absolute; left: 0; right: 0; top: 12.5%; bottom: 12.5%;
    border-top: 1.5px dashed rgba(212,255,0,0.85);
    border-bottom: 1.5px dashed rgba(212,255,0,0.85);
    pointer-events: none;
  }}
  .dy-ui-bot {{
    position: absolute; left: 10px; right: 44px; bottom: 12px; color: rgba(255,255,255,0.92);
    font-size: 10px; line-height: 1.35; text-shadow: 0 1px 4px rgba(0,0,0,0.8);
  }}
  .dy-ui-right {{
    position: absolute; right: 8px; bottom: 48px; display: flex; flex-direction: column; gap: 10px; align-items: center;
    color: rgba(255,255,255,0.88); font-size: 12px;
  }}

  /* 3. Douyin profile 3:4 center crop from 9:16 */
  .dy-grid {{ position: relative; width: 192px; height: 256px; border-radius: 8px; overflow: hidden; background: #000; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }}
  .dy-grid img {{ width: 100%; height: 100%; object-fit: cover; object-position: 50% 50%; display: block; }}
  .dy-likes {{ position: absolute; left: 8px; bottom: 6px; color: #fff; font-size: 11px; font-weight: 600; text-shadow: 0 1px 4px rgba(0,0,0,0.8); }}

  /* 4. WeChat Channels 6:7 */
  .wx-card {{ width: 204px; background: #fff; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.07); }}
  .wx-img {{ position: relative; width: 204px; height: 238px; overflow: hidden; }}
  .wx-img img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}

  /* 5. Bilibili 4:3 + centered 16:9 crop with duration badge */
  .bili-stack {{ display: flex; flex-direction: column; gap: 14px; }}
  .bili-card {{ width: 260px; background: #fff; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.07); }}
  .bili-43 {{ position: relative; width: 260px; height: 195px; overflow: hidden; }}
  .bili-169 {{ position: relative; width: 260px; height: 146px; overflow: hidden; }}
  .bili-43 img, .bili-169 img {{ width: 100%; height: 100%; object-fit: cover; object-position: 50% 50%; display: block; }}
  .dur {{
    position: absolute; right: 7px; bottom: 7px; padding: 2px 6px; border-radius: 4px;
    background: rgba(0,0,0,0.74); color: #fff; font-size: 10px; font-weight: 600;
  }}
  .tag-mini {{
    position: absolute; left: 7px; top: 7px; padding: 2px 6px; border-radius: 4px;
    background: rgba(0,0,0,0.58); color: #D4FF00; font-size: 10px; font-weight: 700;
  }}
</style>
</head><body>
  <div class="head">
    <h1>五平台手机信息流与安全区联合体检（零裁字 · 零遮挡 · 0.5 秒可读）</h1>
    <span>{t_esc}</span>
  </div>
  <div class="row">
    <div class="slot">
      <div class="lbl">小红书 3:4 双列</div>
      <div class="sub">1080×1440 · 手机缩略图</div>
      <div class="xhs-card">
        <div class="xhs-img"><img src="{u34}" /><div class="play">▶</div></div>
        <div class="meta">
          <div class="t">{t_esc}</div>
          <div class="f"><div class="author">{av_html}<span>{a_esc}</span></div><div>♡ 998</div></div>
        </div>
      </div>
    </div>

    <div class="slot">
      <div class="lbl">抖音/快手 9:16 播放</div>
      <div class="sub">虚线 = y=240..1680 安全区</div>
      <div class="dy-phone">
        <img src="{u916}" />
        <div class="safe-band"></div>
        <div class="dy-ui-right"><span>♥</span><span>💬</span><span>★</span><span>↗</span></div>
        <div class="dy-ui-bot"><b>@{a_esc}</b><br/>{t_esc}</div>
      </div>
    </div>

    <div class="slot">
      <div class="lbl">抖快主页 3:4 居中裁</div>
      <div class="sub">验证 9:16 居中裁切不裁字</div>
      <div class="dy-grid">
        <img src="{u916}" />
        <div class="dy-likes">▷ 2.4万</div>
      </div>
    </div>

    <div class="slot">
      <div class="lbl">微信视频号 6:7</div>
      <div class="sub">1080×1260 · 主页与分享卡</div>
      <div class="wx-card">
        <div class="wx-img"><img src="{u67}" /></div>
        <div class="meta">
          <div class="t">{t_esc}</div>
          <div class="f"><div class="author">{av_html}<span>{a_esc}</span></div><div>♡ 682</div></div>
        </div>
      </div>
    </div>

    <div class="slot">
      <div class="lbl">B站 4:3 + 居中 16:9</div>
      <div class="sub">上:手机4:3 · 下:动态16:9裁切</div>
      <div class="bili-stack">
        <div class="bili-card">
          <div class="bili-43">
            <img src="{u43}" />
            <div class="dur">{d_esc}</div>
          </div>
          <div class="meta"><div class="t">{t_esc}</div></div>
        </div>
        <div class="bili-card">
          <div class="bili-169">
            <img src="{u43}" />
            <div class="dur">{d_esc}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</body></html>"""
    render_html_to_png(doc, output, 1220, 640)
    print(f"Rendered 5-platform feed simulator: {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-platform mobile feed simulator for cover readability checks.")
    parser.add_argument("--mode", choices=("compare", "platforms"), required=True)
    parser.add_argument("--title", default="一句话讲清楚AI工作流的5个高频词")
    parser.add_argument("--author", default="创作者")
    parser.add_argument("--avatar", default="")
    parser.add_argument("--duration", default="00:15", help="Duration badge text for Bilibili/YouTube preview")
    parser.add_argument("--items", nargs="*", default=[], help="Compare mode: 'Label::path.png::Subtitle'")
    parser.add_argument("--dir", default="", help="Platforms mode: directory containing cover_{3x4,9x16,6x7,4x3}.png")
    parser.add_argument("--output", required=True, help="Output PNG path")
    args = parser.parse_args()

    av = Path(args.avatar).expanduser().resolve() if args.avatar else None
    out = Path(args.output).expanduser().resolve()

    if args.mode == "compare":
        if not args.items:
            raise ValueError("--items is required in compare mode")
        run_compare(args.items, args.title, args.author, av, out)
    else:
        if not args.dir:
            raise ValueError("--dir is required in platforms mode")
        run_platforms(Path(args.dir).expanduser().resolve(), args.title, args.author, av, args.duration, out)


if __name__ == "__main__":
    main()
