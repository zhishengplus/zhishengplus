"""Projected journal, folded paper glider and recorder in one vertical panorama.

Each strip is still an independent GitHub link. All transforms and shading tracks are
sampled at build time. At runtime the SVG interpolates them without script or fonts.
"""

from math import cos, sin, tau, radians
from random import Random

HEIGHT = 288
STOPS = {"logbook": 0, "flight": 1, "audio": 2}


def keyframes(name, frames, seconds, steps=40):
    """Sample a periodic rig and repeat the first pose verbatim at the seam."""
    keys = []
    for i in range(steps+1):
        phase = (i % steps) / steps
        keys.append(f"{100*i/steps:g}%{{{frames(phase*tau)}}}")
    return (f".{name}{{animation:{name} {seconds}s linear infinite}}\n"
            f"@keyframes {name}{{" + "\n".join(keys) + "}\n")


def matrix(a, b, c, d, x, y):
    return f"matrix({a:.5f},{b:.5f},{c:.5f},{d:.5f},{x:.3f},{y:.3f})"


def move(name, transform, duration, content, steps=40):
    css = keyframes(name, lambda t: f"transform:{transform(t)}", duration, steps)
    return f'<g class="{name}" transform="{transform(0)}">{content}</g>', css


def background(key, uri):
    y = -22 - STOPS[key] * HEIGHT
    defs = """<linearGradient id="type-veil">
<stop offset="0" stop-color="#010205"/><stop offset=".28" stop-color="#010205"/>
<stop offset=".386" stop-color="#010205" stop-opacity=".94"/>
<stop offset=".51" stop-color="#02050a" stop-opacity=".37"/>
<stop offset=".642" stop-color="#010307" stop-opacity="0"/></linearGradient>
<radialGradient id="glass-glow"><stop stop-color="#fff"/>
<stop offset=".23" stop-color="#fff6c0" stop-opacity=".71"/>
<stop offset="1" stop-color="#ff884e" stop-opacity="0"/></radialGradient>
<filter id="bokeh" x="-20%" y="-25%" width="140%" height="150%" color-interpolation-filters="sRGB">
<feGaussianBlur stdDeviation="5.5"/></filter>
<filter id="soften" x="-10%" y="-20%" width="120%" height="140%" color-interpolation-filters="sRGB">
<feGaussianBlur stdDeviation="1.6"/></filter>"""
    body = f"""<rect width="960" height="{HEIGHT}" fill="#010205"/>
<g class="vista"><image href="{uri("altitude")}" x="248" y="{y}" width="720" height="900" preserveAspectRatio="none"/>"""
    # Every panel looks through a different window into the same distant landscape.
    if key == "audio":
        body += """<g transform="translate(871 22)"><circle class="morse" r="7" fill="url(#glass-glow)"/></g>
<g fill="url(#glass-glow)" class="windows"><ellipse cx="884" cy="67" rx="25" ry="12"/></g>"""
    else:
        sx, sy = (940,116) if key == "logbook" else (898,167)
        body += f"""<g transform="translate({sx} {sy})"><g class="sunrise" fill="url(#glass-glow)">
<ellipse rx="171" ry="2"/><circle r="50" opacity=".48"/><ellipse rx="82" ry="7"/></g></g>"""
    css = """
.vista{animation:vista 24s ease-in-out infinite}
@keyframes vista{0%,100%{transform:translate(-5px,2px)}50%{transform:translate(6px,-4px)}}
.sunrise{animation:solar 9s ease-in-out infinite}
@keyframes solar{0%,100%{opacity:.19;transform:scale(.55)}44%{opacity:.82;transform:scale(1.15)}}
"""
    return defs, body+"</g>", css


def book_camera(t):
    """Light telephoto projection of a 202 x 266 x 34 journal. Columns are local axes."""
    yaw = radians(27 + 16*sin(t-.45))
    tilt = radians(57 + 10*sin(t+.6))
    roll = radians(-3 + 6*sin(t+.25))
    scale = .969 + .092*sin(t-.9)
    cx = 682 + 40*cos(t+.43)
    cy = 146 + 15*sin(t+.84) - 2*sin(2*t)
    def project(x,y,z):
        u = x*cos(yaw) - y*sin(yaw)
        v = (x*sin(yaw) + y*cos(yaw))*cos(tilt) - z*sin(tilt)
        return (scale*(u*cos(roll)-v*sin(roll)),scale*(v*cos(roll)+u*sin(roll)))
    return cx, cy, project


