"""Layered mountain approach and rainy walk home, sampled as script-free SVG."""

from random import Random

import crossing


# The window, lab and ridge share a single coordinate system in the 1122 x 1402 plate.
# The foreground moves up and left, always overlapping the original window sill.
GLASS = """<clipPath id="cabin-edge">
<path d="M-10 720L640 740L945 748L943 694Q920 683 912 672
Q928 605 1014 572L1040 471Q1050 427 1096 392V-10H1135V1410H-10Z"/></clipPath>
<radialGradient id="lamp-edge"><stop offset=".86" stop-color="white"/>
<stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
<mask id="overlap" maskUnits="userSpaceOnUse" x="800" y="548" width="350" height="360">
<ellipse cx="1010" cy="722" rx="152" ry="87" fill="url(#lamp-edge)"/></mask>
<linearGradient id="night-border" x2="0" y2="1">
<stop stop-color="#010308"/><stop offset=".1" stop-color="#010308" stop-opacity="0"/>
<stop offset=".88" stop-color="#010308" stop-opacity="0"/><stop offset="1" stop-color="#010308"/>
</linearGradient>
<linearGradient id="work-shade"><stop stop-color="#020408" stop-opacity=".93"/>
<stop offset=".32" stop-color="#020408" stop-opacity=".74"/>
<stop offset=".54" stop-color="#020408" stop-opacity="0"/></linearGradient>
<radialGradient id="honey"><stop stop-color="#ffffe0"/><stop offset=".27" stop-color="#ffbe64" stop-opacity=".6"/>
<stop offset="1" stop-color="#ff722b" stop-opacity="0"/></radialGradient>
<radialGradient id="ruby"><stop stop-color="#fff"/><stop offset=".18" stop-color="#ff5731"/>
<stop offset="1" stop-color="#f12912" stop-opacity="0"/></radialGradient>
<linearGradient id="comet"><stop stop-color="white"/><stop offset="1" stop-color="#b8cfff" stop-opacity="0"/></linearGradient>
<radialGradient id="lamplight"><stop stop-color="#ffd98a" stop-opacity=".39"/>
<stop offset="1" stop-color="#ffbe72" stop-opacity="0"/></radialGradient>
<filter id="defocus" x="-50%" width="200%" y="-50%" height="200%"><feGaussianBlur stdDeviation="2.3"/></filter>"""

CABIN_CSS = """
.ridge{animation:ridge 21s ease-in-out infinite;transform-origin:720px 355px}
@keyframes ridge{0%,100%{transform:scale(1.014) translate(-3px,0)}
  50%{transform:scale(1.041) translate(7px,2px)}}
.workbench{transform:translate(-17px,-16px);animation:workbench 21s ease-in-out infinite}
@keyframes workbench{0%,100%{transform:translate(-10px,-11px)}
  50%{transform:translate(-39px,-38px)}}
.broadcast{opacity:0;animation:broadcast 4.4s ease-out infinite}
@keyframes broadcast{0%{opacity:0;transform:scale(.1)}6%{opacity:1}
 54%,100%{transform:scale(1.53);opacity:0}}
.beacon-red{animation:radio 4.4s linear infinite}
@keyframes radio{0%,4%,12%,16%,100%{opacity:.02}2%,14%{opacity:1}}
.window-heat{animation:heat 7s ease-in-out infinite}
@keyframes heat{0%,100%{opacity:.14}47%{opacity:.54}}
.hill-light{opacity:.32;animation:approach 8s ease-in-out infinite}
@keyframes approach{0%,27%,100%{opacity:.05;transform:scale(.5)}12%{opacity:1;transform:scale(1.24)}}
.plume{animation:mist 28s ease-in-out infinite}
@keyframes mist{0%,100%{transform:translate(-39px,13px);opacity:.35}
 47%{transform:translate(69px,-6px);opacity:.73}}
.blink{animation:twinkle 4s ease-in-out infinite}
@keyframes twinkle{0%,100%{opacity:.18}50%{opacity:.96}}
.shooting-star{opacity:0;animation:streak 12s linear infinite}
@keyframes streak{15%{opacity:0;transform:translateX(130px)}
 17%{opacity:1}24%,100%{opacity:0;transform:translateX(-305px)}}
.snow{animation:flurry 9s linear infinite;opacity:0}
@keyframes flurry{0%{opacity:0;transform:translate(0,0)}
 18%,71%{opacity:.76}100%{opacity:0;transform:translate(-104px,190px)}}
.dust{animation:motes 11s ease-in-out infinite}
@keyframes motes{0%,100%{opacity:.12;transform:translate(-13px,29px)}
 51%{opacity:.68;transform:translate(18px,-23px)}}
"""


