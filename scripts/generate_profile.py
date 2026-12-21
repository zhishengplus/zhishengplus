#!/usr/bin/env python3
"""
ZhiSheng GitHub Profile Generator · 观天手札 (Sky Observatory)
Generates dual-theme (Light: Clear Sky / Dark: Midnight Observatory) animated SVGs
with live GitHub metrics and zero third-party runtime card dependencies.
"""

from __future__ import annotations

import datetime
import html
import json
import math
import os
import re
import urllib.request
from pathlib import Path

USERNAME = "zhishengplus"
ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
GLYPHS_PATH = Path(__file__).resolve().parent / "glyphs.json"

FONT_SANS = "'PingFang SC', 'Noto Sans SC', 'Hiragino Sans GB', 'Microsoft YaHei UI', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_NUM = "'SF Pro Display', 'Segoe UI Variable Display', 'Segoe UI', -apple-system, 'PingFang SC', sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Mono', 'SFMono-Regular', Consolas, ui-monospace, monospace"

THEMES = {
    "dark": {
        "name": "dark",
        "bg_outer": "#0d1117",
        "card_top": "#091325",
        "card_mid": "#0e1d36",
        "card_bot": "#132846",
        "stage_top": "#071020",
        "stage_bot": "#10233f",
        "border": "#8ec9c2",
        "border_op": "0.19",
        "rim_top": "#ffffff",
        "rim_op": "0.12",
        "hair": "#9fbedb",
        "hair_op": "0.15",
        "ink": "#eef5fa",
        "ink2": "#b4c8da",
        "muted": "#728ca4",
        "gold": "#e9b77c",
        "gold_hi": "#f7ddb5",
        "teal": "#8ec9c2",
        "sky": "#7db6dc",
        "violet": "#a992f0",
        "coral": "#e39b84",
        "pill_bg": "#ffffff",
        "pill_bg_op": "0.055",
        "pill_bd": "#cde2f2",
        "pill_bd_op": "0.14",
        "dock_bg": "#060e1c",
        "dock_op": "0.64",
        "phone_top": "#0c1b33",
        "phone_mid": "#152b4c",
        "phone_bot": "#1c385e",
        "subcard_bg": "#0a162a",
        "subcard_op": "0.94",
        "shadow_op": "0.52",
        "live_dot": "#7de3b5",
    },
    "light": {
        "name": "light",
        "bg_outer": "#ffffff",
        "card_top": "#e9f3fa",
        "card_mid": "#f3f7fb",
        "card_bot": "#f8f0e4",
        "stage_top": "#dcecf7",
        "stage_bot": "#f5ede0",
        "border": "#16425b",
        "border_op": "0.14",
        "rim_top": "#ffffff",
        "rim_op": "0.92",
        "hair": "#16425b",
        "hair_op": "0.12",
        "ink": "#14202b",
        "ink2": "#3b4f61",
        "muted": "#61788a",
        "gold": "#be7730",
        "gold_hi": "#e5a856",
        "teal": "#155b68",
        "sky": "#3477a1",
        "violet": "#6558b5",
        "coral": "#b55f47",
        "pill_bg": "#ffffff",
        "pill_bg_op": "0.76",
        "pill_bd": "#16425b",
        "pill_bd_op": "0.14",
        "dock_bg": "#ffffff",
        "dock_op": "0.74",
        "phone_top": "#c7def0",
        "phone_mid": "#e4eff7",
        "phone_bot": "#f7eee2",
        "subcard_bg": "#ffffff",
        "subcard_op": "0.93",
        "shadow_op": "0.13",
        "live_dot": "#178b60",
    },
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def load_glyphs() -> dict:
    with open(GLYPHS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def render_serif_text(
    glyphs_db: dict,
    style_key: str,
    text: str,
    x: float,
    baseline_y: float,
    size: float,
    fill: str,
    tracking: float = 0.0,
    align: str = "left",
    opacity: float = 1.0,
) -> str:
    """Render Chinese editorial serif string as pure resolution-independent SVG <path> outlines."""
    spec = glyphs_db[style_key]
    upm = spec["upm"]
    scale = size / upm
    gmap = spec["glyphs"]

    advances = []
    for ch in text:
        g = gmap.get(ch)
        advances.append(g["w"] * scale if g else size * (0.45 if ch == " " else 1.0))

    total_w = sum(advances) + tracking * max(0, len(text) - 1)
    if align == "center":
        cur_x = x - total_w / 2.0
    elif align == "right":
        cur_x = x - total_w
    else:
        cur_x = x

    parts = []
    for ch, adv in zip(text, advances):
        g = gmap.get(ch)
        if g and g["d"]:
            parts.append(
                f'<path d="{g["d"]}" transform="translate({cur_x:.2f},{baseline_y:.2f}) scale({scale:.5f},{-scale:.5f})"/>'
            )
        cur_x += adv + tracking

    op_attr = f' opacity="{opacity}"' if opacity < 1.0 else ""
    return f'<g fill="{fill}"{op_attr} aria-label="{esc(text)}">{"".join(parts)}</g>'


def github_get_json(url: str) -> dict | list | None:
    headers = {
        "User-Agent": "zhishengplus-profile-generator",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def fetch_contributions_html(username: str) -> dict | None:
    """Scrape GitHub's public contributions fragment which includes anonymized private counts."""
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ZhishengObservatory/1.0)"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            page = resp.read().decode("utf-8", "ignore")
    except Exception:
        return None

    m_total = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", page)
    heading_total = int(m_total.group(1).replace(",", "")) if m_total else 0

    td_tags = re.findall(r'<td\b[^>]*data-date="\d{4}-\d{2}-\d{2}"[^>]*>', page)
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', page))
    days = []
    for tag in td_tags:
        dt_m = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        id_m = re.search(r'id="([^"]+)"', tag)
        if dt_m and id_m:
            tip = tips.get(id_m.group(1), "").strip()
            cm = re.match(r"(\d+)\s+contribution", tip)
            cnt = int(cm.group(1)) if cm else 0
            days.append((dt_m.group(1), cnt))

    if not days:
        return None

    days.sort(key=lambda x: x[0])
    parsed_sum = sum(c for _, c in days)
    total = max(heading_total, parsed_sum)
    max_day = max((c for _, c in days), default=0)
    active_days = sum(1 for _, c in days if c > 0)

    weekly: list[tuple[str, int]] = []
    first_active_idx = next((i for i, (_, c) in enumerate(days) if c > 0), max(0, len(days) - 140))
    start_idx = max(0, min(first_active_idx - 7, len(days) - 140))
    sliced = days[start_idx:]
    for i in range(0, len(sliced), 7):
        chunk = sliced[i : i + 7]
        if chunk:
            weekly.append((chunk[0][0], sum(c for _, c in chunk)))

    return {
        "total": total,
        "max_day": max_day,
        "active_days": active_days,
        "weekly": weekly,
    }


def fetch_metrics() -> dict:
    metrics = {
        "followers": 12,
        "total_stars": 361,
        "total_forks": 20,
        "weather_stars": 359,
        "weather_forks": 20,
        "weather_version": "v0.1.7.3",
        "bookshelf_version": "v2.2.0",
        "yeyi_version": "v0.7.2",
        "public_works": 4,
        "contributions": 557,
        "max_day": 78,
        "active_days": 39,
        "weekly": [
            ("2026-08-02", 1), ("2026-08-09", 0), ("2026-08-16", 1), ("2026-08-23", 0),
            ("2026-08-30", 0), ("2026-09-06", 2), ("2026-09-13", 0), ("2026-09-20", 0),
            ("2026-09-27", 5), ("2026-10-04", 13), ("2026-10-11", 1), ("2026-10-18", 1),
            ("2026-10-25", 0), ("2026-11-01", 1), ("2026-11-08", 65), ("2026-11-15", 87),
            ("2026-11-22", 6), ("2026-11-29", 40), ("2026-12-06", 284), ("2026-12-13", 42),
            ("2026-12-20", 13),
        ],
    }

    user = github_get_json(f"https://api.github.com/users/{USERNAME}")
    if isinstance(user, dict) and "followers" in user:
        metrics["followers"] = int(user["followers"])

    repos = github_get_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    if isinstance(repos, list) and repos:
        non_forks = [r for r in repos if not r.get("fork")]
        metrics["total_stars"] = sum(int(r.get("stargazers_count", 0)) for r in non_forks)
        metrics["total_forks"] = sum(int(r.get("forks_count", 0)) for r in non_forks)
        original_works = [r for r in non_forks if r.get("name") != USERNAME]
        if original_works:
            metrics["public_works"] = len(original_works)
        for r in non_forks:
            if r.get("name") == "ZhishengWeather":
                metrics["weather_stars"] = int(r.get("stargazers_count", metrics["weather_stars"]))
                metrics["weather_forks"] = int(r.get("forks_count", metrics["weather_forks"]))

    for repo_name, key in [
        ("ZhishengWeather", "weather_version"),
        ("dsh-project-bookshelf", "bookshelf_version"),
        ("yeyi-translator", "yeyi_version"),
    ]:
        rel = github_get_json(f"https://api.github.com/repos/{USERNAME}/{repo_name}/releases/latest")
        if isinstance(rel, dict) and rel.get("tag_name"):
            metrics[key] = str(rel["tag_name"])

    contrib = fetch_contributions_html(USERNAME)
    if contrib and contrib["total"] > 0:
        metrics["contributions"] = contrib["total"]
        metrics["max_day"] = contrib["max_day"]
        metrics["active_days"] = contrib["active_days"]
        if len(contrib["weekly"]) >= 6:
            metrics["weekly"] = contrib["weekly"]

    tz_bj = datetime.timezone(datetime.timedelta(hours=8))
    metrics["synced_date"] = datetime.datetime.now(tz_bj).strftime("%Y-%m-%d")
    return metrics


def smooth_spline_path(points: list[tuple[float, float]]) -> str:
    if not points:
        return ""
    if len(points) == 1:
        return f"M {points[0][0]:.2f} {points[0][1]:.2f}"
    d = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    n = len(points)
    for i in range(n - 1):
        p0 = points[max(0, i - 1)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(n - 1, i + 2)]
        cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
        cp1y = p1[1] + (p2[1] - p0[1]) / 6.0
        cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
        cp2y = p2[1] - (p3[1] - p1[1]) / 6.0
        min_y = min(p1[1], p2[1])
        max_y = max(p1[1], p2[1])
        cp1y = max(min_y - 4, min(max_y, cp1y))
        cp2y = max(min_y - 4, min(max_y, cp2y))
        d.append(f"C {cp1x:.2f} {cp1y:.2f}, {cp2x:.2f} {cp2y:.2f}, {p2[0]:.2f} {p2[1]:.2f}")
    return " ".join(d)


# =============================================================================
# 1. HERO OBSERVATORY SVG (900 x 396)
# =============================================================================
def build_hero(t: dict, m: dict, g: dict) -> str:
    is_dark = t["name"] == "dark"
    w, h = 900, 396

    if is_dark:
        sky_stops = """
          <stop offset="0%" stop-color="#191f34"/>
          <stop offset="28%" stop-color="#0e1d38"/>
          <stop offset="68%" stop-color="#081326"/>
          <stop offset="100%" stop-color="#050b18"/>
        """
        dawn_bloom = '<ellipse cx="86" cy="272" rx="280" ry="155" fill="url(#dawnGlow)" opacity="0.72"/>'
        zenith_bloom = '<ellipse cx="755" cy="130" rx="250" ry="150" fill="url(#moonGlow)" opacity="0.90"/>'
        ridge_colors = ("#0d1f3c", "#0a182f", "#071122")
        ridge_ops = ("0.55", "0.72", "0.88")
    else:
        sky_stops = """
          <stop offset="0%" stop-color="#f8ece0"/>
          <stop offset="32%" stop-color="#dfeef7"/>
          <stop offset="70%" stop-color="#c0daec"/>
          <stop offset="100%" stop-color="#adcbe2"/>
        """
        dawn_bloom = '<ellipse cx="112" cy="245" rx="300" ry="165" fill="url(#dawnGlow)" opacity="0.78"/>'
        zenith_bloom = '<ellipse cx="672" cy="118" rx="265" ry="155" fill="url(#sunGlow)" opacity="0.92"/>'
        ridge_colors = ("#8cb4d0", "#b2cfe2", "#e7eef4")
        ridge_ops = ("0.26", "0.40", "0.62")

    # Celestial Meridian Arc cleanly positioned ABOVE the title block:
    # M 42 104 Q 470 28 866 150
    # Points along Q(t):
    # t=0.07 -> x≈100, y≈94  (06:00 晨曦 — well above 枳生 top at y≈128!)
    # t=0.52 -> x≈476, y≈69  (14:00 澄空)
    # t=0.72 -> x≈640, y≈84  (18:30 霞光)
    # t=0.92 -> x≈802, y≈128 (22:00 夜色)
    if is_dark:
        stars_coords = [
            (72, 62, 1.0, "s1"), (156, 66, 0.9, "s2"), (238, 56, 1.3, "s3"), (312, 70, 0.9, "s4"),
            (376, 52, 1.1, "s2"), (442, 58, 0.9, "s1"), (528, 48, 1.4, "s3"), (584, 66, 1.0, "s4"),
            (634, 48, 1.3, "s1"), (688, 74, 1.0, "s2"), (742, 54, 1.5, "s3"), (818, 58, 1.2, "s1"),
            (862, 92, 1.0, "s2"), (848, 152, 0.9, "s3"), (704, 128, 1.1, "s1"), (622, 146, 0.9, "s4"),
            (566, 122, 1.2, "s2"), (512, 98, 0.8, "s3"), (774, 198, 1.0, "s2"), (846, 206, 0.8, "s4"),
            (674, 192, 1.0, "s1"), (612, 212, 1.1, "s3"), (540, 174, 0.8, "s2"), (726, 224, 1.2, "s1"),
            (804, 232, 0.9, "s4"), (472, 118, 0.8, "s1"),
        ]
        stars_svg = "".join(
            f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{t["gold_hi"] if i % 5 == 0 else "#dceeff"}" class="{cls}"/>'
            for i, (sx, sy, sr, cls) in enumerate(stars_coords)
        )
        # Delicate astronomical constellation lines in upper-right vault
        constellation_svg = f"""
        <g stroke="{t['teal']}" stroke-width="0.6" opacity="0.16" fill="none">
          <polyline points="584,66 634,48 688,74 742,54"/>
          <polyline points="622,146 674,192 726,224 774,198"/>
        </g>
        """
        meteor_svg = """
        <g class="meteor">
          <line x1="690" y1="42" x2="578" y2="96" stroke="url(#meteorGrad)" stroke-width="1.6" stroke-linecap="round"/>
          <circle cx="578" cy="96" r="2.1" fill="#fff7e6"/>
        </g>
        """
        celestial_svg = f"""
        <g transform="translate(768, 134)">
          <g class="astrolabe" opacity="0.22">
            <circle cx="0" cy="0" r="68" fill="none" stroke="{t['teal']}" stroke-width="0.7" stroke-dasharray="2 6"/>
            <circle cx="0" cy="0" r="50" fill="none" stroke="{t['gold']}" stroke-width="0.65" stroke-dasharray="16 10 2 10"/>
            <line x1="-78" y1="0" x2="-58" y2="0" stroke="{t['teal']}" stroke-width="0.7"/>
            <line x1="58" y1="0" x2="78" y2="0" stroke="{t['teal']}" stroke-width="0.7"/>
            <line x1="0" y1="-78" x2="0" y2="-58" stroke="{t['teal']}" stroke-width="0.7"/>
            <line x1="0" y1="58" x2="0" y2="78" stroke="{t['teal']}" stroke-width="0.7"/>
          </g>
          <circle cx="0" cy="0" r="36" fill="url(#moonAura)" class="halo"/>
          <path d="M 8 -20 A 22 22 0 1 0 21 15 A 17.5 17.5 0 1 1 8 -20 Z" fill="url(#moonFace)"/>
          <circle cx="-28" cy="-18" r="1.4" fill="{t['gold_hi']}" class="s1"/>
          <circle cx="32" cy="-12" r="1.1" fill="#dceeff" class="s3"/>
        </g>
        <circle cx="100" cy="94" r="3" fill="{t['gold']}" opacity="0.82"/>
        <circle cx="100" cy="94" r="7.5" fill="{t['gold']}" opacity="0.18"/>
        <circle cx="486" cy="70" r="2.5" fill="{t['teal']}" opacity="0.75"/>
        <circle cx="614" cy="80" r="3.2" fill="none" stroke="{t['gold']}" stroke-width="1.2" opacity="0.85"/>
        """
        atmosphere_svg = constellation_svg + stars_svg + meteor_svg + celestial_svg
    else:
        atmosphere_svg = f"""
        <g class="cloudA" opacity="0.66">
          <path d="M 412 152 Q 448 130 496 138 Q 534 120 578 136 Q 618 134 646 152 Z" fill="url(#cloudGrad)"/>
          <path d="M 500 222 Q 544 204 596 212 Q 634 200 680 222 Z" fill="url(#cloudGrad)" opacity="0.58"/>
        </g>
        <g class="cloudB" opacity="0.54">
          <path d="M 656 190 Q 702 170 754 178 Q 796 168 842 190 Z" fill="url(#cloudGrad)"/>
        </g>
        <!-- Radiant Golden Sun on Clear Sky side -->
        <g transform="translate(686, 124)">
          <g class="astrolabe" opacity="0.22">
            <circle cx="0" cy="0" r="66" fill="none" stroke="{t['teal']}" stroke-width="0.7" stroke-dasharray="2 6"/>
            <circle cx="0" cy="0" r="48" fill="none" stroke="{t['gold']}" stroke-width="0.7" stroke-dasharray="18 10 3 10"/>
            <line x1="-76" y1="0" x2="-56" y2="0" stroke="{t['teal']}" stroke-width="0.7"/>
            <line x1="56" y1="0" x2="76" y2="0" stroke="{t['teal']}" stroke-width="0.7"/>
            <line x1="0" y1="-76" x2="0" y2="-56" stroke="{t['teal']}" stroke-width="0.7"/>
            <line x1="0" y1="56" x2="0" y2="76" stroke="{t['teal']}" stroke-width="0.7"/>
          </g>
          <circle cx="0" cy="0" r="48" fill="url(#sunAura)" class="halo"/>
          <circle cx="0" cy="0" r="22" fill="url(#sunCore)"/>
        </g>
        <!-- Meridian dots -->
        <circle cx="100" cy="94" r="3" fill="{t['gold']}" opacity="0.72"/>
        <circle cx="486" cy="70" r="3" fill="{t['gold']}" opacity="0.82"/>
        <circle cx="614" cy="80" r="3.6" fill="none" stroke="{t['coral']}" stroke-width="1.3" opacity="0.8"/>
        <g transform="translate(822, 134)" opacity="0.85">
          <path d="M 3 -9 A 10 10 0 1 0 9 7 A 8 8 0 1 1 3 -9 Z" fill="#ffffff"/>
        </g>
        """

    # Vector Serif Display Title & Tagline (clearly below arc!)
    title_paths = render_serif_text(g, "serif_600", "枳生", 46, 194, 72, t["ink"], tracking=6)
    tagline_paths = render_serif_text(g, "serif_480", "看天气，也看见天空。", 48, 246, 22.5, t["ink"], tracking=1.6, opacity=0.92)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="枳生 ZhiSheng — 看天气，也看见天空">
  <defs>
    <clipPath id="heroClip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="22"/></clipPath>
    <linearGradient id="skyBg" x1="0%" y1="15%" x2="100%" y2="85%">{sky_stops}</linearGradient>
    <radialGradient id="dawnGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['gold_hi']}" stop-opacity="{'0.30' if is_dark else '0.54'}"/>
      <stop offset="60%" stop-color="{t['gold']}" stop-opacity="{'0.09' if is_dark else '0.20'}"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="moonGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#8ec9c2" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#4e8ab8" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#081326" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sunGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffe7bd" stop-opacity="0.76"/>
      <stop offset="55%" stop-color="#f2c484" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#c3dced" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="moonAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#f6d8ae" stop-opacity="0.36"/>
      <stop offset="100%" stop-color="#f6d8ae" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="moonFace" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fff6e2"/>
      <stop offset="100%" stop-color="#e4b374"/>
    </linearGradient>
    <radialGradient id="sunAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#f5be6b" stop-opacity="0.46"/>
      <stop offset="65%" stop-color="#f5be6b" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#f5be6b" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sunCore" cx="38%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#fff6dc"/>
      <stop offset="55%" stop-color="#f5be62"/>
      <stop offset="100%" stop-color="#d98934"/>
    </radialGradient>
    <linearGradient id="cloudGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.94"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.14"/>
    </linearGradient>
    <linearGradient id="meteorGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fff6e0" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#8ec9c2" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="arcGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0.14"/>
      <stop offset="35%" stop-color="{t['teal']}" stop-opacity="0.36"/>
      <stop offset="72%" stop-color="{t['gold']}" stop-opacity="0.46"/>
      <stop offset="100%" stop-color="{t['sky']}" stop-opacity="0.16"/>
    </linearGradient>
    <linearGradient id="topRule" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['hair']}" stop-opacity="0.02"/>
      <stop offset="18%" stop-color="{t['hair']}" stop-opacity="0.24"/>
      <stop offset="82%" stop-color="{t['hair']}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{t['hair']}" stop-opacity="0.02"/>
    </linearGradient>
  </defs>

  <style>
    .s1 {{ animation: tw 4.2s ease-in-out infinite; }}
    .s2 {{ animation: tw 5.6s ease-in-out 1.2s infinite; }}
    .s3 {{ animation: tw 3.8s ease-in-out 2.1s infinite; }}
    .s4 {{ animation: tw 6.2s ease-in-out 0.6s infinite; }}
    @keyframes tw {{ 0%,100% {{ opacity: .28; }} 50% {{ opacity: .96; }} }}
    .halo {{ animation: pulse 6.5s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes pulse {{ 0%,100% {{ opacity: .74; transform: scale(.94); }} 50% {{ opacity: 1; transform: scale(1.07); }} }}
    .astrolabe {{ animation: spin 75s linear infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    .meteor {{ opacity: 0; animation: shoot 10.5s ease-out 2.5s infinite; }}
    @keyframes shoot {{
      0%, 78% {{ opacity: 0; transform: translate(55px, -26px); }}
      82% {{ opacity: .95; }}
      90% {{ opacity: 0; transform: translate(-110px, 52px); }}
      100% {{ opacity: 0; transform: translate(-110px, 52px); }}
    }}
    .cloudA {{ animation: driftA 28s ease-in-out infinite; }}
    .cloudB {{ animation: driftB 36s ease-in-out infinite; }}
    @keyframes driftA {{ 0%,100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(24px); }} }}
    @keyframes driftB {{ 0%,100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(-20px); }} }}
    .ridge {{ animation: breathe 13s ease-in-out infinite; }}
    @keyframes breathe {{ 0%,100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(2.5px); }} }}
    .liveDot {{ animation: livePulse 2.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes livePulse {{ 0%,100% {{ opacity: .55; transform: scale(.9); }} 50% {{ opacity: 1; transform: scale(1.22); }} }}
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    .num  {{ font-family: {FONT_NUM}; }}
  </style>

  <g clip-path="url(#heroClip)">
    <rect width="{w}" height="{h}" fill="url(#skyBg)"/>
    {dawn_bloom}
    {zenith_bloom}

    <!-- Subtle Horizon Mountain Silhouettes -->
    <g class="ridge">
      <path d="M 0 334 Q 120 282 260 306 T 530 290 T 770 300 T 900 274 L 900 396 L 0 396 Z" fill="{ridge_colors[0]}" opacity="{ridge_ops[0]}"/>
      <path d="M 0 352 Q 180 312 350 330 T 680 314 T 900 330 L 900 396 L 0 396 Z" fill="{ridge_colors[1]}" opacity="{ridge_ops[1]}"/>
      <path d="M 0 368 Q 240 344 480 360 T 900 348 L 900 396 L 0 396 Z" fill="{ridge_colors[2]}" opacity="{ridge_ops[2]}"/>
    </g>

    <!-- Celestial Meridian Arc (cleanly clear of title!) -->
    <path d="M 40 105 Q 470 28 866 150" fill="none" stroke="url(#arcGrad)" stroke-width="1.15" stroke-dasharray="3 5"/>
    <text x="100" y="81" text-anchor="middle" fill="{t['muted']}" font-size="9.5" class="mono" opacity="0.86">06:00 晨曦</text>
    <text x="486" y="60" text-anchor="middle" fill="{t['muted']}" font-size="9.5" class="mono" opacity="0.86">14:00 澄空</text>
    <text x="614" y="69" text-anchor="middle" fill="{t['muted']}" font-size="9.5" class="mono" opacity="0.86">18:30 霞光</text>
    <text x="822" y="162" text-anchor="middle" fill="{t['muted']}" font-size="9.5" class="mono" opacity="0.86">22:00 夜色</text>

    {atmosphere_svg}

    <!-- Top Optical Telemetry Header -->
    <text x="46" y="34" fill="{t['muted']}" font-size="10.5" letter-spacing="2.2" class="mono">ZHISHENG STUDIO  ·  INDIE CRAFT</text>
    <text x="854" y="34" text-anchor="end" fill="{t['muted']}" font-size="10.5" letter-spacing="1.6" class="mono">OBSERVATORY № 01  ·  ANDROID · iOS · AI</text>
    <line x1="46" y1="47" x2="854" y2="47" stroke="url(#topRule)" stroke-width="1"/>

    <!-- Editorial Title Block -->
    {title_paths}
    <line x1="214" y1="132" x2="214" y2="198" stroke="{t['gold']}" stroke-width="1.25" opacity="0.62"/>
    <text x="232" y="150" fill="{t['gold']}" font-size="12" font-weight="600" letter-spacing="4.2" class="mono">ZHISHENG</text>
    <text x="232" y="174" fill="{t['ink2']}" font-size="14.5" font-weight="500" class="sans">独立开发者 · 枳生天气作者</text>
    <text x="232" y="195" fill="{t['muted']}" font-size="11" letter-spacing="0.8" class="mono">FREE · OPEN SOURCE · ZERO ADS · NO SIGN-UP</text>

    <!-- Poetic Manifesto -->
    {tagline_paths}
    <text x="48" y="272" fill="{t['ink2']}" font-size="12.5" letter-spacing="0.3" opacity="0.86" class="sans">See the sky, not just the weather — building quiet, honest tools for everyday life.</text>

    <!-- Bottom Frosted Telemetry Dock -->
    <g transform="translate(44, 302)">
      <rect x="0" y="0" width="812" height="62" rx="15" fill="{t['dock_bg']}" fill-opacity="{t['dock_op']}" stroke="{t['pill_bd']}" stroke-opacity="{t['pill_bd_op']}" stroke-width="1"/>
      <line x1="16" y1="0.7" x2="796" y2="0.7" stroke="{t['rim_top']}" stroke-opacity="{t['rim_op']}" stroke-width="1"/>

      <circle cx="24" cy="22" r="3.6" fill="{t['live_dot']}" class="liveDot"/>
      <text x="36" y="25.5" fill="{t['muted']}" font-size="10" letter-spacing="1.4" class="mono">NOW BUILDING</text>
      <text x="20" y="47" fill="{t['ink']}" font-size="13.5" font-weight="500" class="sans">枳生天气 iOS 原生移植 <tspan fill="{t['teal']}" font-size="11.5" class="mono">· Swift</tspan></text>

      <line x1="340" y1="14" x2="340" y2="48" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1"/>

      <text x="364" y="24" fill="{t['muted']}" font-size="9.5" letter-spacing="1.3" class="mono">STARS EARNED</text>
      <text x="364" y="48" fill="{t['ink']}" font-size="19" font-weight="400" class="num"><tspan fill="{t['gold']}" font-size="14">★ </tspan>{m['total_stars']}</text>

      <line x1="494" y1="14" x2="494" y2="48" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1"/>

      <text x="518" y="24" fill="{t['muted']}" font-size="9.5" letter-spacing="1.3" class="mono">WEATHER RELEASE</text>
      <text x="518" y="47" fill="{t['ink']}" font-size="16" font-weight="500" class="mono"><tspan fill="{t['teal']}" font-size="13">☀ </tspan>{esc(m['weather_version'])}</text>

      <line x1="666" y1="14" x2="666" y2="48" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1"/>

      <text x="690" y="24" fill="{t['muted']}" font-size="9.5" letter-spacing="1.3" class="mono">CONTRIBUTIONS</text>
      <text x="690" y="48" fill="{t['ink']}" font-size="19" font-weight="400" class="num"><tspan fill="{t['teal']}" font-size="13">✦ </tspan>{m['contributions']}</text>
    </g>
  </g>

  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="22" fill="none" stroke="{t['border']}" stroke-opacity="{t['border_op']}" stroke-width="1.2"/>
  <path d="M 24 1.2 L {w-24} 1.2" stroke="{t['rim_top']}" stroke-opacity="{t['rim_op']}" stroke-width="1"/>
</svg>'''


# =============================================================================
# 2. NAVIGATION ACTION PILLS (212 x 46 each)
# =============================================================================
def build_nav_pill(t: dict, icon_svg: str, label: str, sub: str, accent_key: str) -> str:
    w, h = 212, 46
    accent = t[accent_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">
  <defs>
    <linearGradient id="pbg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_top']}"/>
      <stop offset="100%" stop-color="{t['card_mid']}"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="12" fill="url(#pbg)" stroke="{t['border']}" stroke-opacity="{t['border_op']}" stroke-width="1.15"/>
  <line x1="14" y1="1.2" x2="{w-14}" y2="1.2" stroke="{t['rim_top']}" stroke-opacity="{t['rim_op']}" stroke-width="1"/>
  <g transform="translate(14, 14)" stroke="{accent}" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
    {icon_svg}
  </g>
  <text x="40" y="21.5" fill="{t['ink']}" font-size="12" font-weight="600" font-family="{FONT_SANS}">{esc(label)}</text>
  <text x="40" y="36" fill="{t['muted']}" font-size="9.5" font-family="{FONT_MONO}">{esc(sub)}</text>
  <text x="{w-14}" y="27" text-anchor="end" fill="{accent}" font-size="12" font-family="{FONT_MONO}" opacity="0.82">↗</text>
</svg>'''


# =============================================================================
# 3. SECTION HAIRLINE DIVIDER (900 x 40) — dynamic line spacing!
# =============================================================================
def build_divider(t: dict, index: str, en_label: str, zh_label: str, half_span: int) -> str:
    w, h = 900, 40
    dot_l = 450 - half_span
    dot_r = 450 + half_span
    line_l_end = dot_l - 12
    line_r_start = dot_r + 12
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(zh_label)}">
  <defs>
    <linearGradient id="lineL" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['hair']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['hair']}" stop-opacity="0.34"/>
    </linearGradient>
    <linearGradient id="lineR" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['hair']}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t['hair']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <line x1="8" y1="22" x2="{line_l_end}" y2="22" stroke="url(#lineL)" stroke-width="1"/>
  <line x1="{line_r_start}" y1="22" x2="892" y2="22" stroke="url(#lineR)" stroke-width="1"/>
  <circle cx="{dot_l}" cy="22" r="2.1" fill="{t['gold']}" opacity="0.78"/>
  <circle cx="{dot_r}" cy="22" r="2.1" fill="{t['gold']}" opacity="0.78"/>
  <text x="450" y="25.8" text-anchor="middle" font-size="11" letter-spacing="1.8" font-family="{FONT_MONO}" fill="{t['muted']}">
    <tspan fill="{t['gold']}" font-weight="600">{esc(index)}</tspan>
    <tspan> · {esc(en_label)} · </tspan>
    <tspan font-family="{FONT_SANS}" letter-spacing="1.0" fill="{t['ink2']}" font-weight="500">{esc(zh_label)}</tspan>
  </text>