def face(t, origin, u=(1,0,0), v=(0,1,0)):
    cx, cy, project = book_camera(t)
    x,y = project(*origin)
    return matrix(*project(*u), *project(*v), x+cx, y+cy)


def journal(uri):
    defs = f"""<clipPath id="rounded"><rect x="-101" y="-133" width="202" height="266" rx="9"/></clipPath>
<linearGradient id="page-edge"><stop stop-color="#9d765c"/><stop offset=".73" stop-color="#fdd6a3"/>
<stop offset="1" stop-color="#ffedca"/></linearGradient>
<linearGradient id="short-edge"><stop stop-color="#2f2929"/><stop offset=".38" stop-color="#664d42"/>
<stop offset=".90" stop-color="#a07b68"/><stop offset="1" stop-color="#ffdc99"/></linearGradient>
<linearGradient id="leather-edge"><stop stop-color="#182033"/><stop offset=".88" stop-color="#272326"/>
<stop offset="1" stop-color="#d6995f"/></linearGradient>
<linearGradient id="bronze" x2=".3" y2="1"><stop stop-color="#e6f3ff"/>
<stop offset=".33" stop-color="#586173"/><stop offset=".52" stop-color="#10131e"/>
<stop offset=".94" stop-color="#ffe1bc"/></linearGradient>
<linearGradient id="shine"><stop stop-color="#f4faff" stop-opacity="0"/>
<stop offset=".56" stop-color="#ffd69e" stop-opacity=".11"/><stop offset=".69" stop-color="#fff8e4" stop-opacity=".46"/>
<stop offset="1" stop-color="#ffcea0" stop-opacity="0"/></linearGradient>
<linearGradient id="binding-light"><stop stop-color="#294673" stop-opacity=".12"/>
<stop offset=".64" stop-color="#ffb672" stop-opacity="0"/><stop offset="1" stop-color="#ffbd75" stop-opacity=".68"/></linearGradient>
<pattern id="paper-stack" width="4" height="2.7" patternUnits="userSpaceOnUse">
<path d="M0 .5H4" stroke="#37241c" stroke-opacity=".48" stroke-width=".84"/></pattern>
<pattern id="woven" width="2" height="3" patternUnits="userSpaceOnUse">
<rect width="2" height="3" fill="#af300a"/><path d="M0 0V3" stroke="#5c1803"/>
<path d="M0 2H2" stroke="#f6670b" stroke-width=".7"/></pattern>"""
    layers = []
    css = []
    def layer(name, origin, content, u=(1,0,0), v=(0,1,0)):
        picture, motion = move(name,lambda t:face(t,origin,u,v),16,content)
        layers.append(picture)
        css.append(motion)

    # Bound boards sandwich a ruled page block. Pages and tabs have their own depths.
    board = '<rect x="-101" y="-133" width="202" height="266" rx="9" fill="url(#leather-edge)" stroke="#12131c" stroke-width="2"/>'
    layer("board-base",(0,0,-17),board)
    layer("board-lip",(0,0,-13),board)
    layer("spine",(-101,0,0),'<rect x="-127" y="-15" width="257" height="30" rx="4" fill="#0a101c"/>',
          (0,1,0),(0,0,-1))
    side = """<rect x="0" y="0" width="259" height="27" fill="url(#page-edge)"/>
<rect width="259" height="27" fill="url(#paper-stack)"/>
<path d="M1 2H258" stroke="#411f15" stroke-width="4" opacity=".5"/>"""
    layer("fore-edge",(98,-129,13.5),side,(0,1,0),(0,0,-1))
    end = """<rect width="197" height="27" fill="url(#short-edge)"/>
<rect width="197" height="27" fill="url(#paper-stack)"/>
<path d="M1 1H195" stroke="#160d0a" stroke-width="3" opacity=".69"/>
<rect x="41" y="-3.6" width="29" height="35" rx="1" fill="url(#woven)"/>
<rect x="1" y="-2" width="16" height="31" rx="2" fill="#101728"/>"""
    layer("page-end",(-99,130,13.5),end,(1,0,0),(0,0,-1))
    tabs = []
    for i, tint in enumerate(("#ef4e0b","#ff7f18","#212937","#ec4f0a","#364260")):
        tabs.append(f'<rect x="96" y="{-106+37*i}" width="{17+(i%2)*4}" height="27" rx="2.1" fill="{tint}" stroke="#fbb680" stroke-width=".74"/>')
    layer("index-tabs",(0,0,6),"".join(tabs))
    layer("book-top-lip",(0,0,13),board)
    cover = f"""<g clip-path="url(#rounded)">
<image x="-101" y="-133" height="266" width="202" href="{uri("binding")}" preserveAspectRatio="none"/>
<rect x="-101" y="-133" height="266" width="202" fill="url(#binding-light)" class="leather-shade"/>
<path class="specular" fill="url(#shine)" d="M-340 145L-164-145H-75L-251 145Z"/>
</g><rect x="-101" y="-133" width="202" height="266" rx="9" fill="none" stroke="url(#bronze)" stroke-width="1.3"/>
<g transform="translate(93 -125)"><g class="sunrise" fill="url(#glass-glow)"><circle r="17"/>
<ellipse rx="36" ry="1.9"/></g></g>"""
    layer("book-jacket",(0,0,17),cover)
    tag = """<path d="M-8 0Q-19 37-46 59T-22 82Q-4 65-4 0" fill="none" stroke="#772105" stroke-width="4"/>
<path d="M-8 0Q-19 37-46 59T-22 82Q-4 65-4 0" stroke-linejoin="round" fill="none" stroke="#ff762a" stroke-width="2"/>
<ellipse cx="-5" rx="10" ry="9" fill="#101014" stroke="url(#bronze)" stroke-width="3"/>"""
    layer("book-loop",(-85,132,-1),tag)
    css.append("""
.specular{animation:specular 16s ease-in-out infinite;opacity:0}
@keyframes specular{0%,4%{opacity:0;transform:translateX(0)}
 15%{opacity:.76}31%{opacity:0;transform:translateX(460px)}
 51%{opacity:0;transform:translateX(460px)}65%{opacity:.57}80%,100%{opacity:0;transform:translateX(0)}}
.leather-shade{animation:leather 16s ease-in-out infinite}
@keyframes leather{0%,100%{opacity:.33}22%{opacity:.92}61%{opacity:.1}}
""")
    return defs,"".join(layers),"".join(css)



