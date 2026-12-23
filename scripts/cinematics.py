"""Offline choreography for the profile. Generates declarative SVG and CSS, no browser JS."""

from math import cos, degrees, hypot, sin, tau

# Camera space in the 960-wide frame. The harness and the visor use suit-local coordinates.
CENTER = (724, 184)
HIP = (70.0, 14.8)
FRAMES = 40
PERIOD = 14


def trajectory(t):
    """An inclined closed drift with small depth changes and a slower axial roll."""
    x = -17 * sin(t) + 4 * sin(2*t + .2)
    y = 19 * cos(t + .4) + 2.3 * cos(2*t)
    depth = 38 * sin(t - .8)
    perspective = 980 / (980 - depth)
    roll = .077 * sin(t - 1.03) + .010 * cos(2*t)
    return x*perspective, y*perspective, roll, perspective


def safety_line(t):
    """Keep the tether attached to a fixed point off camera as the suit turns."""
    dx, dy, angle, scale = trajectory(t)
    ax = (1025 - CENTER[0] - dx) / scale
    ay = (99 - CENTER[1] - dy) / scale
    # Inverse camera transform gives the distant anchor in the moving local frame.
    x = cos(angle)*ax + sin(angle)*ay
    y = -sin(angle)*ax + cos(angle)*ay
    length = hypot(x-HIP[0], y-HIP[1])
    slack = max(7, (290-length)*.58)
    lag = 8 * sin(t-.94)
    mx, my = .5*(x+HIP[0])+8*sin(t-.65), .49*(y+HIP[1])+slack+lag
    return (f"M{HIP[0]} {HIP[1]} C{HIP[0]+42} {HIP[1]+slack:.2f} "
            f"{mx-52:.2f} {my+39:.2f} {mx:.2f} {my:.2f} "
            f"S{x-57:.2f} {y-8+lag:.2f} {x:.2f} {y:.2f}")


def spacewalk(suit):
    drift, rope = [], []
    for n in range(FRAMES+1):
        t = tau * (n % FRAMES) / FRAMES
        x, y, roll, scale = trajectory(t)
        pct = f"{100*n/FRAMES:g}%"
        drift.append(f"{pct}{{transform:translate({x:.2f}px,{y:.2f}px) rotate({degrees(roll):.3f}deg) scale({scale:.5f})}}")
        rope.append(f'{pct}{{d:path("{safety_line(t)}")}}')
    css = (f".eva{{animation:float {PERIOD}s linear infinite}}"
           f".cable{{animation:slack {PERIOD}s linear infinite}}"
           "@keyframes float{" + "\n".join(drift) + "}\n"
           "@keyframes slack{" + "\n".join(rope) + "}\n") + """
.visor{animation:reflection 14s linear infinite}
@keyframes reflection{0%,100%{transform:translate(-3px,2px);opacity:.35}
 28%{transform:translate(6px,-1px);opacity:.85}58%{transform:translate(13px,-4px);opacity:.28}
 80%{transform:translate(3px,0);opacity:.7}}
.rim{animation:catchlight 14s ease-in-out infinite}
@keyframes catchlight{0%,12%,45%,100%{opacity:0}26%{opacity:.98}67%{opacity:.05}80%{opacity:.55}}
"""
    defs = f"""<path id="lifeline" class="cable" d="{safety_line(0)}"/>
<linearGradient id="kevlar" x1="0%" x2="100%"><stop stop-color="#ff883b"/>
<stop offset=".24" stop-color="#dc4508"/><stop offset=".66" stop-color="#f46a16"/>
<stop offset="1" stop-color="#922403"/></linearGradient>
<radialGradient id="visor-sun"><stop stop-color="#fff"/><stop offset=".14" stop-color="#fff6bf"/>
<stop offset=".44" stop-color="#ff9112" stop-opacity=".65"/><stop offset="1" stop-color="#ff6600" stop-opacity="0"/></radialGradient>
<clipPath id="glass"><path d="M-137-66Q-141-87-126-84Q-103-89-76-73Q-75-52-88-36Q-120-31-137-66Z"/></clipPath>"""
    # No moving cut line at the hip. All three strokes share the same animated centreline.
    body = f"""<g transform="translate({CENTER[0]} {CENTER[1]})"><g class="eva">
<g fill="none" stroke-linecap="round">
<use href="#lifeline" stroke="#4b1508" stroke-width="5.2"/>
<use href="#lifeline" stroke="url(#kevlar)" stroke-width="3.9"/>
<use href="#lifeline" stroke="#ffbd62" stroke-width="1" stroke-dasharray="1 3" opacity=".66" y="-.7"/></g>
{suit}
<path d="M68 13.5l5.5 3" stroke="#ff8524" stroke-width="3.1" stroke-linecap="round"/>
<g clip-path="url(#glass)"><g class="visor">
<ellipse cx="-109" cy="-50" rx="29" ry="2.4" fill="url(#visor-sun)" opacity=".61"/>
<path d="M-125-45Q-105-58-78-56" fill="none" stroke="#c6edff" stroke-width=".9"/>
<circle cx="-122" cy="-49" r="13" fill="url(#visor-sun)"/></g></g>
<g class="rim" opacity="0" transform="translate(-123 -47)">
<circle r="13" fill="url(#visor-sun)"/>
<path fill="#ffefae" opacity=".84" d="M-40 0L-2-.7L0-5L1-.8L46 0L1 .8L0 6L-1 1Z"/></g>
</g></g>"""
    return defs, body, css


