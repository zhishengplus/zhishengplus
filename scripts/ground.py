"""Layered mountain approach and rainy walk home, sampled as script-free SVG."""

from random import Random

import crossing
import glider


# Two registered plates share the same lens. Only the foreground contains a window.
GLASS = """<clipPath id="cabin-edge">
<path d="M-12 710L525 726L845 740L1069 750L1072 724
Q980 715 919 679Q902 668 921 648Q950 585 1015 569
L1033 513Q1035 510 1038 511Q1042 445 1070 413Q1076 401 1093 395
L1094 99Q1095 21 1007 0V-12H1130V1410H-12Z"/></clipPath>
<clipPath id="beneath-lamp"><path d="M-480 -80H1210V525H1040L1015 569
Q950 585 921 648Q902 668 919 679Q980 715 1072 724H1210V1440H-480Z"/></clipPath>
<clipPath id="table-shadow"><path d="M0 785L1040 813L1122 851V1410H0Z"/></clipPath>
<clipPath id="valley-rim">
<path d="M-20 366H678L692 449L675 456L664 457L643 470L630 472L621 477L608 497
L580 513L565 513L545 521L535 529L514 536L502 556L480 565L468 568L442 565
L409 577L385 588L363 603L337 613L309 609L271 618L248 637L204 667L157 702L-20 763Z"/></clipPath>
<clipPath id="rear-valley">
<path d="M-15 400H686V456L611 437L583 444L555 447L531 455L509 450L467 465
L418 486L365 514L267 522L220 507L171 490L128 465L70 452L32 462L-15 456Z"/></clipPath>
<linearGradient id="night-border" x2="0" y2="1">
<stop stop-color="#010308"/><stop offset=".1" stop-color="#010308" stop-opacity="0"/>
<stop offset=".88" stop-color="#010308" stop-opacity="0"/><stop offset="1" stop-color="#010308"/>
</linearGradient>
<linearGradient id="work-shade"><stop stop-color="#020408" stop-opacity=".93"/>
<stop offset=".36" stop-color="#020408" stop-opacity=".79"/>
<stop offset=".54" stop-color="#020408" stop-opacity="0"/></linearGradient>
<radialGradient id="honey"><stop stop-color="#ffffe0"/><stop offset=".27" stop-color="#ffbe64" stop-opacity=".6"/>
<stop offset="1" stop-color="#ff722b" stop-opacity="0"/></radialGradient>
<radialGradient id="ruby"><stop stop-color="#fff"/><stop offset=".18" stop-color="#ff5731"/>
<stop offset="1" stop-color="#f12912" stop-opacity="0"/></radialGradient>
<linearGradient id="comet"><stop stop-color="white"/><stop offset="1" stop-color="#b8cfff" stop-opacity="0"/></linearGradient>
<radialGradient id="lamplight"><stop stop-color="#ffd98a" stop-opacity=".39"/>
<stop offset="1" stop-color="#ffbe72" stop-opacity="0"/></radialGradient>
<filter id="defocus" x="-50%" width="200%" y="-50%" height="200%"><feGaussianBlur stdDeviation="2.3"/></filter>
<radialGradient id="window-haze">
<stop stop-color="#ffca91" stop-opacity=".51"/><stop offset="1" stop-color="#ffbc72" stop-opacity="0"/></radialGradient>
<linearGradient id="text-fade" x2="0" y2="1">
<stop stop-color="#ffffff" stop-opacity="0"/><stop offset=".17" stop-color="#fff"/></linearGradient>
<mask id="desk-type"><rect y="610" width="960" height="542" fill="url(#text-fade)"/></mask>
<linearGradient id="ice-rim"><stop stop-color="#65bfff" stop-opacity="0"/>
<stop offset=".5" stop-color="#e8fbff" stop-opacity=".89"/><stop offset="1" stop-color="#61adfd" stop-opacity="0"/></linearGradient>"""