def glider_camera(t):
    """Bank around the paper's long axis. The camera looks down on the creases."""
    bank = radians(32 + 13*cos(t-.25))
    pitch = radians(6 + 7*sin(t+.28))
    scale = .96 + .19*cos(t-.5)
    cx = 680 - 56*sin(t-.55)
    cy = 134 - 29*sin(t+.15) + 6*sin(2*t+.5)

    def project(x,y,z):
        u, v = x-.29*y, y*sin(bank)-z*cos(bank)
        return (cx+scale*(u*cos(pitch)-v*sin(pitch)),
                cy+scale*(v*cos(pitch)+u*sin(pitch)))
    return project


def glider(uri):
    defs = f"""<image id="cumulus" width="590" height="256" href="{uri('vapor')}"/>
<linearGradient id="feather" x2="0" y2="1">
<stop stop-color="white" stop-opacity="0"/>
<stop offset=".17" stop-color="white"/><stop offset=".79" stop-color="white"/>
<stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>
<mask id="fog-edge"><rect width="960" height="288" fill="url(#feather)"/></mask>
<linearGradient id="silk" x1=".12" x2=".35" y2=".78">
<stop stop-color="#715e60"/><stop offset=".14" stop-color="#fff7ed"/>
<stop offset=".43" stop-color="#d9d4d5"/><stop offset=".7" stop-color="#886c69"/>
<stop offset=".99" stop-color="#ffe1ad"/></linearGradient>
<linearGradient id="asphalt" x1="0" x2=".06" y2="1">
<stop stop-color="#312942"/><stop offset=".16" stop-color="#4e3f54"/>
<stop offset=".56" stop-color="#958094"/><stop offset=".86" stop-color="#e9c9ad"/>
<stop offset="1" stop-color="#fff2d3"/></linearGradient>
<linearGradient id="bounce" x1="1" x2="0" y2=".2"><stop stop-color="#fbd9b2"/>
<stop offset=".39" stop-color="#c9bfc1"/><stop offset=".87" stop-color="#f6ede8"/>
<stop offset="1" stop-color="#c8b6b3"/></linearGradient>
<linearGradient id="wing-fold" x2="0" y2="1"><stop stop-color="#6e6372"/>
<stop offset=".22" stop-color="#b5a6a4"/><stop offset="1" stop-color="#f3d4b3"/></linearGradient>
<linearGradient id="fold"><stop stop-color="#dacdc8"/><stop offset=".55" stop-color="#584f63"/>
<stop offset="1" stop-color="#edac82"/></linearGradient>
<linearGradient id="flare-red"><stop stop-color="#96190a"/><stop offset=".62" stop-color="#ff570a"/>
<stop offset="1" stop-color="#ffb542"/></linearGradient>
<linearGradient id="wake"><stop stop-color="#fff3e0" stop-opacity=".96"/>
<stop offset="1" stop-color="#ffdfb4" stop-opacity="0"/></linearGradient>
<pattern id="pulp" width="77" height="51" patternUnits="userSpaceOnUse">
<rect width="77" height="51" filter="url(#rough)" opacity=".44"/></pattern>
<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".42" numOctaves="3" stitchTiles="stitch"/>
<feColorMatrix type="saturate" values="0"/></filter>"""
    css = []
    layers = []
    # Each projected triangle shares vertices with its neighbours throughout a turn.
    nose = (-171,0,0)
    far = (134,-128,13)
    valley = (56,0,-64)
    near = (130,124,7)
    ridge = (118,11,0)
    inside = (121,-11,0)

    def facet(name, pivot, tip, color, detail):
        def transform(t):
            project = glider_camera(t)
            x,y = project(*nose)
            px,py = project(*pivot)
            tx,ty = project(*tip)
            return matrix((px-x)/300,(py-y)/300,(tx-x)/150,(ty-y)/150,x,y)
        path = 'd="M0 0H300L0 150Z"'
        content = f"""<path {path} fill="url(#{color})" stroke="url(#{color})" stroke-width="1.3"/>
<path {path} fill="url(#pulp)"/>{detail}
<path {path} stroke="#fff2d5" stroke-width="1.1" fill="none" opacity=".75" vector-effect="non-scaling-stroke"/>"""
        shape, anim = move(name,transform,14,content,56)
        layers.append(shape)
        css.append(anim)

    # Condensation follows the tail and gradually lags as the glider turns.
    def vapour(t):
        x,y = glider_camera(t)(80,0,-23)
        _,y1 = glider_camera(t-.63)(80,0,-23)
        _,y2 = glider_camera(t-1.45)(80,0,-23)
        return (f'M{x:.2f} {y:.2f} Q{x+72:.2f} {y1+6:.2f} 1060 {y2+45:.2f}'
                f' L1060 {y2+72:.2f} Q{x+68:.2f} {y1+12:.2f} {x:.2f} {y+1:.2f}Z')
    css.append(keyframes('slipstream',lambda t:f'd:path("{vapour(t)}")',14,56))
    layers.append(f'<path class="slipstream" d="{vapour(0)}" fill="url(#wake)" filter="url(#soften)"/>')
    facet("high-wing",inside,far,"silk","""<path d="M0 0H300L151 74.5Z" fill="url(#wing-fold)"/>
<path d="M0 0L151 74.5L117 91.5Z" fill="#fff" opacity=".31"/>
<path d="M78 0L271 14.5L234 33Z" fill="url(#flare-red)"/>
<path d="M0 0L151 74.5" stroke="#fff" opacity=".69"/>
<path d="M0 0L0 150" stroke="#fff6da" stroke-width="3" opacity=".92"/>""")
    facet("keel-shadow",inside,valley,"fold",'<path d="M0 0H300L0 150Z" fill="#251d34" opacity=".85"/>')
    facet("keel",ridge,valley,"fold",'<path d="M0 0H300L0 150Z" fill="#412137" opacity=".51"/>')
    facet("low-wing",ridge,near,"asphalt","""<path d="M0 0L300 0L183 58.5Z" fill="url(#bounce)"/>
<path d="M0 0L183 58.5L155 72.5Z" fill="#f3c6a9" class="wing-glint"/>
<path d="M0 0L183 58.5" stroke="#e3d8ca" opacity=".84"/>""")
    def glint(t):
        return matrix(1,0,0,1,*glider_camera(t)(*far))
    beam, light = move("wing-tip",glint,14,
                       '<g class="wing-light" fill="url(#glass-glow)"><circle r="12"/><ellipse rx="42" ry="1.2"/></g>',56)
    css.append(light)
    layers.append(beam)
    # The background, mid-distance cloud and soft foreground pass at different speeds.
    back = """<g mask="url(#fog-edge)"><g class="rear-mist" opacity=".59">
<use href="#cumulus" transform="translate(840 116) scale(-.87 .61)"/></g></g>"""
    front = """<g mask="url(#fog-edge)">
<g class="through-cloud"><use href="#cumulus" opacity=".95" filter="url(#soften)"/></g>
<g class="out-of-focus" opacity=".47"><use href="#cumulus" opacity=".87" filter="url(#bokeh)"/></g>
</g>"""
    css.append("""
.wing-light{animation:rim 14s linear infinite;opacity:.27}
@keyframes rim{0%,100%{opacity:.27}10%,48%,76%{opacity:.03}56%,96%{opacity:1}65%,91%{opacity:.14}}
.wing-glint{animation:foil 7s ease-in-out infinite}
@keyframes foil{0%,100%{opacity:.09}40%{opacity:.41}70%{opacity:.18}}
.rear-mist{animation:rear-mist 24s ease-in-out infinite}
@keyframes rear-mist{0%,100%{transform:translate(-42px,16px)}50%{transform:translate(16px,-17px)}}
.through-cloud{transform:translate(342px,195px);animation:cloud-cross 14s linear infinite}
@keyframes cloud-cross{
 0%{transform:translate(342px,195px) scale(.88);opacity:.64}
 26%{transform:translate(638px,128px) scale(1.06);opacity:.83}
 59%{transform:translate(1040px,134px) scale(1.16);opacity:0}
 59.1%{transform:translate(16px,125px) scale(.78);opacity:0}
 75%{transform:translate(150px,115px) scale(.8);opacity:.99}
 86%{transform:translate(242px,81px) scale(.82);opacity:.93}
 100%{transform:translate(342px,195px) scale(.88);opacity:.64}}
.out-of-focus{transform:translate(860px,120px);animation:flythrough 14s linear infinite}
@keyframes flythrough{
 0%{transform:translate(860px,120px) scale(1.25);opacity:.56}
 12%{transform:translate(1100px,150px) scale(1.4);opacity:0}
 33%{transform:translate(-340px,64px) scale(1.03);opacity:0}
 45%{transform:translate(-108px,59px) scale(1.06);opacity:.85}
 65%{transform:translate(270px,44px) scale(1.17);opacity:1}
 85%{transform:translate(610px,119px) scale(1.23);opacity:.6}
 100%{transform:translate(860px,120px) scale(1.25);opacity:.56}}
""")
    return defs,back+"".join(layers)+front,"".join(css)