def storm(eye, bands):
    # The two generated cloud fields move underneath stationary shadow and depth masks.
    # The eye is visible through both, so the forecast marker never travels with the clouds.
    defs = """
<radialGradient id="upper-alpha">
<stop offset=".105" stop-color="white" stop-opacity="0"/>
<stop offset=".21" stop-color="white" stop-opacity=".32"/>
<stop offset=".49" stop-color="white" stop-opacity=".45"/>
<stop offset=".73" stop-color="white" stop-opacity=".19"/>
<stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
<radialGradient id="wall-alpha">
<stop offset=".11" stop-color="white" stop-opacity="0"/>
<stop offset=".21" stop-color="white" stop-opacity=".88"/>
<stop offset=".42" stop-color="white" stop-opacity=".79"/>
<stop offset=".72" stop-color="white" stop-opacity=".36"/>
<stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
<mask id="upper"><circle r="304" fill="url(#upper-alpha)"/></mask>
<mask id="lower"><circle r="154" fill="url(#wall-alpha)"/></mask>
<radialGradient id="sunwash"><stop stop-color="#fffef5" stop-opacity=".51"/><stop offset="1" stop-color="#d9f1ff" stop-opacity="0"/></radialGradient>
<radialGradient id="stormlight"><stop stop-color="#ffffff"/><stop offset=".23" stop-color="#e3eeff" stop-opacity=".98"/>
<stop offset="1" stop-color="#658bff" stop-opacity="0"/></radialGradient>
"""
    body = """<g transform="translate(330 599) rotate(-13)">
<g transform="scale(1 .46)"><g mask="url(#upper)"><g class="outer-wind">""" + bands + """</g></g></g>
<g transform="translate(0 -1) scale(1 .51)"><g mask="url(#lower)"><g class="inner-wind">""" + eye + """</g></g></g>
<ellipse cx="29" cy="-26" rx="183" ry="58" fill="url(#sunwash)"/>
</g>
<g fill="url(#stormlight)" opacity="0" class="bolt"><ellipse cx="579" cy="646" rx="70" ry="37"/>
<ellipse cx="627" cy="651" rx="37" ry="26"/></g>
<g fill="url(#stormlight)" opacity="0" class="bolt other"><ellipse cx="101" cy="590" rx="58" ry="28"/>
<ellipse cx="135" cy="584" rx="24" ry="15"/></g>"""
    css = """
.inner-wind{animation:cyclone 16s linear infinite}
.outer-wind{animation:cyclone 44s linear infinite}
@keyframes cyclone{to{transform:rotate(-360deg)}}
.bolt{animation:incloud 17s linear infinite}
.bolt.other{animation-duration:21s;animation-delay:-8s}
@keyframes incloud{0%,26%,28.7%,100%{opacity:0}26.52%{opacity:.58}27.2%{opacity:.1}27.8%{opacity:.3}}
"""
    return defs, body, css