</svg>'''


# =============================================================================
# 4. FLAGSHIP SPOTLIGHT — ZHISHENG WEATHER (900 x 288)
# =============================================================================
def build_flagship(t: dict, m: dict, g: dict) -> str:
    is_dark = t["name"] == "dark"
    w, h = 900, 288
    title_paths = render_serif_text(g, "serif_600", "枳生天气", 40, 108, 40, t["ink"], tracking=3)

    chips = [
        ("多数据源实况对照", 40, 178, 134),
        ("短时分钟降水", 184, 178, 114),
        ("GLSL 动态天空", 308, 178, 122),
        ("穿搭与赶海潮汐", 40, 212, 124),
        ("台风与卫星云图", 174, 212, 124),
        ("iOS Swift 移植中", 308, 212, 136),
    ]
    chips_svg = []
    for label, cx, cy, cw in chips:
        is_ios = "iOS" in label
        stroke_col = t["gold"] if is_ios else t["pill_bd"]
        stroke_op = "0.48" if is_ios else t["pill_bd_op"]
        txt_col = t["gold"] if is_ios else t["ink2"]
        chips_svg.append(
            f'<rect x="{cx}" y="{cy}" width="{cw}" height="26" rx="13" fill="{t["pill_bg"]}" fill-opacity="{t["pill_bg_op"]}" stroke="{stroke_col}" stroke-opacity="{stroke_op}" stroke-width="1"/>'
            f'<text x="{cx + cw/2:.1f}" y="{cy + 16.8}" text-anchor="middle" fill="{txt_col}" font-size="11.5" font-weight="500" font-family="{FONT_SANS}">{esc(label)}</text>'
        )

    if is_dark:
        mini_sky_icon = f"""
        <g transform="translate(150, 68)">
          <circle cx="0" cy="0" r="22" fill="{t['gold']}" opacity="0.16" class="pulse"/>
          <path d="M 4 -12 A 13 13 0 1 0 12 9 A 10.5 10.5 0 1 1 4 -12 Z" fill="{t['gold_hi']}"/>
          <circle cx="-18" cy="-12" r="1.1" fill="#ffffff" opacity="0.7"/>
          <circle cx="17" cy="-10" r="0.9" fill="{t['teal']}" opacity="0.8"/>
        </g>
        """
        phone_time = "22:00 · 夜色"
    else:
        mini_sky_icon = f"""
        <g transform="translate(150, 68)">
          <circle cx="0" cy="0" r="24" fill="{t['gold_hi']}" opacity="0.28" class="pulse"/>
          <circle cx="0" cy="0" r="12" fill="url(#miniSun)"/>
          <g class="miniCloud">
            <path d="M -22 14 Q -22 6 -13 6 Q -9 -1 0 1 Q 9 1 11 8 Q 18 8 18 14 Z" fill="#ffffff" opacity="0.94"/>
          </g>
        </g>
        """
        phone_time = "14:00 · 澄空"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="枳生天气 ZhishengWeather — ★ {m['weather_stars']}">
  <defs>
    <clipPath id="flClip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="20"/></clipPath>
    <linearGradient id="flBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_top']}"/>
      <stop offset="58%" stop-color="{t['card_mid']}"/>
      <stop offset="100%" stop-color="{t['card_bot']}"/>
    </linearGradient>
    <radialGradient id="flAura" cx="76%" cy="46%" r="44%">
      <stop offset="0%" stop-color="{t['teal'] if is_dark else t['gold_hi']}" stop-opacity="{'0.20' if is_dark else '0.32'}"/>
      <stop offset="100%" stop-color="{t['card_mid']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="phoneBg" x1="0%" y1="0%" x2="20%" y2="100%">
      <stop offset="0%" stop-color="{t['phone_top']}"/>
      <stop offset="55%" stop-color="{t['phone_mid']}"/>
      <stop offset="100%" stop-color="{t['phone_bot']}"/>
    </linearGradient>
    <linearGradient id="curveFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0.01"/>
    </linearGradient>
    <radialGradient id="miniSun" cx="35%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#fff4d2"/>
      <stop offset="100%" stop-color="#e39c44"/>
    </radialGradient>
    <linearGradient id="progGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['teal']}"/>
      <stop offset="60%" stop-color="{t['gold']}"/>
      <stop offset="100%" stop-color="{t['gold_hi']}"/>
    </linearGradient>
    <filter id="cardShadow" x="-15%" y="-15%" width="130%" height="135%">
      <feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#040a14" flood-opacity="{t['shadow_op']}"/>
    </filter>
  </defs>

  <style>
    .pulse {{ animation: flPulse 5.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes flPulse {{ 0%,100% {{ opacity: .65; transform: scale(.92); }} 50% {{ opacity: 1; transform: scale(1.1); }} }}
    .miniCloud {{ animation: mcDrift 9s ease-in-out infinite; }}
    @keyframes mcDrift {{ 0%,100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(6px); }} }}
    .beacon {{ animation: bPulse 2.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes bPulse {{ 0%,100% {{ opacity: .6; transform: scale(.88); }} 50% {{ opacity: 1; transform: scale(1.25); }} }}
    .shimmer {{ animation: shim 3.4s ease-in-out infinite; }}
    @keyframes shim {{ 0%,100% {{ opacity: .65; }} 50% {{ opacity: 1; }} }}
  </style>

  <g clip-path="url(#flClip)">
    <rect width="{w}" height="{h}" fill="url(#flBg)"/>
    <rect width="{w}" height="{h}" fill="url(#flAura)"/>

    <circle cx="705" cy="144" r="148" fill="none" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1" stroke-dasharray="3 6"/>
    <circle cx="705" cy="144" r="198" fill="none" stroke="{t['hair']}" stroke-opacity="0.06" stroke-width="1"/>

    <!-- Top Eyebrow Row -->
    <text x="40" y="40" fill="{t['teal']}" font-size="10.5" font-weight="600" letter-spacing="1.8" font-family="{FONT_MONO}">01 / FLAGSHIP WORK  ·  OPEN SOURCE · MIT</text>
    <g transform="translate(362, 23)">
      <rect x="0" y="0" width="142" height="24" rx="12" fill="{t['pill_bg']}" fill-opacity="{t['pill_bg_op']}" stroke="{t['gold']}" stroke-opacity="0.42" stroke-width="1"/>
      <text x="71" y="15.5" text-anchor="middle" fill="{t['ink']}" font-size="11" font-family="{FONT_MONO}"><tspan fill="{t['gold']}">★ {m['weather_stars']}</tspan> · {esc(m['weather_version'])}</text>
    </g>

    <!-- Editorial Title -->
    {title_paths}
    <text x="224" y="102" fill="{t['muted']}" font-size="14" letter-spacing="0.8" font-family="{FONT_MONO}">Zhisheng Weather</text>

    <!-- Description -->
    <text x="40" y="138" fill="{t['ink2']}" font-size="13.5" font-family="{FONT_SANS}">没有广告，不用登录。打开就能看见天空、实况温度、分钟级降水与穿搭建议。</text>
    <text x="40" y="160" fill="{t['muted']}" font-size="12.5" font-family="{FONT_SANS}">数据源没给的数字就留空，每一项读数都可以追查来源；澄空与经典两套界面。</text>

    <!-- Capability Chips -->
    {"".join(chips_svg)}

    <!-- Bottom CTA (clean generous gap!) -->
    <text x="40" y="264" fill="{t['teal']}" font-size="12.5" font-weight="600" font-family="{FONT_SANS}">查看仓库与下载安装包</text>
    <text x="172" y="264" fill="{t['gold']}" font-size="13.5" font-family="{FONT_MONO}">→</text>
    <text x="504" y="264" text-anchor="end" fill="{t['muted']}" font-size="10.5" font-family="{FONT_MONO}">Android 8.0+ · {m['weather_forks']} Forks · MIT</text>

    <!-- Right Living Instrument Showcase -->
    <g transform="translate(534, 24)" filter="url(#cardShadow)">
      <rect x="0" y="0" width="210" height="226" rx="22" fill="url(#phoneBg)" stroke="{t['border']}" stroke-opacity="0.28" stroke-width="1.2"/>
      <line x1="22" y1="1" x2="188" y2="1" stroke="{t['rim_top']}" stroke-opacity="{t['rim_op']}" stroke-width="1"/>

      <text x="20" y="27" fill="{t['muted']}" font-size="9.5" letter-spacing="0.8" font-family="{FONT_MONO}">{phone_time}</text>
      <circle cx="188" cy="23" r="3" fill="{t['live_dot']}" opacity="0.85"/>

      <text x="18" y="88" fill="{t['ink']}" font-size="48" font-weight="300" font-family="{FONT_NUM}">19<tspan font-size="22" dy="-19" fill="{t['muted']}">°</tspan></text>
      <text x="20" y="109" fill="{t['ink2']}" font-size="11.5" font-family="{FONT_SANS}">晴 · 体感 17°</text>

      {mini_sky_icon}

      <rect x="14" y="124" width="182" height="66" rx="12" fill="{t['pill_bg']}" fill-opacity="{t['pill_bg_op']}" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1"/>
      <text x="24" y="139" fill="{t['muted']}" font-size="8.5" letter-spacing="0.8" font-family="{FONT_MONO}">24H FORECAST · 14° → 23°</text>
      <path d="M 24 176 C 48 174, 62 156, 86 152 C 110 148, 128 158, 152 166 C 166 170, 178 172, 186 170 L 186 184 L 24 184 Z" fill="url(#curveFill)"/>
      <path d="M 24 176 C 48 174, 62 156, 86 152 C 110 148, 128 158, 152 166 C 166 170, 178 172, 186 170" fill="none" stroke="{t['gold']}" stroke-width="1.8" stroke-linecap="round"/>
      <circle cx="86" cy="152" r="3.6" fill="{t['gold_hi']}" stroke="{t['phone_mid']}" stroke-width="1.4" class="beacon"/>

      <!-- Left-aligned footer safely clear of floating iOS card -->
      <text x="20" y="210" fill="{t['muted']}" font-size="9.5" letter-spacing="0.5" font-family="{FONT_SANS}">无广告 · 零追踪 · 开源</text>
    </g>

    <!-- Floating Companion iOS Port Card (zero overlap with text!) -->
    <g transform="translate(722, 168)" filter="url(#cardShadow)">
      <rect x="0" y="0" width="150" height="96" rx="16" fill="{t['subcard_bg']}" fill-opacity="{t['subcard_op']}" stroke="{t['gold']}" stroke-opacity="0.38" stroke-width="1.15"/>
      <line x1="16" y1="0.8" x2="134" y2="0.8" stroke="{t['rim_top']}" stroke-opacity="{t['rim_op']}" stroke-width="1"/>
      <circle cx="18" cy="21" r="3.2" fill="{t['gold']}" class="beacon"/>
      <text x="28" y="24.5" fill="{t['gold']}" font-size="9.5" font-weight="600" letter-spacing="1.0" font-family="{FONT_MONO}">iOS PORT</text>
      <text x="15" y="47" fill="{t['ink']}" font-size="13" font-weight="600" font-family="{FONT_SANS}">原生 Swift 移植中</text>
      <text x="15" y="65" fill="{t['muted']}" font-size="10" font-family="{FONT_SANS}">界面与数据口径同源</text>
      <rect x="15" y="76" width="120" height="5" rx="2.5" fill="{t['hair']}" fill-opacity="0.18"/>
      <rect x="15" y="76" width="82" height="5" rx="2.5" fill="url(#progGrad)" class="shimmer"/>
    </g>
  </g>

  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="20" fill="none" stroke="{t['border']}" stroke-opacity="{t['border_op']}" stroke-width="1.2"/>
  <path d="M 22 1.2 L {w-22} 1.2" stroke="{t['rim_top']}" stroke-opacity="{t['rim_op']}" stroke-width="1"/>
</svg>'''