def dots(rng, kind, count, left, top, right, bottom, size, duration):
    dots = []
    for _ in range(count):
        x, y = rng.randint(left,right), rng.randint(top,bottom)
        r = rng.uniform(.24,1)*size
        delay = rng.random()*duration
        cycle = rng.uniform(.7,1.5)*duration
        dots.append(f'<circle cx="{x}" cy="{y}" r="{r:.2f}" class="{kind}" '
                    f'style="animation-delay:-{delay:.1f}s;animation-duration:{cycle:.1f}s"/>')
    return "".join(dots)


def cabin(image):
    rng = Random(1147)
    stars = dots(rng,"blink",45,25,53,1040,265,1.52,4)
    snow = dots(rng,"snow",65,64,120,1200,518,1.6,7)
    flakes = dots(rng,"snow",15,160,143,1300,538,3,3.4)
    dust = dots(rng,"dust",22,662,687,1102,1010,1.9,9)
    steps = []
    for i, (x, y) in enumerate([(799,635),(905,583),(795,540),(944,476),(880,451),(907,416)]):
        steps.append(f'<g transform="translate({x} {y})">'
                     f'<circle class="hill-light" style="animation-delay:{i*.4-2}s" r="25" fill="url(#honey)"/></g>')
    defs = GLASS + f"""
<image id="lab" href="{image}" x="0" y="0" width="1122" height="1402"/>
<radialGradient id="fog-bank"><stop stop-color="#bbd9fa" stop-opacity=".28"/>
<stop offset="1" stop-color="#b4d2ef" stop-opacity="0"/></radialGradient>"""
    body = f"""<rect width="960" height="1152" fill="#010308"/>
<g transform="translate(-4 -12) scale(.896)">
<g class="ridge"><use href="#lab"/>
<g fill="#f7f9ff">{stars}</g>
<g transform="translate(650 72) rotate(-24)">
<g class="shooting-star"><path d="M0 0H158" stroke="url(#comet)" stroke-width="1.4"/>
<circle r="1.9" fill="#fff"/></g></g>
<g transform="translate(802 221)" fill="url(#ruby)">
<g class="beacon-red"><circle r="32"/><ellipse rx="88" ry="2"/></g>
<g fill="none" stroke="#ff976b" stroke-width="1.8" opacity=".8">
<path class="broadcast" d="M-80-48Q0-137 80-48"/>
<path class="broadcast" style="animation-delay:.5s" d="M-80-48Q0-137 80-48"/></g></g>
<g class="window-heat" fill="url(#honey)">
<ellipse cx="814" cy="405" rx="67" ry="26"/><circle cx="908" cy="422" r="28"/>
<ellipse cx="352" cy="508" rx="69" ry="9"/></g>
{''.join(steps)}
<g fill="url(#fog-bank)" class="plume">
<ellipse cx="155" cy="559" rx="285" ry="45"/>
<ellipse cx="357" cy="562" rx="154" ry="53"/>
<ellipse cx="476" cy="512" rx="200" ry="35"/></g></g>
<g fill="#e7f4ff" opacity=".79">{snow}</g>
<g fill="#fff" opacity=".72" filter="url(#defocus)">{flakes}</g>
<g class="workbench">
<use href="#lab" mask="url(#overlap)"/>
<g clip-path="url(#cabin-edge)"><use href="#lab"/></g>
<ellipse cx="913" cy="805" rx="293" ry="155" transform="rotate(-32 913 805)" fill="url(#lamplight)" class="window-heat"/>
<g fill="url(#honey)" class="window-heat">
<ellipse cx="1007" cy="693" rx="183" ry="57"/><ellipse cx="1014" cy="683" rx="110" ry="7"/>
<ellipse cx="996" cy="824" rx="39" ry="7"/></g>
<g fill="#ffdfaa">{dust}</g>
<g fill="url(#ruby)" transform="translate(985 1092)"><ellipse class="blink" rx="31" ry="13"/></g>
</g></g>
<rect y="673" width="960" height="479" fill="url(#work-shade)"/>
<rect width="960" height="1152" fill="url(#night-border)"/>"""
    return defs, body, CABIN_CSS