CABIN_CSS = """
.mountain-view{transform-origin:733px 414px;animation:look-out 15s cubic-bezier(.41,0,.38,1) infinite}
@keyframes look-out{
 0%,100%{transform:translate(-1px,0) scale(1.01)}
 64%{transform:translate(-25px,-11px) scale(1.105)}}
.workbench{transform-origin:965px 898px;animation:to-window 15s cubic-bezier(.41,0,.38,1) infinite}
@keyframes to-window{
 0%,100%{transform:translate(-5px,-5px) scale(1.002)}
 66%{transform:translate(-20px,-22px) scale(1.124)}}
.lens{animation:pull-focus 15s ease-in-out infinite}
@keyframes pull-focus{
 0%,35%,100%{filter:blur(0)}
 55%,82%{filter:blur(1.95px)}}
.valley-roll{animation:valley-roll linear infinite}
@keyframes valley-roll{from{transform:translateX(-768px)}to{transform:translateX(0)}}
.hillwind{animation:hillwind ease-in-out infinite;transform-origin:376px 177px}
@keyframes hillwind{
 0%,100%{transform:translateY(6px) scaleY(.92)}
 48%{transform:translateY(-13px) scaleY(1.15)}}
.foehn{animation:foehn 15s ease-in-out infinite;opacity:.26}
@keyframes foehn{0%,30%,74%,100%{opacity:.14}43%,62%{opacity:.42}85%{opacity:.66}}
.sill-glint{animation:sill-glint 15s ease-in-out infinite;opacity:0}
@keyframes sill-glint{0%,39%,65%,79%,100%{opacity:0;transform:translate(690px,731px)}
 49%,88%{opacity:1;transform:translate(904px,742px)}
 57%,95%{opacity:0;transform:translate(1120px,751px)}}
.gilding{opacity:.11;animation:gold-swirl 15s ease-in-out infinite}
@keyframes gold-swirl{
 0%,41%,79%,100%{opacity:.05;transform:translate(-64px,-24px) scale(.78)}
 50%{opacity:.9;transform:translate(-15px,9px) scale(1.12)}
 61%{opacity:.06;transform:translate(85px,55px) scale(.82)}
 85%{opacity:.73;transform:translate(-13px,8px) scale(1.12)}
 93%{opacity:.04;transform:translate(-188px,-59px) scale(.96)}}
.catch-gold{animation:catch-gold 15s linear infinite;opacity:0}
@keyframes catch-gold{
 0%,43%,57%,83%,96%,100%{opacity:0}
 49%{opacity:.64}88%{opacity:.28}}
.broadcast{opacity:0;animation:broadcast 4.4s ease-out infinite}
@keyframes broadcast{0%{opacity:0;transform:scale(.1)}6%{opacity:1}
 54%,100%{transform:scale(1.53);opacity:0}}
.beacon-red{animation:radio 4.4s linear infinite}
@keyframes radio{0%,4%,12%,16%,100%{opacity:.02}2%,14%{opacity:1}}
.window-heat{animation:heat 7s ease-in-out infinite}
@keyframes heat{0%,100%{opacity:.14}47%{opacity:.54}}
.hill-light{opacity:.32;animation:approach 8s ease-in-out infinite}
@keyframes approach{0%,27%,100%{opacity:.05;transform:scale(.5)}12%{opacity:1;transform:scale(1.24)}}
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


def cloudbank(x, y, width, height, opacity, cycle, offset, lift, mirror=False):
    """Advect a periodic volume by exactly one tile, with a separate updraft clock."""
    # Keep enough tiles on both sides of the mountain cutout for the entire loop.
    tiles = ''.join(f'<use href="#billow" x="{768*i}"/>' for i in range(-1,3))
    sx = width/768
    if mirror:
        x += width
        sx *= -1
    return f"""<g transform="translate({x} {y}) scale({sx:.6f} {height/224:.6f})" opacity="{opacity}">
<g class="hillwind" style="animation-duration:{lift}s;animation-delay:-{offset}s">
<g class="valley-roll" style="animation-duration:{cycle}s;animation-delay:-{offset}s">{tiles}</g></g></g>"""


def cabin(uri):
    rng = Random(1147)
    stars = dots(rng,"blink",45,25,53,1040,265,1.52,4)
    snow = dots(rng,"snow",54,64,160,1200,518,1.6,7)
    flakes = dots(rng,"snow",11,160,263,1300,538,3,3.4)
    dust = dots(rng,"dust",22,662,687,1102,1010,1.9,9)
    steps = []
    for i, (x, y) in enumerate([(799,635),(905,583),(795,540),(944,476),(880,451),(907,416)]):
        steps.append(f'<g transform="translate({x} {y})">'
                     f'<circle class="hill-light" style="animation-delay:{i*.4-2}s" r="25" fill="url(#honey)"/></g>')
    folds, plane, glide = glider.glider()
    defs = GLASS + folds + f"""