# =============================================================================
# 5. THREE STUDIO WORKS BENTO CARDS (292 x 252 each)
# =============================================================================
def build_studio_card(
    t: dict,
    g: dict,
    index: str,
    badge: str,
    title_zh: str,
    handle: str,
    line1: str,
    line2: str,
    footer_meta: str,
    accent_key: str,
    art_svg: str,
    extra_css: str = "",
) -> str:
    w, h = 292, 252
    accent = t[accent_key]
    title_paths = render_serif_text(g, "serif_600", title_zh, 20, 166, 22, t["ink"], tracking=1.5)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title_zh)} · {esc(handle)}">
  <defs>
    <clipPath id="cClip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18"/></clipPath>
    <linearGradient id="cBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_top']}"/>
      <stop offset="100%" stop-color="{t['card_mid']}"/>
    </linearGradient>
    <linearGradient id="stBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['stage_top']}"/>
      <stop offset="100%" stop-color="{t['stage_bot']}"/>
    </linearGradient>
    <radialGradient id="stGlow" cx="50%" cy="55%" r="55%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    {extra_css}
  </style>

  <g clip-path="url(#cClip)">
    <rect width="{w}" height="{h}" fill="url(#cBg)"/>

    <g transform="translate(14, 14)">
      <rect x="0" y="0" width="264" height="96" rx="12" fill="url(#stBg)" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1"/>
      <rect x="0" y="0" width="264" height="96" rx="12" fill="url(#stGlow)"/>
      {art_svg}
    </g>

    <text x="20" y="132" fill="{accent}" font-size="9.5" font-weight="600" letter-spacing="1.2" font-family="{FONT_MONO}">{esc(index)}</text>
    <rect x="208" y="119" width="64" height="18" rx="9" fill="{t['pill_bg']}" fill-opacity="{t['pill_bg_op']}" stroke="{accent}" stroke-opacity="0.36" stroke-width="0.9"/>
    <text x="240" y="131.2" text-anchor="middle" fill="{t['ink2']}" font-size="9" font-family="{FONT_MONO}">{esc(badge)}</text>

    {title_paths}
    <text x="272" y="164" text-anchor="end" fill="{t['muted']}" font-size="9.5" font-family="{FONT_MONO}">{esc(handle)}</text>

    <text x="20" y="191" fill="{t['ink2']}" font-size="11.5" font-family="{FONT_SANS}">{esc(line1)}</text>
    <text x="20" y="210" fill="{t['muted']}" font-size="11" font-family="{FONT_SANS}">{esc(line2)}</text>

    <line x1="20" y1="224" x2="272" y2="224" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1"/>
    <text x="20" y="240" fill="{t['muted']}" font-size="9.5" font-family="{FONT_MONO}">{esc(footer_meta)}</text>
    <text x="272" y="240" text-anchor="end" fill="{accent}" font-size="12" font-family="{FONT_MONO}">→</text>
  </g>

  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="18" fill="none" stroke="{t['border']}" stroke-opacity="{t['border_op']}" stroke-width="1.15"/>
  <line x1="20" y1="1.1" x2="{w-20}" y2="1.1" stroke="{t['rim_top']}" stroke-opacity="{t['rim_op']}" stroke-width="1"/>
