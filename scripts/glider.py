"""An incoming paper glider. Project the folded sheet and its desk shadow into the same shot."""

from math import cos, sin, radians


CYCLE = 15
RATE = 12
# seconds, centre in the window, magnification, heading, pitch, roll, elevation, flex
# Heading 0 points at the lens. Positive roll lifts the far wing on approach.
TRACK = [
    (0,   -134, 507, .15,  77,   3,   2, 22,  0),
    (1,    -38, 489, .19,  74,  10,  11, 21,  1),
    (2.3,  129, 423, .26,  70,   7,  19, 18, -2),
    (3.3,  286, 410, .34,  67,  -5,   9, 17,  0),
    (4.5,  472, 480, .43,  61,  -9,  -8, 22,  3),
    (5.6,  669, 525, .52,  48,  -2, -27, 23,  2),
    (6.4,  818, 578, .65,  25,  -5, -31, 25, -1),
    (7,    883, 665, .74,   1, -10, -23, 28,  1),
    (7.5,  892, 771, .83, -30, -13, -12, 31,  6),
    (7.95, 862, 870, .92, -61,  -9,  -3, 30,  9),
    (8.2,  830, 927, .97, -84,  -3,   6, 29,  4),
    (8.333,811, 945, .99, -96,   2,   5, 28, -1),
    (8.5,  787, 950,  1, -103,   0,   2, 27, -5),
    (8.667,774, 949,  1, -106,    .9, -1, 27,  4),
    (8.92, 768, 950,  1, -105,   0,   0, 27, -1),
    (9.25, 768, 950,  1, -105,   0,   0, 27,  0),
    (11.9, 768, 950,  1, -105,   0,   0, 27,  0),
    (12.2, 768, 950,  1, -105,   0,   0, 27,  6),
    (12.5, 766, 943,  1, -102,   3,  -4, 27,  9),
    (12.9, 743, 879, .98, -94,  11, -14, 25, -3),
    (13.4, 645, 725, .89, -88,  16, -10, 23,  4),
    (14,   383, 580, .69, -80,   8,  12, 22, -2),
    (14.6,  38, 535, .57, -78,   2,  26, 18,  2),
    (15,  -267, 523, .49, -76,   1,  21, 18,  0),
]


def flight(t):
    """Shape-preserving cubic interpolation with zero velocity for each hold."""
    i = next((i for i,p in enumerate(TRACK[1:]) if p[0] >= t), len(TRACK)-2)
    a, b = TRACK[i:i+2]
    span = b[0]-a[0]
    u = (t-a[0])/span

    def slope(j, k):
        if not 0 < j < len(TRACK)-1:
            return 0
        l, c, r = TRACK[j-1:j+2]
        m, n = (c[k]-l[k])/(c[0]-l[0]), (r[k]-c[k])/(r[0]-c[0])
        return 0 if m*n <= 0 else 2*m*n/(m+n)

    return [a[k]+(b[k]-a[k])*u*u*(3-2*u) +
            span*u*(1-u)*((1-u)*slope(i,k)-u*slope(i+1,k)) for k in range(1,len(a))]


def pose(t):
    x,y,size,heading,pitch,bank,down,flex = flight(t)
    az,el,roll,alt = map(radians,(heading,pitch,bank,down))
    ca,sa,ce,se = cos(az),sin(az),cos(el),sin(el)
    cr,sr,cd,sd = cos(roll),sin(roll),cos(alt),sin(alt)

    def project(length, span, height):
        f = 185-length
        s = span*cr-(height-29)*sr
        h = span*sr+(height-29)*cr
        z = ca*(ce*f-se*h)-sa*s
        factor = size*1800/(1800-z*size)
        return (x+factor*(sa*(ce*f-se*h)+ca*s),
                y+factor*(sd*z-cd*(se*f+ce*h)))

    # Connected folds share the same projected vertices, even in a head-on view.
    points = {
        'nose':project(0,0,0), 'keel':project(275,0,-16),
        'port':project(305,-123,57+flex), 'left':project(312,-13,54),
        'right':project(312,13,54), 'starboard':project(305,114,60+flex),
        'stripe':project(312,-36,55+flex*.2), 'tape':project(312,-18,54),
        'crease':project(308,65,57+flex*.5), 'fold':project(308,-77,56+flex*.6),
    }
    # Light falls diagonally from the right. The penumbra closes as the keel touches.
    gap = max(0,950-y)
    for key in ['nose','keel','port','starboard']:
        u,v = points[key]
        tip = key in ('port','starboard')
        points['shade-'+key] = (u-gap*.78-(32 if tip else 0),
                                v+gap*1.21+(36 if tip else 2))
    return points