STREET_CSS = """
.street{transform-origin:720px 426px;animation:home 18s ease-in-out infinite}
@keyframes home{0%,100%{transform:scale(1.015) translate(2px,0)}
 49%{transform:scale(1.064) translate(-8px,-5px)}}
.shower{animation:rainfall 1s linear infinite}
@keyframes rainfall{to{transform:translate(-16px,260px)}}
.ripple{animation:puddle 3s ease-out infinite;opacity:0}
@keyframes puddle{0%{opacity:0;transform:scale(.1)}
 6%{opacity:.75}100%{opacity:0;transform:scale(1.3)}}
.lamp-glow{animation:wet 4.6s ease-in-out infinite;opacity:.48}
@keyframes wet{0%,100%{opacity:.12}56%{opacity:.53}}
.forecast{animation:dashboard 14s ease-in-out infinite;transform-origin:208px 498px}
@keyframes dashboard{0%,100%{transform:rotate(-4deg) translate(1px,6px)}
 49%{transform:rotate(-1.5deg) translate(-7px,-6px)}}
.hourly{animation:hourly 14s ease-in-out infinite;transform-origin:406px 495px}
@keyframes hourly{0%,100%{transform:rotate(5deg) translate(-8px,0)}
 48%{transform:rotate(7deg) translate(6px,12px)}}
.sheen{animation:screen-shine 14s ease-in-out infinite;opacity:0}
@keyframes screen-shine{0%,7%,73%,100%{opacity:0;transform:translateX(-384px)}
 21%{opacity:.42}37%{transform:translateX(279px);opacity:0}65%{opacity:.24}}
"""