</svg>'''


def build_bookshelf_card(t: dict, m: dict, g: dict) -> str:
    art = f"""
    <rect x="34" y="75" width="196" height="5" rx="2.5" fill="{t['gold']}" opacity="0.48"/>
    <rect x="52" y="30" width="22" height="45" rx="3" fill="{t['sky']}" fill-opacity="0.34" stroke="{t['sky']}" stroke-width="1.1"/>
    <line x1="57" y1="38" x2="69" y2="38" stroke="{t['sky']}" stroke-width="1.2" opacity="0.8"/>
    <line x1="57" y1="66" x2="69" y2="66" stroke="{t['sky']}" stroke-width="1" opacity="0.6"/>
    <rect x="80" y="22" width="28" height="53" rx="3.5" fill="{t['teal']}" fill-opacity="0.30" stroke="{t['teal']}" stroke-width="1.3"/>
    <circle cx="94" cy="44" r="7" fill="none" stroke="{t['gold']}" stroke-width="1.4" stroke-dasharray="28 16" class="spinRing"/>
    <circle cx="94" cy="44" r="2.2" fill="{t['gold']}"/>
    <rect x="114" y="34" width="20" height="41" rx="3" fill="{t['gold']}" fill-opacity="0.28" stroke="{t['gold']}" stroke-width="1.1"/>
    <line x1="119" y1="44" x2="129" y2="44" stroke="{t['gold']}" stroke-width="1.1"/>
    <g transform="translate(148, 34) rotate(12 10 40)">
      <rect x="0" y="0" width="21" height="42" rx="3" fill="{t['coral']}" fill-opacity="0.28" stroke="{t['coral']}" stroke-width="1.1"/>
      <line x1="5" y1="10" x2="16" y2="10" stroke="{t['coral']}" stroke-width="1.1"/>
    </g>
    <rect x="182" y="24" width="52" height="42" rx="6" fill="{t['pill_bg']}" fill-opacity="{t['pill_bg_op']}" stroke="{t['hair']}" stroke-opacity="0.28" stroke-width="1"/>
    <line x1="190" y1="35" x2="222" y2="35" stroke="{t['teal']}" stroke-width="2" stroke-linecap="round"/>
    <line x1="190" y1="45" x2="216" y2="45" stroke="{t['muted']}" stroke-width="1.4" stroke-linecap="round" opacity="0.7"/>
    <line x1="190" y1="54" x2="225" y2="54" stroke="{t['muted']}" stroke-width="1.4" stroke-linecap="round" opacity="0.5"/>
    """
    css = ".spinRing { animation: sp 4.6s linear infinite; transform-box: fill-box; transform-origin: center; } @keyframes sp { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }"
    return build_studio_card(
        t, g,
        index="02 · DSH PLUGIN",
        badge=m["bookshelf_version"],
        title_zh="项目书架",
        handle="bookshelf",
        line1="把工作区装帧成书，把会话收进章节。",
        line2="封面认项目，转圈看进度，一键回原版。",
        footer_meta="TypeScript · CSS · MIT",
        accent_key="teal",
        art_svg=art,
        extra_css=css,
    )


def build_yeyi_card(t: dict, m: dict, g: dict) -> str:
    ya_glyph = render_serif_text(g, "serif_600", "雅", 196, 56, 22, t["gold"], align="center")
    art = f"""
    <path d="M 95 48 Q 132 18 169 48" fill="none" stroke="{t['gold']}" stroke-width="1.2" stroke-dasharray="3 4" opacity="0.72"/>
    <path d="M 95 48 Q 132 78 169 48" fill="none" stroke="{t['sky']}" stroke-width="1.1" stroke-dasharray="3 4" opacity="0.52"/>
    <circle cx="132" cy="33" r="3.2" fill="{t['gold']}" class="pulseDot"/>
    <rect x="42" y="26" width="52" height="44" rx="10" fill="{t['pill_bg']}" fill-opacity="{t['pill_bg_op']}" stroke="{t['sky']}" stroke-opacity="0.5" stroke-width="1.15"/>
    <text x="68" y="54" text-anchor="middle" fill="{t['ink']}" font-size="18" font-weight="500" font-family="{FONT_MONO}">En</text>
    <rect x="170" y="26" width="52" height="44" rx="10" fill="{t['gold']}" fill-opacity="0.16" stroke="{t['gold']}" stroke-opacity="0.58" stroke-width="1.15"/>
    {ya_glyph}
    <text x="132" y="52" text-anchor="middle" fill="{t['muted']}" font-size="9" letter-spacing="2" font-family="{FONT_SANS}">信·达·雅</text>
    """
    css = ".pulseDot { animation: pd 3s ease-in-out infinite; transform-box: fill-box; transform-origin: center; } @keyframes pd { 0%,100% { opacity: .45; transform: scale(.85); } 50% { opacity: 1; transform: scale(1.25); } }"
    return build_studio_card(
        t, g,
        index="03 · CHROME MV3",
        badge=m["yeyi_version"],
        title_zh="雅译",
        handle="yeyi-translator",
        line1="零依赖 AI 网页翻译插件，自带 Key 掌控。",
        line2="沉浸式双语对照，支持「信达雅」译风。",
        footer_meta="JavaScript · Zero Deps · GPL-3.0",
        accent_key="gold",
        art_svg=art,
        extra_css=css,
    )


def build_tag_card(t: dict, m: dict, g: dict) -> str:
    rings = "".join(
        f'<rect x="{44 + i*22}" y="14" width="6" height="11" rx="3" fill="{t["muted"]}" opacity="0.65"/>'
        for i in range(8)
    )
    bars = [
        (56, 12, "b1"), (64, 24, "b2"), (72, 32, "b3"), (80, 18, "b1"),
        (88, 36, "b2"), (96, 26, "b3"), (104, 16, "b1"), (112, 22, "b2"),
    ]
    wave = "".join(
        f'<rect x="{bx}" y="{52 - bh/2:.1f}" width="4" height="{bh}" rx="2" fill="{t["coral"]}" class="{cls}"/>'
        for bx, bh, cls in bars
    )
    art = f"""
    <rect x="34" y="19" width="196" height="66" rx="10" fill="{t['pill_bg']}" fill-opacity="{t['pill_bg_op']}" stroke="{t['coral']}" stroke-opacity="0.34" stroke-width="1.1"/>
    {rings}
    {wave}
    <path d="M 126 52 L 140 52 M 136 48 L 140 52 L 136 56" fill="none" stroke="{t['muted']}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.75"/>
    <rect x="150" y="34" width="8" height="8" rx="2" fill="{t['teal']}" fill-opacity="0.3" stroke="{t['teal']}" stroke-width="1"/>
    <path d="M 152 38 L 153.6 39.8 L 156.5 36.2" fill="none" stroke="{t['teal']}" stroke-width="1.2" stroke-linecap="round"/>
    <line x1="164" y1="38" x2="214" y2="38" stroke="{t['ink2']}" stroke-width="1.8" stroke-linecap="round" opacity="0.82"/>
    <rect x="150" y="49" width="8" height="8" rx="2" fill="{t['gold']}" fill-opacity="0.25" stroke="{t['gold']}" stroke-width="1"/>
    <line x1="164" y1="53" x2="206" y2="53" stroke="{t['ink2']}" stroke-width="1.8" stroke-linecap="round" opacity="0.65"/>
    <rect x="150" y="64" width="8" height="8" rx="2" fill="none" stroke="{t['muted']}" stroke-width="1" opacity="0.7"/>
    <line x1="164" y1="68" x2="196" y2="68" stroke="{t['muted']}" stroke-width="1.6" stroke-linecap="round" opacity="0.55"/>
    """
    css = """
    .b1 { animation: wv 1.9s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
    .b2 { animation: wv 2.3s ease-in-out 0.4s infinite; transform-box: fill-box; transform-origin: center; }
    .b3 { animation: wv 1.7s ease-in-out 0.8s infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes wv { 0%,100% { transform: scaleY(.58); opacity: .68; } 50% { transform: scaleY(1.12); opacity: 1; } }
    """
    return build_studio_card(
        t, g,
        index="04 · WINDOWS AI",
        badge="OPUS",
        title_zh="枳生桌签",
        handle="ZhishengTag",
        line1="Windows 环装便签工作台，支持自选模型。",
        line2="连续分段录音、流式摘要与可追溯待办。",
        footer_meta="Opus 24k · Streaming · Local-first",
        accent_key="coral",
        art_svg=art,
        extra_css=css,
    )


# =============================================================================
# 6. OBSERVATORY TELEMETRY DASHBOARD (900 x 276)
# =============================================================================
def build_telemetry(t: dict, m: dict) -> str:
    w, h = 900, 276
    weekly = m["weekly"]
    if len(weekly) > 20:
        weekly = weekly[-20:]
    vals = [v for _, v in weekly]
    dates = [d for d, _ in weekly]
    peak_val = max(vals) if vals else 1
    peak_idx = vals.index(peak_val) if vals else 0

    cx0, cx1 = 294.0, 582.0
    cy_top, cy_bot = 82.0, 204.0
    n = max(1, len(vals))
    pts = []
    for i, v in enumerate(vals):
        px = cx0 + (cx1 - cx0) * (i / max(1, n - 1))
        ratio = math.pow(v / peak_val, 0.72) if peak_val > 0 and v > 0 else 0.0
        py = cy_bot - ratio * (cy_bot - cy_top)
        pts.append((px, py))

    spline_d = smooth_spline_path(pts)
    area_d = f"{spline_d} L {cx1:.2f} {cy_bot:.2f} L {cx0:.2f} {cy_bot:.2f} Z"
    peak_x, peak_y = pts[peak_idx]
    last_x, last_y = pts[-1]

    month_names = {"01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr", "05": "May", "06": "Jun",
                   "07": "Jul", "08": "Aug", "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec"}
    seen_months = set()
    x_ticks_svg = []
    for idx, dt_str in enumerate(dates):
        ym = dt_str[:7]
        if ym not in seen_months:
            seen_months.add(ym)
            tx = cx0 + (cx1 - cx0) * (idx / max(1, n - 1))
            if cx0 - 2 <= tx <= cx1 - 12:
                mon = month_names.get(dt_str[5:7], dt_str[5:7])
                x_ticks_svg.append(
                    f'<text x="{tx:.1f}" y="224" fill="{t["muted"]}" font-size="9.5" font-family="{FONT_MONO}">{mon}</text>'
                )

    spec_items = [
        ("Kotlin & Compose", "Android · GLSL 天空着色", 0.44, t["teal"]),
        ("Swift & SwiftUI", "iOS 原生移植进行中", 0.20, t["gold"]),
        ("JS & TypeScript", "Chrome MV3 · 插件 · 桌面", 0.24, t["sky"]),
        ("Editorial UI", "双主题 · 动效 · 字体排版", 0.12, t["coral"]),
    ]
    bar_x = 626.0
    bar_w = 246.0
    gap = 4.0
    usable_w = bar_w - gap * (len(spec_items) - 1)
    bar_rects = []
    cur_bx = bar_x
    for _, _, frac, col in spec_items:
        sw = usable_w * frac
        bar_rects.append(f'<rect x="{cur_bx:.1f}" y="70" width="{sw:.1f}" height="8" rx="4" fill="{col}" opacity="0.92"/>')
        cur_bx += sw + gap

    legend_rows = []
    for i, (name, desc, frac, col) in enumerate(spec_items):
        ry = 108 + i * 38
        legend_rows.append(
            f'<circle cx="632" cy="{ry - 4}" r="3.8" fill="{col}"/>'
            f'<text x="644" y="{ry}" fill="{t["ink"]}" font-size="12" font-weight="600" font-family="{FONT_SANS}">{esc(name)}</text>'
            f'<text x="872" y="{ry}" text-anchor="end" fill="{t["muted"]}" font-size="10" font-family="{FONT_MONO}">{int(round(frac*100))}%</text>'
            f'<text x="644" y="{ry + 16}" fill="{t["muted"]}" font-size="10.5" font-family="{FONT_SANS}">{esc(desc)}</text>'
        )

    anno_x = min(max(peak_x, 336), 542)
    anno_y = max(peak_y - 12, 66)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Observatory Telemetry · {m['total_stars']} Stars · {m['contributions']} Contributions">
  <defs>
    <clipPath id="tmClip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="20"/></clipPath>
    <linearGradient id="tmBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_top']}"/>
      <stop offset="50%" stop-color="{t['card_mid']}"/>
      <stop offset="100%" stop-color="{t['card_bot']}"/>
    </linearGradient>
    <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['teal']}" stop-opacity="0.34"/>
      <stop offset="65%" stop-color="{t['sky']}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{t['sky']}" stop-opacity="0.01"/>
    </linearGradient>
    <linearGradient id="lineGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['sky']}"/>
      <stop offset="65%" stop-color="{t['teal']}"/>
      <stop offset="100%" stop-color="{t['gold']}"/>
    </linearGradient>
  </defs>

  <style>
    .tmDot {{ animation: tdPulse 2.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes tdPulse {{ 0%,100% {{ opacity: .55; transform: scale(.88); }} 50% {{ opacity: 1; transform: scale(1.28); }} }}
  </style>

  <g clip-path="url(#tmClip)">
    <rect width="{w}" height="{h}" fill="url(#tmBg)"/>
    <line x1="268" y1="26" x2="268" y2="250" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1"/>
    <line x1="604" y1="26" x2="604" y2="250" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1"/>

    <!-- CHAMBER 1 -->
    <text x="30" y="42" fill="{t['teal']}" font-size="10" font-weight="600" letter-spacing="1.6" font-family="{FONT_MONO}">STUDIO METRICS</text>
    <text x="244" y="42" text-anchor="end" fill="{t['muted']}" font-size="10" font-family="{FONT_SANS}">观星计数</text>

    <g transform="translate(30, 68)">
      <text x="0" y="32" fill="{t['ink']}" font-size="34" font-weight="300" font-family="{FONT_NUM}">{m['total_stars']}</text>
      <text x="0" y="50" fill="{t['muted']}" font-size="10.5" font-family="{FONT_SANS}">累计获星 · Stars</text>

      <text x="116" y="32" fill="{t['ink']}" font-size="34" font-weight="300" font-family="{FONT_NUM}">{m['contributions']}</text>
      <text x="116" y="50" fill="{t['muted']}" font-size="10.5" font-family="{FONT_SANS}">年度提交 · Commits</text>

      <line x1="0" y1="70" x2="212" y2="70" stroke="{t['hair']}" stroke-opacity="{t['hair_op']}" stroke-width="1"/>

      <text x="0" y="114" fill="{t['ink']}" font-size="32" font-weight="300" font-family="{FONT_NUM}">{m['max_day']}</text>
      <text x="0" y="132" fill="{t['muted']}" font-size="10.5" font-family="{FONT_SANS}">单日峰值 · Peak Day</text>

      <text x="116" y="114" fill="{t['ink']}" font-size="32" font-weight="300" font-family="{FONT_NUM}">{m['public_works']}</text>
      <text x="116" y="132" fill="{t['muted']}" font-size="10.5" font-family="{FONT_SANS}">开源作品 · Works</text>
    </g>

    <circle cx="34" cy="244" r="3" fill="{t['live_dot']}" class="tmDot"/>
    <text x="44" y="247.5" fill="{t['muted']}" font-size="9.5" font-family="{FONT_MONO}">Auto-synced · {esc(m['synced_date'])} CST</text>

    <!-- CHAMBER 2 -->
    <text x="292" y="42" fill="{t['teal']}" font-size="10" font-weight="600" letter-spacing="1.6" font-family="{FONT_MONO}">ACTIVITY BAROMETER</text>
    <text x="582" y="42" text-anchor="end" fill="{t['gold']}" font-size="10" font-family="{FONT_MONO}">Peak {peak_val} / wk</text>

    <line x1="292" y1="88" x2="582" y2="88" stroke="{t['hair']}" stroke-opacity="0.11" stroke-dasharray="3 4"/>
    <line x1="292" y1="127" x2="582" y2="127" stroke="{t['hair']}" stroke-opacity="0.11" stroke-dasharray="3 4"/>
    <line x1="292" y1="166" x2="582" y2="166" stroke="{t['hair']}" stroke-opacity="0.11" stroke-dasharray="3 4"/>
    <line x1="292" y1="204" x2="582" y2="204" stroke="{t['hair']}" stroke-opacity="0.22"/>

    <path d="{area_d}" fill="url(#areaGrad)"/>
    <path d="{spline_d}" fill="none" stroke="url(#lineGrad)" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>

    <line x1="{peak_x:.1f}" y1="{peak_y:.1f}" x2="{peak_x:.1f}" y2="{cy_bot:.1f}" stroke="{t['gold']}" stroke-opacity="0.30" stroke-dasharray="2 3"/>
    <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="3.8" fill="{t['gold']}" stroke="{t['card_mid']}" stroke-width="1.5"/>
    <text x="{anno_x:.1f}" y="{anno_y:.1f}" text-anchor="middle" fill="{t['gold']}" font-size="9.5" font-weight="600" font-family="{FONT_MONO}">{peak_val}</text>

    <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="7" fill="{t['teal']}" opacity="0.24" class="tmDot"/>
    <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3.4" fill="{t['teal']}" stroke="{t['card_mid']}" stroke-width="1.3"/>

    {"".join(x_ticks_svg)}
    <text x="292" y="247.5" fill="{t['muted']}" font-size="9.5" font-family="{FONT_SANS}">活跃节律 · 近 {len(vals)} 周提交走势（含全部仓库）</text>

    <!-- CHAMBER 3 -->
    <text x="626" y="42" fill="{t['teal']}" font-size="10" font-weight="600" letter-spacing="1.6" font-family="{FONT_MONO}">CRAFT SPECTRUM</text>
    <text x="872" y="42" text-anchor="end" fill="{t['muted']}" font-size="10" font-family="{FONT_SANS}">技术光谱</text>

    {"".join(bar_rects)}
    {"".join(legend_rows)}
  </g>

  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="20" fill="none" stroke="{t['border']}" stroke-opacity="{t['border_op']}" stroke-width="1.2"/>
  <path d="M 22 1.2 L {w-22} 1.2" stroke="{t['rim_top']}" stroke-opacity="{t['rim_op']}" stroke-width="1"/>
</svg>'''