PAPER = """
<linearGradient id="glide-far" x1=".03" y1=".1" x2=".63" y2="1">
<stop stop-color="#fff"/><stop offset=".33" stop-color="#e6e2e0"/>
<stop offset=".56" stop-color="#b2a5ac"/><stop offset=".98" stop-color="#62545d"/></linearGradient>
<linearGradient id="glide-near" x1=".05" y1=".3" x2=".87" y2=".7">
<stop stop-color="#8f818a"/><stop offset=".42" stop-color="#d9cfc8"/>
<stop offset=".72" stop-color="#fff3ec"/><stop offset="1" stop-color="#ede3d8"/></linearGradient>
<linearGradient id="glide-web" x2=".2" y2="1">
<stop stop-color="#342736"/><stop offset=".43" stop-color="#685967"/>
<stop offset="1" stop-color="#ac9994"/></linearGradient>
<linearGradient id="glide-line" x2=".91" y2=".07"><stop stop-color="#d63805"/>
<stop offset=".7" stop-color="#ff6215"/><stop offset="1" stop-color="#ffb842"/></linearGradient>
<linearGradient id="glide-fibre" x1=".07" y1=".1" x2=".99" y2=".34">
<stop stop-color="#fee6df" stop-opacity="0"/><stop offset=".63" stop-color="#fff" stop-opacity=".32"/>
<stop offset=".91" stop-color="#ffeac3" stop-opacity=".1"/></linearGradient>
<filter id="pulp-detail" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency=".59" numOctaves="3" stitchTiles="stitch"/>
<feColorMatrix type="saturate" values="0"/>
</filter>
<pattern id="paper-grain" patternUnits="userSpaceOnUse" width="60" height="60">
<rect width="60" height="60" filter="url(#pulp-detail)"/></pattern>
<filter id="paper-soft" x="-50%" y="-100%" width="200%" height="300%" color-interpolation-filters="sRGB">
<feGaussianBlur stdDeviation="6.5"/></filter>
<filter id="keel-soft" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="2.1"/></filter>
<radialGradient id="glide-halo"><stop stop-color="#ffde9f" stop-opacity=".87"/>
<stop offset=".35" stop-color="#ffa343" stop-opacity=".33"/>
<stop offset="1" stop-color="#ff893a" stop-opacity="0"/></radialGradient>"""

PAPER_STYLE = """
.glide-pass{filter:saturate(.92);animation:glide-light 15s linear infinite}
@keyframes glide-light{
 0%,23%,97%,100%{filter:brightness(.88) saturate(.86) drop-shadow(0 0 3px #a6cbff55)}
 36%{filter:brightness(1.1) saturate(.83) drop-shadow(0 0 3px #cce2ff88)}
 45%{filter:brightness(.89) saturate(.92) drop-shadow(0 0 2px #bae6ff33)}
 50%{filter:brightness(1.085) saturate(1.23) sepia(.29) drop-shadow(0 0 3px #ffba5766)}
 57%,83%{filter:brightness(.978) saturate(1.16) sepia(.17) drop-shadow(0 0 0px transparent)}
 89%{filter:brightness(1.13) saturate(1.08) sepia(.13) drop-shadow(0 0 3px #ffba5744)}}
.glide-shadow{opacity:.7;animation:glide-shadow 15s linear infinite}
@keyframes glide-shadow{0%,50%,90%,100%{opacity:0}53%{opacity:.26}56%,83%{opacity:.73}86%{opacity:.32}}
.keel-shadow{animation:keel-shadow 15s linear infinite}
@keyframes keel-shadow{0%,54%,86%,100%{opacity:0}56%,83%{opacity:.92}}
.glide-rest{display:none}
#still:target .glide-rest{display:inline}
#still:target .glide-running{display:none}
@media (prefers-reduced-motion:reduce){.glide-running{display:none}.glide-rest{display:inline}}
"""


def glider():
    # SMIL interpolates points directly, avoiding flipped matrix interpolation when a
    # paper facet turns edge-on. The motion-free picture uses a separate, settled pose.
    frames = [pose(i/RATE) for i in range(CYCLE*RATE+1)]
    rest = frames[10*RATE]
    output = []
    for animate in (False,True):
        def poly(vertices, fill, edge='none', width=.9, extra=''):
            keys = vertices.split()
            def coords(points):
                return ' '.join(f'{points[n][0]:.1f},{points[n][1]:.1f}' for n in keys)
            sequence = ''
            if animate:
                values = ';'.join(map(coords,frames))
                sequence = (f'<animate attributeName="points" dur="{CYCLE}s" repeatCount="indefinite" '
                            f'values="{values}"/>')
            return (f'<polygon points="{coords(rest)}" fill="{fill}" stroke="{edge}" '
                    f'stroke-width="{width}" stroke-linejoin="round" {extra}>{sequence}</polygon>')

        mode = 'glide-running' if animate else 'glide-rest'
        output.append(f'<g class="{mode}"><g class="glide-shadow" clip-path="url(#table-shadow)">')
        output.append(poly('shade-nose shade-port shade-starboard','#0f0d14',extra='filter="url(#paper-soft)"'))
        output.append(poly('shade-nose shade-keel shade-starboard','#06050c',extra='class="keel-shadow" filter="url(#keel-soft)"'))
        output.append(poly('shade-nose shade-keel','none','#080613',5,'class="keel-shadow" filter="url(#keel-soft)"'))
        output.append('</g><g class="glide-pass">')
        output.append(poly('nose left keel','url(#glide-web)','#494054'))
        output.append(poly('nose keel right','url(#glide-web)','#988488'))
        output.append(poly('nose port left','url(#glide-far)','#fff1d9',.92))
        output.append(poly('nose port fold','url(#glide-fibre)'))
        output.append(poly('nose stripe tape','url(#glide-line)','#ffc681',.45))
        output.append(poly('nose left right','#645763','#b6a6a0',.55))
        output.append(poly('nose right starboard','url(#glide-near)','#fff0d4',1.08))
        output.append(poly('nose crease starboard','url(#glide-fibre)','#fff9ee55',.52))
        output.append(poly('nose port left right starboard','url(#paper-grain)',extra='opacity=".25"'))
        output.append('</g></g>')
    return PAPER, ''.join(output), PAPER_STYLE
