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