<image id="billow" href="{uri('valley')}" width="768" height="224"/>
<image id="window-desk" href="{uri('loft')}" width="1122" height="1402"/>"""
    body = f"""<rect width="960" height="1152" fill="#010308"/>
<g transform="translate(-4 -12) scale(.896)">
<g class="lens"><g class="mountain-view">
<image href="{uri('range')}" width="1122" height="864"/>
<g clip-path="url(#rear-valley)">
{cloudbank(0,400,436,117,.51,42,12,12)}
{cloudbank(0,432,690,131,.54,34,20,14)}</g>
<g clip-path="url(#valley-rim)">
{cloudbank(0,458,535,169,.52,27,6,10)}
{cloudbank(60,486,766,195,.85,25,9,13)}
{cloudbank(20,512,581,201,.82,17,12,10)}
{cloudbank(0,539,896,264,.93,19,5,7.8)}
{cloudbank(0,600,730,250,.81,13.5,13,8.3)}</g>
<g fill="#f7f9ff">{stars}</g>
<g transform="translate(650 72) rotate(-24)">
<g class="shooting-star"><path d="M0 0H158" stroke="url(#comet)" stroke-width="1.4"/>
<circle r="1.9" fill="#fff"/></g></g>
<g transform="translate(800 221)" fill="url(#ruby)">
<g class="beacon-red"><circle r="32"/><ellipse rx="88" ry="2"/></g>
<g fill="none" stroke="#ff976b" stroke-width="1.8" opacity=".8">
<path class="broadcast" d="M-80-48Q0-137 80-48"/>
<path class="broadcast" style="animation-delay:.5s" d="M-80-48Q0-137 80-48"/></g></g>
<g class="window-heat" fill="url(#honey)">
<ellipse cx="814" cy="405" rx="67" ry="26"/><circle cx="908" cy="422" r="28"/>
<ellipse cx="352" cy="508" rx="69" ry="9"/></g>
{''.join(steps)}

</g></g>
<g fill="#e7f4ff" opacity=".82">{snow}</g>
<g class="workbench">
<g clip-path="url(#cabin-edge)"><use href="#window-desk"/></g>
<ellipse cx="1010" cy="691" rx="191" ry="111" fill="url(#lamplight)" opacity=".81"/>
<ellipse cx="970" cy="738" rx="322" ry="57" fill="url(#window-haze)" class="foehn"/>
<g class="sill-glint"><ellipse rx="128" ry="1.3" fill="url(#ice-rim)" transform="rotate(2.5)"/></g>
<ellipse cx="913" cy="805" rx="293" ry="155" transform="rotate(-32 913 805)" fill="url(#lamplight)" class="window-heat"/>
<g fill="url(#honey)" class="window-heat">
<ellipse cx="1007" cy="693" rx="183" ry="57"/><ellipse cx="1014" cy="683" rx="110" ry="7"/>
<ellipse cx="996" cy="824" rx="39" ry="7"/></g>
<g fill="#fff" opacity=".62" filter="url(#defocus)">{flakes}</g>
<g fill="url(#ruby)" transform="translate(985 1092)"><ellipse class="blink" rx="31" ry="13"/></g>
<g clip-path="url(#beneath-lamp)">{plane}</g>
<g fill="url(#glide-halo)" class="catch-gold">
<ellipse cx="960" cy="700" rx="160" ry="101"/>
<ellipse cx="949" cy="695" rx="201" ry="2.8"/></g>
<g fill="#ffdfaa">{dust}</g>
<g transform="translate(851 756)"><g class="gilding" fill="#ffe5c1">
{dots(rng,'dust',28,-79,-73,158,99,2.3,3)}</g></g>
</g></g>
<rect y="610" width="960" height="542" fill="url(#work-shade)" mask="url(#desk-type)"/>
<rect width="960" height="1152" fill="url(#night-border)"/>"""
    return defs, body, CABIN_CSS + glide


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