def shower(rng, n, length, speed, width, opacity):
    """Repeat a rain tile by exactly its fall vector to close the loop."""
    paths = []
    for _ in range(n):
        x, y = rng.randint(42,1040), rng.randint(0,259)
        h = rng.randint(length//3,length)
        paths.append(f"M{x} {y}l{-h*16/260:.2f} {h}")
    name = f"drizzle-{length}"
    tiles = [f'<use href="#{name}" x="{-16*i}" y="{260*i}"/>' for i in range(-2,4)]
    tile = f'<path id="{name}" d="{"".join(paths)}" stroke-width="{width}"/>'
    sheet = (f'<g stroke="#c5eaff" opacity="{opacity}"><g class="shower" '
             f'style="animation-duration:{speed}s">{"".join(tiles)}</g></g>')
    return tile, sheet


def street(image, gallery):
    rng = Random(353)
    defs = f"""<image id="screens" href="{gallery}" width="1920" height="990"/>
<clipPath id="panel"><rect width="301" height="648" rx="43"/></clipPath>
<linearGradient id="between" x2="0" y2="1">
<stop stop-color="#010308"/><stop offset=".29" stop-color="#010308" stop-opacity="0"/>
<stop offset=".81" stop-color="#010308" stop-opacity="0"/><stop offset="1" stop-color="#010308"/></linearGradient>
<linearGradient id="glass-sheen"><stop stop-color="#fffbef" stop-opacity="0"/>
<stop offset=".62" stop-color="#fff" stop-opacity=".46"/>
<stop offset="1" stop-color="#fffcf9" stop-opacity="0"/></linearGradient>
<radialGradient id="sodium"><stop stop-color="#fffeda"/><stop offset=".23" stop-color="#ffae44" stop-opacity=".63"/>
<stop offset="1" stop-color="#fb6217" stop-opacity="0"/></radialGradient>
<radialGradient id="cold-glow"><stop stop-color="#529efa" stop-opacity=".55"/>
<stop offset="1" stop-color="#3775aa" stop-opacity="0"/></radialGradient>
<linearGradient id="device" x2=".63" y2=".54"><stop stop-color="#fce0bd"/>
<stop offset=".18" stop-color="#465469"/><stop offset=".48" stop-color="#182335"/>
<stop offset=".78" stop-color="#060709"/><stop offset="1" stop-color="#ab673b"/></linearGradient>
<filter id="device-shadow" x="-.5" y="-.3" width="2" height="1.6">
<feGaussianBlur stdDeviation="19"/></filter>"""
    extra, people, tracks = crossing.crossing()
    defs += extra
    rain = []
    for args in ((303,15,1.35,.87,.21),(123,29,.74,1,.28),(34,54,.47,1.25,.26)):
        tile, sheet = shower(rng,*args)
        defs += tile
        rain.append(sheet)
    ripples = []
    for _ in range(22):
        x, y = rng.randint(487,958),rng.randint(611,729)
        r = rng.randint(11,37)
        ripples.append(f'<g transform="translate({x} {y})"><ellipse class="ripple" rx="{r}" ry="{r*.126:.2f}" '
                       f'style="animation-delay:-{rng.random()*4:.2f}s;animation-duration:{rng.uniform(1.2,3.4):.2f}s"/></g>')

    # Use the repository's original pixels, in their native coordinate space.
    def phone(name,x,y,x0,y0,scale):
        return f"""<g class="{name}"><g transform="translate({x} {y}) scale({scale})">
<rect x="-14" y="3" width="319" height="671" rx="54" fill="#000" filter="url(#device-shadow)"/>
<rect x="-3" y="-3" width="307" height="654" rx="49" fill="#000" stroke="url(#device)" stroke-width="4"/>
<g clip-path="url(#panel)">
<use href="#screens" x="{-x0}" y="{-y0}"/>
<path class="sheen" fill="url(#glass-sheen)" d="M-214 648L65 0H232L-47 648Z"/>
</g></g></g>"""

    body = f"""<rect width="960" height="800" fill="#010308"/>
<g class="street">
<image href="{image}" x="-64" y="88" width="1080" height="720"/>
<g fill="url(#sodium)" class="lamp-glow">
<circle cx="779" cy="331" r="57"/><ellipse cx="779" cy="331" rx="104" ry="2"/>
<circle cx="881" cy="413" r="20"/><ellipse cx="945" cy="515" rx="55" ry="18"/>
<ellipse cx="746" cy="667" rx="50" ry="134" opacity=".43"/></g>
<g fill="none" stroke="#ffd19e" stroke-width="1.3">{''.join(ripples)}</g>
{people}
</g>
{''.join(rain)}
<rect width="960" y="0" height="110" fill="#010308"/>
<rect width="960" height="690" y="110" fill="url(#between)"/>
<ellipse cx="274" cy="491" rx="374" ry="331" fill="url(#cold-glow)"/>
{phone("hourly",283,261,444,186,.664)}
{phone("forecast",76,232,1541,254,.747)}
"""
    return defs,body,STREET_CSS+tracks


def first_light(ridge, bright):
    """The bare ridge occludes the disk. Only the cloud field below it receives sunlit detail."""
    defs = """<clipPath id="above-ridge">
<path d="M0 0H960V218H713L696 225L678 223L670 227L661 224L651 226L644 223L637 225L628 223
L624 225L616 224L610 226L603 224L595 225L588 222L579 225L568 222L562 224L555 221L544 225L532 222
L508 223L480 217H0Z"/></clipPath>
<linearGradient id="early" x2="0" y2="1">
<stop stop-color="#06101c"/><stop offset=".32" stop-color="#06101c" stop-opacity="0"/>
<stop offset=".7" stop-color="#06101c" stop-opacity="0"/><stop offset="1" stop-color="#010308" stop-opacity=".86"/></linearGradient>
<linearGradient id="first-heat" x2="0" y2="1">
<stop stop-color="#245388" stop-opacity="0"/><stop offset=".33" stop-color="#82acd3" stop-opacity=".45"/>
<stop offset=".50" stop-color="#ffd39d" stop-opacity=".76"/><stop offset=".58" stop-color="#ffab5b" stop-opacity=".26"/>
<stop offset=".69" stop-color="#ffe5b1" stop-opacity="0"/></linearGradient>
<linearGradient id="summits" x2="0" y2="1"><stop offset=".57" stop-color="white" stop-opacity="0"/>
<stop offset=".64" stop-color="white"/></linearGradient>
<mask id="highlights"><rect width="960" height="400" fill="url(#summits)"/></mask>
<radialGradient id="solar-corona"><stop stop-color="#fffed8"/>
<stop offset=".11" stop-color="#fff1a0" stop-opacity=".91"/><stop offset=".26" stop-color="#ffb94e" stop-opacity=".67"/>
<stop offset=".64" stop-color="#ff9148" stop-opacity=".21"/><stop offset="1" stop-color="#ff8e29" stop-opacity="0"/></radialGradient>
<radialGradient id="sun-ray"><stop stop-color="#fffbea"/><stop offset="1" stop-color="#ffca6a" stop-opacity="0"/></radialGradient>
<radialGradient id="cloud-fog"><stop stop-color="#fff3e3" stop-opacity=".38"/>
<stop offset="1" stop-color="#ffe5bc" stop-opacity="0"/></radialGradient>"""
    rays = ''.join(f'<ellipse rx="{[73,54,90,41][i%4]}" ry="{[1.4,.7,2.1,.8][i%4]}" '
                   f'transform="rotate({18*i})"/>' for i in range(10))
    body = f"""<g class="break-camera">
<image href="{ridge}" width="960" height="400" preserveAspectRatio="none"/>
<image href="{bright}" class="snowline" mask="url(#highlights)" width="960" height="400" preserveAspectRatio="none"/>
<rect class="snowline" width="960" height="400" fill="url(#first-heat)"/>
<g clip-path="url(#above-ridge)">
<g class="climb" transform="translate(626 185)">
<circle r="159" fill="url(#solar-corona)"/><ellipse rx="256" ry="50" fill="url(#solar-corona)" opacity=".66"/>
<circle r="13" fill="#fffbc7"/><circle r="11.8" fill="white"/></g></g>
<g class="climb" transform="translate(626 185)">
<g class="break-flare">
<g fill="url(#sun-ray)" opacity=".41">{rays}</g>
<ellipse rx="222" ry="2" fill="url(#sun-ray)"/>
<ellipse rx="114" ry="8" fill="url(#sun-ray)" opacity=".57"/>
<circle r="39" fill="url(#sun-ray)" opacity=".54"/></g></g>
<g class="dawn-clouds" fill="url(#cloud-fog)">
<ellipse cx="372" cy="324" rx="205" ry="34"/><ellipse cx="562" cy="301" rx="119" ry="23"/>
<ellipse cx="153" cy="339" rx="172" ry="42"/></g>
<g class="mast-signal" transform="translate(809 192)"><circle r="6" fill="#ff4a1e" opacity=".28"/>
<circle r="1.6" fill="#ffdeb0"/></g></g>
<rect width="960" height="400" fill="url(#early)"/>"""
    # Sunlight fades through blue hour before the hidden reset. No reversed motion.
    css = """
.climb{animation:climb 13.5s linear infinite}
@keyframes climb{
 0%{transform:translate(592px,248px);opacity:0}
 12%{transform:translate(601px,233px);opacity:1}
 63%{transform:translate(643px,165px);opacity:1}
 78%{transform:translate(656px,144px);opacity:.93}
 96%,99.95%{transform:translate(672px,117px);opacity:0}
 100%{transform:translate(592px,248px);opacity:0}}
.break-flare{animation:break-flare 13.5s ease-in-out infinite}
@keyframes break-flare{0%,8%,96%,100%{opacity:0}17%{opacity:1}46%{opacity:.41}70%{opacity:.62}}
.snowline{animation:morning-grade 13.5s ease-in-out infinite;opacity:.94}
@keyframes morning-grade{0%,100%{opacity:0}20%{opacity:.6}59%,75%{opacity:1}}
.break-camera{animation:cloud-pan 27s ease-in-out infinite;transform-origin:680px 223px}
@keyframes cloud-pan{0%,100%{transform:scale(1.01)}50%{transform:scale(1.073)}}
.dawn-clouds{animation:roll-mist 18s ease-in-out infinite}
@keyframes roll-mist{0%,100%{transform:translate(-64px,8px);opacity:.23}
 57%{transform:translate(94px,-11px);opacity:.89}}
.mast-signal{animation:transmit 4.4s linear infinite}
@keyframes transmit{0%,4%,12%,16%,100%{opacity:.02}2%,14%{opacity:1}}
"""
    return defs, body, css