def sunlight():
    defs = """<radialGradient id="lens">
<stop stop-color="#fffedf"/><stop offset=".18" stop-color="#ffca7a" stop-opacity=".95"/>
<stop offset=".53" stop-color="#ff842f" stop-opacity=".48"/><stop offset="1" stop-color="#ef5311" stop-opacity="0"/>
</radialGradient>"""
    body = """<g transform="translate(577 386)" fill="url(#lens)">
<g class="horizon"><ellipse rx="245" ry="2.9"/><ellipse rx="105" ry="8"/>
<ellipse rx="5" ry="29" opacity=".6"/><circle r="57" opacity=".35"/>
<circle r="6.5" fill="#fffefa"/></g>
<g class="ghost" opacity="0">
<circle cx="-112" cy="63" r="10" fill="#80f5ff" opacity=".19"/>
<circle cx="-204" cy="115" r="17" fill="none" stroke="#84ddff" opacity=".46"/>
<circle cx="129" cy="-75" r="32" opacity=".29"/></g></g>"""
    css = """
.horizon{animation:exposure 12s ease-in-out infinite}
@keyframes exposure{0%,100%{opacity:.26;transform:scale(.56,.75)}
  36%{opacity:.56;transform:scale(.85,.88)}50%{opacity:1;transform:scale(1.25,1.05)}
  74%{opacity:.38;transform:scale(.79,.96)}}
.ghost{animation:ghost 12s ease-in-out infinite}
@keyframes ghost{0%,20%,75%,100%{opacity:0;transform:translate(4px,-2px)}
  50%{opacity:.65;transform:translate(-8px,5px)}}
"""
    return defs, body, css


def panel(key):
    if key == "logbook":
        defs = """<clipPath id="leather"><path d="M521 127L655 11Q660 8 669 10L805 39Q819 42 812 53L733 166Q727 176 713 173Z"/></clipPath>
<linearGradient id="polish"><stop stop-color="#fff1da" stop-opacity="0"/>
<stop offset=".61" stop-color="#ffdeb2" stop-opacity=".21"/>
<stop offset=".78" stop-color="#fffcea" stop-opacity=".37"/>
<stop offset="1" stop-color="#ffdda8" stop-opacity="0"/></linearGradient>"""
        body = """<g clip-path="url(#leather)">
<path class="shine" opacity="0" d="M310 186L473-12H575L412 186Z" fill="url(#polish)"/></g>
<path d="M806 39Q819 43 812 53L733 166Q729 173 722 172" stroke="#ffefc0" stroke-width="2" fill="none" class="edge"/>
<g transform="translate(891 2)" fill="url(#bloom)" class="flare"><ellipse rx="127" ry="3"/><circle r="77"/></g>"""
        css = """
.shine{animation:polish 8s ease-in-out infinite}
@keyframes polish{0%,14%{transform:translateX(-30px);opacity:0}22%{opacity:.77}49%,100%{opacity:0;transform:translateX(539px)}}
.edge{stroke-dasharray:24 200;animation:edge 8s ease-in-out -1s infinite}
@keyframes edge{0%,25%{stroke-dashoffset:36}47%,100%{stroke-dashoffset:-178}}
.flare{animation:light 8s ease-in-out infinite}
@keyframes light{0%,100%{opacity:.08}28%{opacity:.82}58%{opacity:.17}}
"""
    elif key == "flight":
        defs = """<linearGradient id="wind"><stop stop-color="#fff" stop-opacity="0"/>
<stop offset=".65" stop-color="#fff5e5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>"""
        streaks = []
        for i, (y, length) in enumerate(((19,104),(142,72),(61,60),(186,127),(97,92),(201,73),(37,88))):
            streaks.append(f'<path class="wind" d="M0 {y}l{length} {length*.12:.1f}" '
                           f'style="animation-delay:-{i*.64:.2f}s;animation-duration:{2.8+i*.46:.2f}s"/>')
        body = """<g stroke="url(#wind)" stroke-width="1.4" opacity=".56">""" + "".join(streaks) + """</g>
<path class="wing" fill="none" stroke="#fffbe4" stroke-width="1.8" d="M459 83L650 88 799 18"/>
<g transform="translate(878 53)" fill="url(#bloom)"><g class="sunset"><circle r="63"/><ellipse rx="174" ry="2"/></g></g>
<path d="M758 122Q831 138 960 168" stroke="#fff5eb" stroke-width="3" opacity=".46" fill="none" class="wake"/>"""
        css = """
.wind{opacity:0;animation:wind linear infinite}
@keyframes wind{0%{transform:translate(370px,-20px);opacity:0}
 6%{opacity:.8}30%{transform:translate(977px,51px);opacity:0}100%{opacity:0}}
.wing,.wake{animation:wing 6.9s ease-in-out infinite;stroke-dasharray:52 510}
.wake{animation-delay:-4.3s;animation-duration:3.9s}
@keyframes wing{0%,25%{stroke-dashoffset:65}51%,100%{stroke-dashoffset:-420}}
.sunset{animation:sunset 9s ease-in-out infinite}
@keyframes sunset{0%,100%{opacity:.16;transform:scale(.55)}47%{opacity:.77;transform:scale(1.2)}}
"""
    else:
        defs = ""
        # The display sits on an inclined recorder. Project both axes into its local plane.
        bars = []
        for i in range(32):
            amp = (2.1 + 8.2*abs(sin(i*2.315)*cos(i*1.88))) * sin((i+1)/33*tau*.5)**.6
            bars.append(f'<path d="M{i*2.84:.1f} {-amp:.1f}v{2*amp:.1f}" class="level" '
                        f'style="animation-duration:{.75+(i%9)*.066:.3f}s;animation-delay:-{i*.131:.3f}s"/>')
        body = """<g transform="matrix(1 -.27 .94 .42 637 111)">
<path d="M-4 0H96" stroke="#23110b" stroke-width="24" opacity=".82"/>
<g fill="none" stroke="#ffaf24" stroke-width="1.6">""" + "".join(bars) + """</g></g>
<g fill="url(#bloom)" class="recording" opacity=".3"><ellipse cx="760" cy="76" rx="35" ry="14"/>
<ellipse cx="760" cy="76" rx="15" ry="5" fill="#ff6223"/></g>
<g transform="translate(849 4)"><circle r="6" fill="url(#bloom)" class="recording"/></g>"""
        css = """
.level{animation:levels ease-in-out infinite}
@keyframes levels{0%,100%{transform:scaleY(.27)}23%{transform:scaleY(1.35)}
 45%{transform:scaleY(.62)}69%{transform:scaleY(1.03)}86%{transform:scaleY(.45)}}
.recording{animation:recording 3s ease-in-out infinite}
@keyframes recording{0%,100%{opacity:.06}49%{opacity:.89}}
"""
    defs += """<radialGradient id="bloom"><stop stop-color="#fff8c7"/>
<stop offset=".26" stop-color="#ffb547" stop-opacity=".75"/>
<stop offset="1" stop-color="#ff5806" stop-opacity="0"/></radialGradient>"""
    return defs, body, css