def recorder(uri):
    defs = """<filter id="glass" color-interpolation-filters="sRGB" x="-24%" width="148%" y="-72%" height="244%">
<feGaussianBlur stdDeviation="14"/></filter>
<linearGradient id="screen" x2=".14" y2="1"><stop stop-color="#201a1d"/><stop offset=".42" stop-color="#100f14"/>
<stop offset="1" stop-color="#0b0b12"/></linearGradient>
<linearGradient id="footer-night" x2="0" y2="1">
<stop stop-color="#010308" stop-opacity="0"/><stop offset="1" stop-color="#010308"/></linearGradient>
<linearGradient id="vu" x2="0" y2="1"><stop stop-color="#fc5504"/>
<stop offset=".52" stop-color="#ffed9a"/><stop offset="1" stop-color="#f44a05"/></linearGradient>"""
    # Keep the light, waveform and glass in the plane of the physical display.
    rng = Random(62)
    meter = []
    for i in range(49):
        x = i*6.2
        h = 8+rng.uniform(0,7)+32*abs(sin(i*.29)**3)
        meter.append(f'<rect class="bar" x="{x:.1f}" y="{-h:.1f}" width="3.5" height="{2*h:.1f}" rx="1.5" '
                     f'style="animation-delay:-{rng.uniform(.1,2):.2f}s;animation-duration:{rng.uniform(.7,1.55):.2f}s"/>')
    object_layer = f"""<image width="1774" height="887" href="{uri('fielddesk')}"/>
<g transform="matrix(1 -.27 1 .37 839 438)">
<rect x="-41" y="-56" width="381" height="112" rx="32" filter="url(#glass)" fill="url(#screen)"/>
<ellipse cx="150" rx="179" ry="48" fill="url(#glass-glow)" opacity=".16" class="vu-light"/>
<path d="M0 0H298" stroke="#f87307" stroke-width="5"/>
<g fill="url(#vu)">{''.join(meter)}</g></g>
<g transform="translate(1252 322)"><g class="pilot">
<ellipse rx="53" ry="17" fill="#ff5721"/><ellipse rx="130" ry="40" fill="url(#glass-glow)" opacity=".56"/>
<ellipse rx="190" ry="3" fill="url(#glass-glow)" opacity=".83"/></g></g>
<g transform="translate(813 505)"><g class="sunrise" fill="url(#glass-glow)">
<ellipse rx="135" ry="5"/><circle r="26"/></g></g>"""

    def dolly(t):
        s = .402+.017*sin(t+.3)
        return matrix(s,0,0,s,695+19*cos(t)-990*s,153+6*sin(t+.42)-480*s)

    deck, css = move("desk",dolly,18,object_layer)
    body = f"""{deck}
<g class="lower-bokeh" filter="url(#bokeh)" fill="url(#glass-glow)">
<circle cx="589" cy="268" r="19" opacity=".56"/>
<circle cx="551" cy="257" r="9" opacity=".7"/>
<circle cx="927" cy="246" r="29" opacity=".4"/></g>
<rect y="244" width="960" height="44" fill="url(#footer-night)"/>"""
    css += """
.morse{animation:morse 4.8s linear infinite}
@keyframes morse{0%,18%,23%,27%,34%,100%{opacity:.1}20%,31%{opacity:1}}
.windows{animation:windows 3.1s ease-in-out infinite}
@keyframes windows{0%,100%{opacity:.11}56%{opacity:.42}}
.vu-light{animation:volts 1.9s ease-in-out infinite}
@keyframes volts{0%,100%{opacity:.04}38%,85%{opacity:.14}62%{opacity:.07}}
.pilot{animation:pilot 2.8s ease-in-out infinite}
@keyframes pilot{0%,100%{opacity:.08}50%{opacity:.84}}
.bar{animation:meter 1.3s ease-in-out infinite}
@keyframes meter{0%,100%{transform:scaleY(.11)}17%{transform:scaleY(.81)}
 34%{transform:scaleY(.4)}56%{transform:scaleY(1)}80%{transform:scaleY(.23)}}
.lower-bokeh{animation:lower-bokeh 18s ease-in-out infinite}
@keyframes lower-bokeh{0%,100%{transform:translate(27px,9px);opacity:.38}
 52%{transform:translate(-41px,-18px);opacity:.7}}
"""
    return defs,body,css


def build(key, uri):
    render = {"logbook": journal, "flight": glider, "audio": recorder}
    sky = background(key, uri)
    subject = render[key](uri)
    return tuple(a+b for a,b in zip(sky,subject))