# =============================================================================
# 7. POETIC HORIZON FOOTER (900 x 144)
# =============================================================================
def build_footer(t: dict, g: dict) -> str:
    is_dark = t["name"] == "dark"
    w, h = 900, 144
    quote_paths = render_serif_text(
        g, "serif_480", "愿你打开手机时，看见的是一片干净的天空。", 450, 56, 19.5, t["ink"], tracking=1.6, align="center", opacity=0.92
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="愿你打开手机时，看见的是一片干净的天空。">
  <defs>
    <clipPath id="ftClip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="20"/></clipPath>
    <linearGradient id="ftBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['card_top']}"/>
      <stop offset="100%" stop-color="{t['card_bot']}"/>
    </linearGradient>
    <radialGradient id="horGlow" cx="50%" cy="118%" r="64%">
      <stop offset="0%" stop-color="{t['gold_hi']}" stop-opacity="{'0.22' if is_dark else '0.44'}"/>
      <stop offset="55%" stop-color="{t['teal']}" stop-opacity="{'0.10' if is_dark else '0.14'}"/>
      <stop offset="100%" stop-color="{t['card_bot']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="horArc" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['gold']}" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#ftClip)">
    <rect width="{w}" height="{h}" fill="url(#ftBg)"/>
    <rect width="{w}" height="{h}" fill="url(#horGlow)"/>

    <!-- Rising Celestial Horizon Arc cleanly between subtitle and colophon -->
    <path d="M 110 120 Q 450 92 790 120" fill="none" stroke="url(#horArc)" stroke-width="1.15"/>
    <circle cx="450" cy="106" r="2.2" fill="{t['gold']}" opacity="0.85"/>

    {quote_paths}
    <text x="450" y="84" text-anchor="middle" fill="{t['ink2']}" font-size="12" font-family="{FONT_SANS}">有问题、想法或发现 Bug，直接在对应仓库开 Issue 就行 —— 每一条都会认真看。</text>
    <text x="450" y="128" text-anchor="middle" fill="{t['muted']}" font-size="9.5" letter-spacing="2.0" font-family="{FONT_MONO}">ZHISHENG STUDIO  ·  ZHISHENGWEATHER.SITE  ·  OPEN SOURCE WITH CARE</text>
  </g>

  <rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="20" fill="none" stroke="{t['border']}" stroke-opacity="{t['border_op']}" stroke-width="1.15"/>
  <path d="M 22 1.2 L {w-22} 1.2" stroke="{t['rim_top']}" stroke-opacity="{t['rim_op']}" stroke-width="1"/>
</svg>'''


def write_svg(filename: str, content: str) -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / filename).write_text(content, encoding="utf-8")


def main() -> None:
    glyphs = load_glyphs()
    metrics = fetch_metrics()
    print(f"Metrics synced: stars={metrics['total_stars']}, weather={metrics['weather_stars']} ({metrics['weather_version']}), contribs={metrics['contributions']}, peak_day={metrics['max_day']}")

    nav_defs = [
        (
            "nav-site",
            '<circle cx="9" cy="9" r="7"/><ellipse cx="9" cy="9" rx="3.2" ry="7"/><line x1="2" y1="9" x2="16" y2="9"/>',
            "官网下载",
            "zhishengweather.site",
            "teal",
        ),
        (
            "nav-weather",
            '<polygon points="9,1.8 11.2,6.4 16.2,7.1 12.6,10.6 13.5,15.6 9,13.2 4.5,15.6 5.4,10.6 1.8,7.1 6.8,6.4"/>',
            "枳生天气仓库",
            f"★ {metrics['weather_stars']} · Kotlin / Swift",
            "gold",
        ),
        (
            "nav-release",
            '<path d="M 9 2.5 L 9 12.5 M 5.5 9.2 L 9 12.8 L 12.5 9.2"/><path d="M 3 15.2 L 15 15.2"/>',
            "最新发行版",
            f"{metrics['weather_version']} · APK / Notes",
            "sky",
        ),
        (
            "nav-issue",
            '<path d="M 3 4.2 A 1.5 1.5 0 0 1 4.5 2.7 L 13.5 2.7 A 1.5 1.5 0 0 1 15 4.2 L 15 10.8 A 1.5 1.5 0 0 1 13.5 12.3 L 7.5 12.3 L 4.2 15.3 L 4.2 12.3 L 4.5 12.3 A 1.5 1.5 0 0 1 3 10.8 Z"/>',
            "提 Issue 交流",
            "Bug · Ideas · Welcome",
            "coral",
        ),
    ]

    for theme_name, theme in THEMES.items():
        write_svg(f"hero-{theme_name}.svg", build_hero(theme, metrics, glyphs))
        for slug, icon, label, sub, acc in nav_defs:
            write_svg(f"{slug}-{theme_name}.svg", build_nav_pill(theme, icon, label, sub, acc))
        write_svg(f"flagship-{theme_name}.svg", build_flagship(theme, metrics, glyphs))
        write_svg(f"div-works-{theme_name}.svg", build_divider(theme, "02", "STUDIO WORKS", "独立作品陈列", 156))
        write_svg(f"div-telemetry-{theme_name}.svg", build_divider(theme, "03", "OBSERVATORY TELEMETRY", "观星台数据与技术光谱", 232))
        write_svg(f"div-orbit-{theme_name}.svg", build_divider(theme, "04", "CONTRIBUTION ORBIT", "星轨贡献足迹", 184))
        write_svg(f"card-bookshelf-{theme_name}.svg", build_bookshelf_card(theme, metrics, glyphs))
        write_svg(f"card-yeyi-{theme_name}.svg", build_yeyi_card(theme, metrics, glyphs))
        write_svg(f"card-tag-{theme_name}.svg", build_tag_card(theme, metrics, glyphs))
        write_svg(f"telemetry-{theme_name}.svg", build_telemetry(theme, metrics))
        write_svg(f"footer-{theme_name}.svg", build_footer(theme, glyphs))

    print(f"Generated {len(list(ASSETS_DIR.glob('*.svg')))} SVG assets in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