def station(night):
    if night:
        body = """<g transform="translate(703 22) rotate(-26)"><g class="shooting">
<path d="M0 0H14M17 0h23M44 0h28" stroke="#fff9e4" stroke-width=".85"/>
<circle r="1.55" fill="#fff"/></g></g>
<g transform="translate(806 112)"><circle class="beam" r="8" fill="url(#beacon)"/></g>"""
        defs = """<radialGradient id="beacon"><stop stop-color="#fff7bc"/><stop offset=".29" stop-color="#ff4625"/>
<stop offset="1" stop-color="#ff2509" stop-opacity="0"/></radialGradient>"""
        css = """
.shooting{opacity:0;animation:flyby 9s linear infinite}
@keyframes flyby{12%{opacity:0;transform:translateX(77px)}14%{opacity:1}24%,100%{opacity:0;transform:translateX(-223px)}}
.beam{animation:beam 4s ease-in-out infinite}
@keyframes beam{0%,34%,70%,100%{opacity:.04}50%{opacity:1}}
"""
    else:
        defs = ""
        body = """<g class="birds" fill="#1d3958" opacity=".84">
<path d="M0 0q6-1 9 4q3-6 11-6q-8 3-11 9q-4-5-9-7"/>
<path transform="translate(26 -11) scale(.67)" d="M0 0q6-1 9 4q3-6 11-6q-8 3-11 9q-4-5-9-7"/>
<path transform="translate(33 7) scale(.44)" d="M0 0q6-1 9 4q3-6 11-6q-8 3-11 9q-4-5-9-7"/></g>"""
        css = """
.birds{transform:translate(404px,81px);animation:soar 17s ease-in-out infinite}
@keyframes soar{0%,100%{transform:translate(353px,74px) rotate(-9deg)}
 48%{transform:translate(443px,45px) rotate(10deg)}}
"""
    return defs, body, css
