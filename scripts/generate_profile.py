#!/usr/bin/env python3
"""Build the profile illustrations with the standard library. No fonts or image tools needed."""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import math
import os
import random
import re
import urllib.request
import xml.etree.ElementTree as ET
from functools import cache
from pathlib import Path

import cinematics
import descent
import ground

USER = "zhishengplus"
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ART = ROOT / "scripts" / "art"
GLYPHS = json.loads((ROOT / "scripts" / "glyphs.json").read_text(encoding="utf-8"))
WEEKS = 20


def read_url(url: str) -> str:
    headers = {"User-Agent": "zhishengplus-profile", "Accept-Language": "en-US"}
    if url.startswith("https://api.github.com/"):
        token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
        if token:
            headers["Authorization"] = "Bearer " + token
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return r.read().decode("utf-8")


def contribution_days(page: str) -> list[tuple[dt.date, int]]:
    """Read the public calendar in date order. Do not replace real data with sample values."""
    tips = dict(re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', page))
    days = {}
    for tag in re.findall(r'<td\b[^>]*\bdata-date="[^"]+"[^>]*>', page):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        tip = tips.get(attrs.get("id"), "").strip()
        count = re.match(r"(No|[\d,]+) contributions?\b", tip)
        if not count:
            raise ValueError("Contribution day has no count")
        n = count[1].replace(",", "")
        days[dt.date.fromisoformat(attrs["data-date"])] = 0 if n == "No" else int(n)
    if len(days) < 365 or (max(days) - min(days)).days != len(days) - 1:
        raise ValueError("Incomplete contribution calendar")
    return sorted(days.items())


def metrics(repos: list, release: dict, calendar: str) -> dict:
    originals = [r for r in repos if not r["fork"] and not r["private"]]
    app = next(r for r in originals if r["name"] == "ZhishengWeather")
    days = contribution_days(calendar)
    counts = [value for _, value in days]
    tail = counts[-7 * WEEKS:]
    weekly = [sum(tail[i:i+7]) for i in range(0, len(tail), 7)]
    heading = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", calendar)
    return {
        "stars": sum(r["stargazers_count"] for r in originals),
        "app_stars": app["stargazers_count"],
        "forks": app["forks_count"],
        "version": release["tag_name"],
        "contributions": int(heading[1].replace(",", "")) if heading else sum(counts),
        "active": sum(n > 0 for n in counts),
        "peak": max(counts),
        "weekly": weekly,
        "start": days[-len(tail)][0].isoformat(),
        "end": days[-1][0].isoformat(),
    }


def fetch_metrics() -> dict:
    repos = []
    for page in range(1, 100):
        url = f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&page={page}"
        batch = json.loads(read_url(url))
        repos.extend(batch)
        if len(batch) < 100:
            break
    release = json.loads(read_url(f"https://api.github.com/repos/{USER}/ZhishengWeather/releases/latest"))
    return metrics(repos, release, read_url(f"https://github.com/users/{USER}/contributions"))


WHITE = "#f6f9ff"
FOG = "#c1d0e2"
ORANGE = "#ff692c"
ICE = "#90dbff"


def esc(s):
    return html.escape(str(s), quote=True)


@cache
def uri(name):
    return "data:image/webp;base64," + base64.b64encode((ART / (name + ".webp")).read_bytes()).decode()


def picture(name, x, y, w, h):
    return (f'<image href="{uri(name)}" x="{x}" y="{y}" width="{w}" height="{h}" '
            'preserveAspectRatio="none"/>')


def title(s, x, y, size, color, track=0, centered=False, face_name="bold"):
    """Outlined Noto Sans SC lettering, with no client font dependency."""
    face = GLYPHS[face_name]
    scale = size / face["upm"]
    glyphs = [face["glyphs"][c] for c in s]
    if centered:
        x -= (sum(g["w"] * scale for g in glyphs) + (len(s)-1)*track)/2
    paths = []
    for glyph in glyphs:
        paths.append(f'<path transform="translate({x:.2f} {y}) scale({scale:.6f} {-scale:.6f})" d="{glyph["d"]}"/>')
        x += glyph["w"] * scale + track
    return f'<g fill="{color}" aria-label="{esc(s)}">{"".join(paths)}</g>'


def text(s, x, y, size, color, *, family="sans", weight=400, track=0, anchor="start"):
    return (f'<text x="{x}" y="{y}" class="{family}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{track}" text-anchor="{anchor}" fill="{color}">{esc(s)}</text>')


def linear(name, colors, x2="0%", y2="100%"):
    stops = "".join(f'<stop offset="{i/(len(colors)-1):.2f}" stop-color="{c}"/>' for i,c in enumerate(colors))
    return f'<linearGradient id="{name}" x2="{x2}" y2="{y2}">{stops}</linearGradient>'


def svg(label, w, h, body, *, defs="", css=""):
    return f"""<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
<title>{esc(label)}</title>
<defs>{defs}</defs>
<style>
.sans {{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Noto Sans SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}}
.mono {{font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace}}
.small {{display:none}}
@media (max-width:560px) {{.wide {{display:none}} .small {{display:inline}}}}
{css}
#still:target * {{animation:none!important}}
#still:target .trail {{opacity:0}}
@media (prefers-reduced-motion:reduce) {{* {{animation:none!important}} .trail {{opacity:0}}}}
</style>
{body}
</svg>
"""


def flare(x, y, r, color, delay=0):
    return f"""<g transform="translate({x} {y}) scale({r})" fill="{color}">
<path class="glint" style="animation-delay:-{delay}s" d="M0-1Q.06-.07 .8 0Q.06.07 0 1Q-.06.07-.8 0Q-.06-.07 0-1"/></g>"""


MOTION = """
.glint{animation:star 4s ease-in-out infinite}
@keyframes star{0%,100%{opacity:.2;transform:scale(.5)}50%{opacity:1;transform:scale(1)}}
.spin{animation:spin 30s linear infinite}
.satellite{offset-path:path("M-55 510 Q436 314 1025 327");offset-distance:42%;animation:drift 33s linear -11s infinite}
@keyframes drift{from{offset-distance:0%}to{offset-distance:100%}}
@supports not (offset-distance:42%){.satellite{display:none}}
@keyframes spin{to{transform:rotate(360deg)}}
.pulse{animation:pulse 4s ease-out infinite}
@keyframes pulse{0%{opacity:.85;transform:scale(.12)}100%{opacity:0;transform:scale(1)}}
.sweep{animation:sweep 9s ease-in-out infinite;stroke-dasharray:80 1350}
@keyframes sweep{from{stroke-dashoffset:100}to{stroke-dashoffset:-1330}}
.trail{opacity:0;animation:meteor 11s linear infinite}
@keyframes meteor{29%{opacity:0;transform:translateX(58px)}30%{opacity:1}38%,100%{opacity:0;transform:translateX(-205px)}}
"""


def arrow(x, y, size=1):
    return f"""<g transform="translate({x} {y}) scale({size})" fill="none" stroke="{ORANGE}" stroke-width="4">
<path d="M0 26L26 0M1 0H26V25"/></g>"""


def rail(height, y, number, category):
    return f"""<g stroke="#526073" stroke-width="1">
<path d="M36 0V{y-10} M36 {y+10}V{height}"/></g>
<path fill="{ORANGE}" d="M32 {y-4}h8v8h-8z"/>
<g class="wide">
{text(number,68,y+6,19,ORANGE,family="mono",weight=700,track=1.3)}
<path d="M105 {y}h34" stroke="#7f8c9f"/>
{text(category,157,y+6,17,FOG,family="mono",track=2.8,weight=600)}</g>
<g class="small">
{text(number,68,y+10,29,ORANGE,family="mono",weight=700)}
{text(category,131,y+10,26,FOG,family="mono",track=1.5,weight=600)}</g>"""


def reticle():
    ticks = "".join(f'<path transform="rotate({i*5})" d="M0-139v{10 if i%6==0 else 4}"/>'
                    for i in range(72))
    return f"""<g transform="translate(330 600) rotate(-13) scale(1 .43)" fill="none">
<circle r="177" stroke="#d7f5ff" opacity=".54" stroke-width="1.8"/>
<circle r="110" stroke="#fff" stroke-width="1.5" opacity=".36"/>
<g class="spin">
<g stroke="#fff" stroke-width="2" opacity=".72">{ticks}</g>
<circle r="149" stroke="{ORANGE}" stroke-width="4" stroke-dasharray="41 193"/>
<circle cx="177" r="6" fill="{ORANGE}"/></g>
<circle class="pulse" r="220" stroke="#fff" stroke-width="3" opacity=".4"/></g>
<circle cx="330" cy="600" r="5" fill="{ORANGE}"/>
<circle cx="330" cy="600" r="10" fill="none" stroke="#fff" stroke-width="1.4"/>"""


def hero(m):
    defs = """<linearGradient id="shade" x2="0%" y2="100%">
<stop offset=".57" stop-color="#02060d" stop-opacity="0"/>
<stop offset=".73" stop-color="#02060d" stop-opacity=".48"/>
<stop offset=".87" stop-color="#02060d" stop-opacity=".8"/>
<stop offset="1" stop-color="#010205"/></linearGradient>
<linearGradient id="tail"><stop stop-color="#fff"/><stop offset="1" stop-color="#b4e8ff" stop-opacity="0"/></linearGradient>
<radialGradient id="sun"><stop stop-color="#fff8b4" stop-opacity=".85"/>
<stop offset="1" stop-color="#ff631f" stop-opacity="0"/></radialGradient>
<path id="orbit" d="M-55 510 Q436 314 1025 327"/>"""
    rng = random.Random(17)
    sky = "".join(flare(rng.randrange(17,555),rng.randrange(10,376),rng.randrange(1,4),
                        "#c3dcff",round(rng.uniform(0,4),2)) for _ in range(28))
    sky += f"""<g transform="translate(463 110) rotate(-36)"><g class="trail">
<path d="M0 0L86-1L86 1Z" fill="url(#tail)"/><circle r="1.7" fill="white"/></g></g>
<g transform="translate(577 386)"><circle class="glint" r="46" fill="url(#sun)"/></g>
<g fill="none"><use href="#orbit" stroke="#b1e5ff" stroke-width=".95" opacity=".38"/>
<use class="sweep" href="#orbit" stroke="white" stroke-width="1.8"/></g>
<g class="satellite"><g transform="rotate(-20)">
<path d="M-23-4h15v8h-15zM8-4h15v8H8z" fill="#265787" stroke="#9ec4e7" stroke-width=".8"/>
<path d="M-18-4v8m5-8v8m26-8v8m5-8v8M-23 0H23" fill="none" stroke="#ccedff" stroke-width=".6"/>
<path d="M-5-5H5V5H-5Z" fill="#ede1b5"/><path d="M-5-5H5V-2H-5Z" fill="#ff7528"/>
<circle cx="0" cy="-5" r="2.5" fill="white"/>{flare(1,-5,7,"#ffe5b3",.5)}</g></g>
"""
    logo = f"""<g class="identity">
<g transform="translate(71 51) skewX(-26)" fill="{ORANGE}">
<path d="M0 0h8v18H0zM13 0h8v18h-8zM26 0h8v18h-8z"/></g>
{text("ZHISHENG",117,68,21,WHITE,weight=750,track=4)}
<path d="M278 51v18" stroke="#8492a7"/>
{title("独立开发者",298,68,19,FOG,2,face_name="medium")}
<g transform="translate(29 0) skewX(-7)">
{title("枳生",58,239,161,WHITE,-3,face_name="display")}
<path fill="{ORANGE}" d="M387 214h29v29h-29z"/></g>
{title("看天气，也看见天空。",64,320,32,WHITE,2,face_name="medium")}
</g>"""
    stats = f"{m['app_stars']:,} STARS"
    version = m["version"]
    app = f"""<g transform="translate(0 718)">
{rail(242,42,'01','ANDROID')}
<g class="wide">
{title("枳生天气",64,129,67,WHITE,1.5)}
{arrow(365,86,1.15)}
{text("分钟级降水、台风路径和穿搭建议。打开就能看。",68,186,23,WHITE)}
<g transform="translate(888 0)">
{text(stats,0,58,20,WHITE,family="mono",weight=600,track=1,anchor="end")}
{text(version,0,92,18,FOG,family="mono",anchor="end")}
{text("开源  /  无广告  /  免登录",0,185,18,FOG,anchor="end")}
</g></g>
<g class="small">
{title("枳生天气",64,134,78,WHITE)}
{arrow(404,84,1.4)}
{text("开源天气应用，免登录，无广告。",68,203,34,WHITE)}
{text(stats,896,128,35,WHITE,family="mono",anchor="end",weight=600)}</g>
</g>"""
    astronaut = cinematics.spacewalk(picture("eva",-206,-154.5,412,309))
    cyclone = cinematics.storm(picture("eyewall",-154,-154,308,308),
                               picture("rainbands",-304,-304,608,608))
    sun = cinematics.sunlight()
    defs += astronaut[0] + cyclone[0] + sun[0]
    body = f"""{picture("earth",0,0,960,960)}
{sky}{sun[1]}{astronaut[1]}{cyclone[1]}{logo}{reticle()}
<rect width="960" height="960" fill="url(#shade)"/>
<path d="M36 718v-26l213-72" fill="none" stroke="#fff" opacity=".55"/>
{app}"""
    return svg("枳生 ZhiSheng · 独立开发者 · 枳生天气",960,960,body,defs=defs,
               css=MOTION+astronaut[2]+cyclone[2]+sun[2]+"@media(max-width:560px){.identity{transform:translate(-12px,-7px) scale(1.12)}}")


PROJECTS = {
    "logbook": ("02", "DSH PLUGIN", "项目书架", "项目是书，会话是书里的章节。", "一本书，一个工作区"),
    "flight": ("03", "CHROME", "雅译", "用自己的密钥，读双语网页。", "网页双语对照翻译"),
    "audio": ("04", "WINDOWS", "枳生桌签", "录音变待办，点开就能回听原话。", "从录音中提取待办"),
}


def strip(key):
    number, system, name, line1, short = PROJECTS[key]
    defs, scene, animation = descent.build(key, uri)
    body = f"""{scene}
<rect width="960" height="288" fill="url(#type-veil)"/>
{rail(288,78,number,system)}
<g class="wide">
{title(name,65,156,56,WHITE,1)}
{arrow(87+len(name)*57,120)}
{text(line1,68,209,21.5,FOG)}</g>
<g class="small">
{title(name,64,166,69,WHITE,1)}
{arrow(90+len(name)*70,122,1.25)}
{text(short,68,227,32,WHITE)}</g>"""
    return svg(f"{name} · {line1}",960,288,body,defs=defs,css=MOTION+animation)


def terrain(values):
    """The highlighted profile follows actual 7-day totals. Contours behind it are decorative."""
    peak = max(values) or 1
    contours = []
    for row in range(19):
        pts = []
        for i in range((len(values)-1)*5 + 1):
            t = i/5
            start = min(int(t), len(values)-2)
            x = 960 * t / (len(values)-1)
            blend = (1-math.cos(math.pi*(t-start)))/2
            value = (values[start]*(1-blend) + values[start+1]*blend)/peak
            z = row/18
            wave = (math.sin(t*.7+z*4)*17 + math.sin(t*2-z*3)*8 + math.sin(t*5+z*4)*4)
            y = 286 - 81*value - (1-z)*(52+wave*1.45)
            pts.append(f"{x:.1f} {y:.1f}")
        d = "M" + "L".join(pts)
        if row == 18:
            contours.append(f'<path d="{d}V321H0Z" fill="url(#under)" stroke="none"/>')
            contours.append(f'<path d="{d}" fill="none" stroke="{ORANGE}" stroke-width="2.8"/>')
            contours.append(f'<path d="{d}" fill="none" stroke="#fff1a9" stroke-width="3.5" '
                            'pathLength="100" stroke-dasharray="4 100" class="trace"/>')
            contours.append(f'<g class="sample" style="offset-path:path(\'{d}\')">'
                            '<circle r="14" fill="url(#probe)"/><circle r="3" fill="#fff"/></g>')
        else:
            contours.append(f'<path d="{d}" fill="none" stroke="{ICE}" stroke-opacity="{.12+.02*row:.2f}"/>')
    return "".join(contours)


def record(m):
    defs = """<linearGradient id="under" x2="0%" y2="100%">
<stop stop-color="#ff6221" stop-opacity=".33"/><stop offset="1" stop-color="#ff6221" stop-opacity="0"/></linearGradient>"""
    defs += linear("base",["#010308","#051327","#06101c"])
    body = f"""<rect width="960" height="324" fill="url(#base)"/>
<path d="M0 .5H960" stroke="#334158"/>
<path d="M36 0v42h12" stroke="#526073" fill="none"/>
<circle cx="36" cy="42" r="4" fill="{ORANGE}"/>
<g class="wide">
{text("GITHUB",68,49,19,ORANGE,family="mono",weight=700,track=2)}
{text(" /  近 20 周贡献",174,49,18,FOG)}
{text(m["end"].replace("-","."),894,49,18,FOG,family="mono",anchor="end",track=2)}</g>
<g class="small">
{text("GITHUB",68,52,28,ORANGE,family="mono",weight=700,track=2)}
{text(" /  近 20 周贡献",220,52,26,FOG)}
{text(m["end"].replace("-","."),895,52,26,FOG,family="mono",anchor="end",track=2)}</g>
{terrain(m["weekly"])}
"""
    for x, value, label in [(68,m["stars"],"获得星标"),(343,m["contributions"],"近一年贡献"),(639,m["active"],"活跃天数")]:
        number = f"{value:,}"
        size = min(58, 214/len(number))
        body += f"""<g class="wide">
{text(number,x,142,size,WHITE,weight=650,track=-1)}
{text(label,x,178,20,FOG)}</g>
<g class="small">
{text(number,x,140,size*1.3,WHITE,weight=650,track=-1)}
{text(label,x,192,32,WHITE)}</g>"""
    defs += """<radialGradient id="probe"><stop stop-color="#ffd79a"/>
<stop offset="1" stop-color="#ff5620" stop-opacity="0"/></radialGradient>"""
    animation = """
.sample{display:none}
@supports (offset-distance:10%){.sample{display:inline;animation:track 9s ease-in-out infinite}}
.trace{animation:readout 9s ease-in-out infinite}
@keyframes track{0%{offset-distance:0%;opacity:0}6%,94%{opacity:1}100%{offset-distance:100%;opacity:0}}
@keyframes readout{from{stroke-dashoffset:4}to{stroke-dashoffset:-100}}
@media (prefers-reduced-motion:reduce){.sample,.trace{display:none}}
"""
    return svg(f"开源足迹 · 近一年贡献 {m['contributions']} 次，活跃 {m['active']} 天。",
               960,324,body,defs=defs,css=animation)


def ground_title(words, x, y, size, *, color=WHITE, bold=False, small=None):
    def render(px):
        return title(words,x,y,px,color,face_name="bold" if bold else "medium")
    if not small:
        return render(size)
    return f'<g class="wide">{render(size)}</g><g class="small">{render(small)}</g>'


def arrival():
    defs, scene, motion = ground.cabin(uri("arrival"))
    notes = [("02", "翻开章节，接着上次聊。"),
             ("03", "译文旁边，保留原句。"),
             ("04", "点开待办，回听原话。")]
    body = f"""{scene}
<path d="M36 0V78h18" stroke="#8091a6" stroke-width="1.3" fill="none"/>
<circle cx="36" cy="78" r="5" fill="{ORANGE}"/>
<circle cx="36" cy="78" r="19" stroke="{ORANGE}" stroke-width="2.2" fill="none" class="ping"/>
{text("GROUND STATION",70,86,23,ORANGE,family="mono",track=4,weight=700)}
<g transform="translate(65 0) skewX(-7)">
{title("返回地面",20,200,96,WHITE,1)}
<path d="M417 181h19v19h-19Z" fill="{ORANGE}"/></g>
{ground_title("我是枳生，独立开发者。",68,265,28,small=35)}
<g fill="{ORANGE}"><path d="M68 727l11-21h9l-11 21zm15 0 11-21h9l-11 21zm15 0 11-21h9l-11 21z"/></g>
{text("WORKBENCH",134,725,22,FOG,family="mono",weight=650,track=3)}
{ground_title("留一条回去的路",65,808,48,bold=True,small=53)}
"""
    for i, (num, line) in enumerate(notes):
        y = 881 + 65*i
        body += text(num,68,y,24,ORANGE,family="mono",weight=700,track=1)
        body += ground_title(line,119,y,25,color="#e9f3ff",small=31)
    body += '<path d="M36 723V1152" stroke="#44546b"/><circle cx="36" cy="717" r="4" fill="#ff692c"/>'
    motion += """
.ping{transform-origin:36px 78px;animation:ping 4.4s ease-out infinite;opacity:.5}
@keyframes ping{0%{transform:scale(.2);opacity:1}55%,100%{transform:scale(1.6);opacity:0}}
"""
    return svg("返回地面 · 我是枳生，独立开发者。桌上的项目书架能接上之前的会话，雅译让你对照原句，枳生桌签能从待办跳回录音。",
               960,1152,body,defs=defs,css=motion)


def homeward():
    screenshots = "data:image/webp;base64," + base64.b64encode((ASSETS / "weather.webp").read_bytes()).decode()
    defs, scene, motion = ground.street(uri("homeward"),screenshots)
    body = f"""{scene}
<path d="M36 0V38h18" stroke="#526073" fill="none"/>
<path d="M32 34h8v8h-8z" fill="{ORANGE}"/>
{text("01",68,47,23,ORANGE,family="mono",weight=700,track=2)}
{text("ZHISHENG WEATHER",128,47,22,FOG,family="mono",weight=600,track=3)}
{ground_title("雨还要下多久？",64,133,61,bold=True,small=68)}
{ground_title("点开读数，就能查到来源。缺测的时段，我会留空。",68,191,24,color="#e3edf7",small=32)}
<g class="wide">
{text("Android  /  Kotlin + Compose",70,772,20,FOG,family="mono")}
{text("iOS  /  Swift · 开发中",514,772,20,FOG,family="mono")}</g>
<g class="small">{text("Kotlin + Compose    /    iOS · Swift 开发中",68,773,30,FOG)}</g>"""
    return svg("枳生天气实机画面 · 雨还要下多久？点开读数可以查看来源，缺测的时段留空。Android 版使用 Kotlin 和 Compose，iOS 版正用 Swift 开发。",
               960,800,body,defs=defs,css=motion)


def actions():
    # Adjacent 50 / 25 / 25 percent links share a single 960-unit horizontal axis.
    items = [
        ("download",480,"下载枳生天气",'<path d="M22 4V31M11 20L22 31L33 20M4 31V41H40V31"/>'),
        ("site",240,"官网",'<circle cx="22" cy="22" r="18"/><ellipse cx="22" cy="22" rx="8" ry="18"/><path d="M4 22H40"/>'),
        ("issues",240,"反馈",'<path d="M4 6H40V32H24L14 41V32H4ZM13 16H31M13 23H24"/>')]
    for key,width,label,icon in items:
        primary = key == "download"
        ink = "#100c0a" if primary else WHITE
        left = 91 if primary else 46
        backdrop = ORANGE if primary else "#0c1725"
        content = f"""<rect width="{width}" height="128" fill="#010308"/>
<rect x="5" y="12" width="{width-10}" height="96" rx="13" fill="{backdrop}"/>
<g transform="translate({left} 37)" stroke="{ink if primary else ICE}" fill="none" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">{icon}</g>
{title(label,left+62,73,38,ink,1)}"""
        yield key, svg(label,width,128,content)


def daybreak():
    defs, effects, animation = cinematics.station(False)
    defs += """<radialGradient id="solar-dawn">
<stop stop-color="#fff"/><stop offset=".21" stop-color="#fff4ad" stop-opacity=".86"/>
<stop offset="1" stop-color="#ffbc36" stop-opacity="0"/></radialGradient>
<linearGradient id="blue-hour" x2="0" y2="1">
<stop stop-color="#06101c"/><stop offset=".33" stop-color="#06101c" stop-opacity="0"/>
<stop offset=".65" stop-color="#06101c" stop-opacity="0"/><stop offset="1" stop-color="#010308" stop-opacity=".78"/></linearGradient>"""
    body = f"""<rect width="960" height="400" fill="#06101c"/>
<g class="morning">{picture("firstlight",0,0,960,400)}{effects}
<g transform="translate(607 220)"><g class="afterglow" fill="url(#solar-dawn)">
<circle r="61" opacity=".63"/><ellipse rx="158" ry="3"/><ellipse rx="62" ry="9"/>
</g></g></g>
<rect width="960" height="400" fill="url(#blue-hour)"/>
{title("看天气，也看见天空。",62,194,46,"#0d1a2a",1)}
{text("ZHISHENG",65,341,23,WHITE,family="mono",weight=700,track=4)}
<path d="M237 333H282" stroke="{ORANGE}" stroke-width="2"/>
{text("BACK TO ORBIT",308,341,22,WHITE,family="mono",track=3,weight=600)}
<path d="M545 346v-25m-10 10 10-10 10 10" stroke="{WHITE}" stroke-width="2.5" fill="none"/>"""
    animation += """
.afterglow{animation:clear 10s ease-in-out infinite}
@keyframes clear{0%,100%{opacity:.13;transform:scale(.65)}52%{opacity:.88;transform:scale(1.18)}}
.morning{animation:daybreak 20s ease-in-out infinite;transform-origin:685px 230px}
@keyframes daybreak{0%,100%{transform:scale(1.012)}50%{transform:scale(1.08)}}
"""
    return svg("天亮了。看天气，也看见天空。返回页首。",960,400,body,defs=defs,css=animation)


def build(m):
    assets = {"orbit": hero(m), "signal": record(m), "arrival": arrival(),
              "homeward": homeward(), "daybreak": daybreak()}
    assets.update({key: strip(key) for key in PROJECTS})
    assets.update(actions())
    for key, data in assets.items():
        ET.fromstring(data)
        yield key + ".svg", data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", type=Path, help="Use an exported metrics JSON file")
    parser.add_argument("--export", type=Path, help="Also save the metrics for offline work")
    args = parser.parse_args()
    m = json.loads(args.offline.read_text(encoding="utf-8")) if args.offline else fetch_metrics()
    files = dict(build(m))
    if args.export:
        args.export.write_text(json.dumps(m, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    ASSETS.mkdir(exist_ok=True)
    for name, data in files.items():
        (ASSETS / name).write_text(data, encoding="utf-8", newline="\n")
    print(f"Generated {len(files)} assets for {m['end']}")


if __name__ == "__main__":
    main()
