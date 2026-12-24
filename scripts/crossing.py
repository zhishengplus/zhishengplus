"""World-space walk cycle, wet pavement and approaching traffic for the profile.

Distances are centimetres. Only precomputed transforms and declarative SVG ship
to GitHub. No event loop, external resources or browser script is needed.
"""

from math import cos, sin, sqrt, hypot, tau
from random import Random

STRIDE = 132
PERIOD = 1.2
STEPS = 20
DURATION = PERIOD * STEPS / 2
START = -416
OFFSET = 3.6
F = 1450
LEFT = .57
AWAY = sqrt(1 - LEFT**2)


def project(s, v=0, h=0):
    """The crosswalk recedes away to the left. v is transverse to the walk."""
    scale = F / (F + AWAY*s + LEFT*v)
    return 740 + (AWAY*v - LEFT*s)*scale, 500 + (136-h)*scale, scale


def mat(a, b, c, d, x, y):
    return f'matrix({a:.4f},{b:.4f},{c:.4f},{d:.4f},{x:.2f},{y:.2f})'


def rigid(x, y, z, angle=0):
    a, b = z*cos(angle), z*sin(angle)
    return mat(a, b, -b, a, x, y)


def bone(p, q, length):
    """Attach a tapered piece to both projected joints, preserving its width."""
    x, y, z = p
    u, v = q[0]-x, q[1]-y
    r = z/hypot(u, v)
    return mat(v*r, -u*r, u/length, v/length, x, y)


def track(name, values, seconds=DURATION, delay=-OFFSET):
    count = len(values)-1
    keys = ''.join(f'{100*i/count:.3f}%{{transform:{v}}}' for i,v in enumerate(values))
    return (f'.{name}{{animation:{name} {seconds:g}s linear {delay:g}s infinite}}\n'
            f'@keyframes {name}{{{keys}}}\n')


def ease(t):
    t = min(1, max(0, t))
    return t*t*(3-2*t)


def foot(phase):
    """Coordinates relative to the planted ankle, from heel strike to heel strike."""
    if phase < .59:
        # Set down on the heel, roll over the forefoot, then pivot about the toes.
        if phase < .09:
            angle = .19*(1-ease(phase/.09))
            pivot = -6
        else:
            angle = -.94*ease((phase-.39)/.20)
            pivot = 17
        return (pivot*(1-cos(angle))-7*sin(angle),
                7*cos(angle)-pivot*sin(angle), angle)
    u = (phase-.59)/.41
    ax, ah = 17*(1-cos(.94))+7*sin(.94), 7*cos(.94)+17*sin(.94)
    x = ax + (STRIDE-ax)*ease(u)
    h = ah*(1-u)+8*u + 6*sin(tau*u) + 4*sin(.5*tau*u)
    angle = -.94 + 1.13*ease((u-.14)/.72)
    return x, h, angle


def leg(phase, side, s, height):
    """Solve thigh and shin in the sagittal plane. Knee bends in the travel direction."""
    advance, lift, angle = foot(phase)
    u = s + 33 - STRIDE*phase + advance
    hip = s + 2*cos(phase*tau)
    a, b = u-hip, lift-height
    d = hypot(a,b)
    # Equal length bones. Use the forward solution of the two-link IK problem.
    offset = sqrt(max(0, 43**2 - d*d/4))/d
    knee = (hip + a*.5 - b*offset, height + b*.5 + a*offset)
    v = 8*side
    top = project(hip, v, height)
    bend = project(knee[0], v, knee[1])
    ankle = project(u, v, lift)
    toe = project(u+17*cos(angle)+7*sin(angle), v, lift+17*sin(angle)-7*cos(angle))
    # Shoe artwork faces left with the toe at (-17,7).
    x, y, z = ankle
    sole = mat((x-toe[0]-7*z*sin(angle))/17, (y-toe[1]+7*z*cos(angle))/17,
               -z*sin(angle), z*cos(angle), x, y)
    return bone(top,bend,43), bone(bend,ankle,43), sole


def pose(time):
    phase = time/PERIOD
    t = phase*tau
    s = START + STRIDE*phase
    h = 85.4-2.65*cos(2*t-.65)
    # Balance over the stance foot, with a slight forward lean.
    v = 2.1*sin(t-.23)
    x,y,z = project(s,v,h)
    p = {'overcoat': rigid(x,y,z,-.048+.023*sin(t+.21)),
         'canopy': rigid(*project(s+7,v+2,h+112),-.046+.04*sin(t-.32)+.009*sin(2*t)),
         'shadow-shape': rigid(*project(s))}
    for side, off, prefix in [(-1,.50,'far'), (1,0,'near')]:
        for part, transform in zip(('thigh','calf','shoe'), leg((phase+off)%1,side,s,h)):
            p[f'{prefix}-{part}'] = transform
    # The free arm swings in opposition to the near foot.
    arm = -.39*cos(t-.35)
    shoulder = project(s+4,v+16,h+52)
    u = s + 4 + 29*sin(arm)
    ah = h + 52 - 29*cos(arm)
    elbow = project(u,v+18,ah)
    hand = project(u+28*sin(arm+.25),v+18,ah-28*cos(arm+.25))
    p['sleeve'] = bone(shoulder,elbow,29)
    p['cuff'] = bone(elbow,hand,28)
    return p


COLOURS = """
<linearGradient id="gabardine">
<stop stop-color="#ffc276"/><stop offset=".036" stop-color="#6a371f"/>
<stop offset=".14" stop-color="#211714"/><stop offset=".36" stop-color="#0b0b0f"/>
<stop offset=".74" stop-color="#111118"/><stop offset=".95" stop-color="#28212a"/>
<stop offset="1" stop-color="#815442"/></linearGradient>
<linearGradient id="wet-wool">
<stop stop-color="#8a5d3c"/><stop offset=".16" stop-color="#241918"/>
<stop offset=".52" stop-color="#090a0e"/><stop offset=".94" stop-color="#20191a"/>
<stop offset="1" stop-color="#c89461"/></linearGradient>
<radialGradient id="orange-silk" cx=".24" cy=".11" r=".96">
<stop stop-color="#ffeb9a"/><stop offset=".24" stop-color="#ffa525"/>
<stop offset=".47" stop-color="#ff6205"/><stop offset=".72" stop-color="#e94906"/>
<stop offset="1" stop-color="#852709"/></radialGradient>
<linearGradient id="drip" x2="0" y2="1"><stop stop-color="#ffb94f"/>
<stop offset="1" stop-color="#f64409" stop-opacity="0"/></linearGradient>
<linearGradient id="shade-on-road" x2="0" y2="1">
<stop stop-color="#08080c"/><stop offset="1" stop-color="#180d0b" stop-opacity="0"/></linearGradient>
<filter id="soft-focus" x="-40%" y="-40%" width="180%" height="180%">
<feGaussianBlur stdDeviation="1.12"/></filter>
<radialGradient id="watt">
<stop stop-color="#fff"/><stop offset=".1" stop-color="#fffcee"/>
<stop offset=".26" stop-color="#ffe7c2" stop-opacity=".76"/>
<stop offset="1" stop-color="#ff832b" stop-opacity="0"/></radialGradient>
"""

THIGH = """<path d="M-10 0Q-10 18-8 32L-9 42Q-4 49 7 45L10 8L8-4Z" fill="url(#wet-wool)"/>
<path d="M-7 35L5 41L-7 38M-4 39L8 37L7 40" fill="#342325"/>"""
CALF = """<path d="M-8-3L-7 9Q-6 26-6.4 35L-7 40Q0 44 7 40L6 33Q10 17 7 0Z" fill="url(#wet-wool)"/>
<path d="M-5 5L4 12L-5 8M-5 29L7 34L-6 31M-6 36L5 37L-6 38" fill="#493632" opacity=".59"/>"""
SHOE = """<path d="M-6-4H6L7 6Q1 8-17 7Q-20 3-14 1L-8 0Z" fill="#0b0b10"/>
<path d="M-17 5.6Q-11 7 6 5.7" fill="none" stroke="#916748" stroke-width="1.5"/>
<path d="M-17 3Q-16 1-9 1" fill="none" stroke="#ffcd86"/>"""
COAT = """<path d="M-15-51Q-25-43-29-18L-20-10L-5-21Z" fill="url(#gabardine)"/>
<path d="M-23-16L-26-36L-18-38L-12-20Z" fill="url(#wet-wool)"/>
<path d="M-22-27L-15-86" stroke="#171312" stroke-width="2"/>
<path d="M-9-61Q-23-59-21-46L-19-20L-27 18Q-23 21-15 20
L-12 17L-13 21Q3 26 26 20L22-8L20-44Q18-57 8-59Z" fill="url(#gabardine)"/>
<path d="M-14-49L4-28L-16-41M-11-17Q6-12 16-19Q10-10-11-17M-9 19L3-6L1 21Z"
 fill="#5b3e30" opacity=".34"/>
<path d="M-11-62Q-7-70 10-64L15-51L5-42L-9-45L-16-57Z" fill="url(#wet-wool)"/>
<path d="M-14-52L18-7" stroke="#090709" stroke-width="5"/>
<path d="M-16-52L16-7" stroke="#7a4b30" stroke-width=".9"/>
<rect x="1" y="-18" width="23" height="24" rx="3" fill="#150f10" stroke="#39261b"/>
<path d="M1-15H23V-9L12-6L1-9Z" fill="#32201b"/>
<path d="M12-7V-4" stroke="#e09042" stroke-width="2"/>
<path d="M-20-39L-18-21L-26 18" stroke="#ffc97a" opacity=".66" fill="none"/>
<path d="M-3 21L4-1L7 22" stroke="#3d2b28" stroke-width=".74" fill="none"/>"""
ARM = """<path d="M-7 1Q-3-9 6-3L8 9L7 22L8 26L4 32L-7 29L-7 8Z" fill="url(#wet-wool)"/>
<path d="M-4 19L6 23L-4 22" fill="#433032"/>"""
CUFF = """<path d="M-5 23Q-5 32-4 34L1 36L4 33L5 25Z" fill="#573424"/>
<path d="M-7-3Q-9 3-5 19L-6 26L6 27L8 9L7-1Z" fill="url(#wet-wool)"/>
<path d="M-5 22L5 23" stroke="#533b24"/>"""


def canopy(rng):
    """Seven wet nylon gores and curved ribs. Catchlights concentrate on the windward side."""
    rim = [(-68,42),(-60,47),(-37,55),(-6,58),(28,56),(53,50),(68,42)]
    s = 'M0 0Q-45-2-68 42'
    seams = []
    highlights = []
    for i, ((x,y),(u,v)) in enumerate(zip(rim,rim[1:])):
        s += f'Q{(x+u)/2} {(y+v)/2-3} {u} {v}'
        if i:
            k = x*.83
            seams.append(f'M0 0Q{k:.1f} 7 {x} {y}')
            highlights.append(f'M-1 0Q{k-1:.1f} 7 {x-1} {y}')
    s += 'Q49 2 0 0Z'
    specks = []
    for _ in range(103):
        x = rng.uniform(-57,52)
        y = rng.uniform(.009*x*x+3,41)
        specks.append(f'M{x:.1f} {y:.1f}v.6')
    return f"""<path d="M0-5V3" stroke="#1d1010" stroke-width="2"/>
<path d="{s}" fill="url(#orange-silk)" stroke="#ffc675" stroke-width=".85"/>
<path d="M0 0Q25 7 28 56Q43 51 53 50Q42 7 0 0Z" fill="#913100" opacity=".22"/>
<path d="M0 0Q-31 6-37 55L-60 47Q-48 8 0 0Z" fill="#ffc442" opacity=".21"/>
<g fill="none"><path d="{''.join(seams)}" stroke="#702704" stroke-width=".85"/>
<path d="{''.join(highlights)}" stroke="#ffd066" stroke-opacity=".57" stroke-width=".73"/>
<path d="M-68 42Q-45-2 0 0Q16 0 28 5" stroke="#fff1b7" stroke-width="1.25"/>
<path d="{''.join(specks)}" stroke-width=".83" stroke="#fff7c0" opacity=".69"/>
<path d="M-65 46v4M-60 47v6M53 50v3M68 42v8" stroke="#ffd49e" opacity=".72"/></g>"""


def splashes(rng):
    """One impact per planted heel. Each fan uses its own launch velocity and gravity."""
    css = """
.impact>*{animation-duration:PERIOD_SECONDS;animation-delay:var(--on);animation-iteration-count:infinite;
 animation-timing-function:linear;opacity:0}
.crest{animation-name:rise-out}
@keyframes rise-out{
 0%{opacity:0;transform:scale(.11,.06)}
 .44%{opacity:.84;transform:scale(.52,.71)}
 1.16%{opacity:.72;transform:scale(.91,1)}
 2.33%{opacity:.53;transform:scale(1.21,.56)}
 3.33%,100%{opacity:0;transform:scale(1.54,.04)}}
.ring-a{animation-name:pool}
.ring-b{animation-name:second-wave}
@keyframes pool{0%{opacity:.8;transform:scale(.08)}4%{opacity:.46}
 9%,100%{opacity:0;transform:scale(1.35)}}
@keyframes second-wave{0%,.67%{opacity:0;transform:scale(.08)}
 .8%{opacity:.8}6.6%,100%{opacity:0;transform:scale(1.1)}}
"""
    water = ['<ellipse class="ring-a" rx="33" ry="5.6" fill="none" stroke="#ffcf83" stroke-width="1.8"/>',
             '<ellipse class="ring-b" rx="30" ry="5" fill="none" stroke="#fff5ce" stroke-width="1.5"/>']
    water.append("""<g class="crest">
<path d="M-25-12Q-12 4-16-17Q-7-3-10-9L-5-3Q6 1 9-14Q9-2 19-10L18-6L29-13Q18-1 13 0Q1 5-16 0Z"
 fill="#ffb95f" opacity=".51"/>
<path d="M-29-13Q-16 2-8-1M-19-18Q-10-3-4-2M-3 1Q5-1 11-15M8-1Q18-3 29-15"
 fill="none" stroke="#fff1c3" stroke-width="1.5" stroke-linecap="round"/>
<ellipse rx="22" ry="2.6" fill="#ffe8ad"/></g>""")
    for i, (vx,vy) in enumerate([(-117,176),(88,204),(-144,132),(159,116),(21,153),(-61,238),(107,159)]):
        stamps = []
        for k in range(10):
            f = k/9
            t = 2*vy/981*f
            x, y = vx*t, .5*981*t*t-vy*t
            alpha = 0 if k in (0,9) else min(1,(1-f)*2.6)
            stamps.append(f"{t*100/DURATION:.3f}%{{transform:translate({x:.2f}px,{y:.2f}px) "
                          f"scale({.4+f:.2f});opacity:{alpha:.2f}}}")
        css += f'.jet{i}{{animation-name:spray{i}}}@keyframes spray{i}{{{"".join(stamps)}100%{{opacity:0}}}}\n'
        spray = ''.join(f'M{rng.uniform(-7,7):.1f} {rng.uniform(-5,6):.1f}l{vx/140:.1f} -1' for _ in range(6))
        water.append(f'<path class="jet{i}" d="{spray}" fill="none" stroke="#fff0c3" stroke-linecap="round" '
                     f'stroke-width="{rng.uniform(1.55,2.65):.2f}"/>')
    # The rain splash and concentric rings stay on the asphalt after the shoe lifts.
    impacts = []
    for i in range(STEPS):
        x,y,z = project(START + STRIDE*i/2 + 29, 8 if i%2==0 else -8)
        lag = (i*PERIOD/2-OFFSET+.018) % DURATION - DURATION
        impacts.append(f'<g class="impact" style="--on:{lag:.3f}s" transform="{rigid(x,y,z)}">'
                       + ''.join(water) + '</g>')
    return ''.join(impacts), css.replace("PERIOD_SECONDS", f"{DURATION:g}s")


def walker():
    rng = Random(2889)
    poses = [pose(i/20) for i in range(int(DURATION*20)+1)]
    rig = poses[int(OFFSET*20)]
    css = ''.join(track(name,[frame[name] for frame in poses]) for name in rig)

    def part(name, body):
        return f'<g class="{name}" transform="{rig[name]}">{body}</g>'

    shade = """<g opacity=".72" filter="url(#soft-focus)">
<ellipse rx="27" ry="4.5" fill="#120c0d"/>
<path d="M-13 0L-18 21L-15 32L-21 34L-22 67L-26 71L-29 108H27L28 65L23 40L19 38L22 31L12 1Z"
 fill="url(#shade-on-road)"/>
<path d="M-37 81L30 78L24 85L40 89H-25L-19 93H55L49 100L-38 107Z" fill="url(#drip)" opacity=".57"/></g>"""
    layers = [part('shadow-shape',shade)]
    for side in ('far','near'):
        for key,art in (('thigh',THIGH),('calf',CALF),('shoe',SHOE)):
            layers.append(part(f'{side}-{key}',art))
    layers += [part('overcoat',COAT),part('sleeve',ARM),part('cuff',CUFF),part('canopy',canopy(rng))]
    impacts, motion = splashes(rng)
    return ''.join(layers)+impacts, css+motion


CAR_DEFS = """<linearGradient id="enamel" x2="0" y2="1">
<stop stop-color="#f4b48a"/><stop offset=".08" stop-color="#76707b"/><stop offset=".21" stop-color="#243043"/>
<stop offset=".4" stop-color="#695047"/><stop offset=".5" stop-color="#414457"/>
<stop offset=".65" stop-color="#111821"/><stop offset="1" stop-color="#070a0e"/></linearGradient>
<linearGradient id="running-light" x2="0" y2="1">
<stop stop-color="#fffef4"/><stop offset=".19" stop-color="#ffdb9e" stop-opacity=".82"/>
<stop offset=".8" stop-color="#f59355" stop-opacity=".12"/><stop offset="1" stop-color="#e68543" stop-opacity="0"/></linearGradient>
<radialGradient id="headlamp"><stop stop-color="#fff"/><stop offset=".13" stop-color="#fbfdff"/>
<stop offset=".29" stop-color="#deecff" stop-opacity=".73"/>
<stop offset="1" stop-color="#9ebfff" stop-opacity="0"/></radialGradient>
<filter id="rain-haze" x="-30%" y="-30%" width="160%" height="160%" color-interpolation-filters="sRGB">
<feGaussianBlur stdDeviation="1.7"/></filter>"""


def sedan(rng, warm):
    lights = []
    for x,y in [(-69,-44),(18,-43)]:
        spots = ''.join(f'M{rng.uniform(-13,13):.1f} {rng.uniform(12,118):.1f}h{rng.uniform(2,17):.1f}' for _ in range(35))
        lights.append(f"""<g transform="translate({x} {y})" fill="url(#{'watt' if warm else 'headlamp'})">
<circle r="36"/><ellipse rx="59" ry="10"/><ellipse rx="83" ry="2"/>
<path d="M-8-2L8-4L6 3L-6 3Z" fill="#fff"/>
<g transform="translate(0 48)">
<path d="M-5 0L-20 152H14L6 0Z" fill="url(#running-light)" opacity=".67"/>
<path d="{spots}" stroke="#ffecbb" opacity=".78" stroke-width="1.7"/>
<ellipse cy="45" rx="12" ry="72" opacity=".7"/></g></g>""")
    return f"""<ellipse rx="102" ry="8" opacity=".59" fill="#040608"/>
<path d="M-76-38V-5Q-72 2-58-1L-54-21M8-28L10-2Q20 3 32-3L39-27M73-47V-14Q85-11 88-25V-43" fill="#07070b"/>
<path d="M-80-15Q-87-41-77-55L-57-65L-29-93Q6-104 47-97L78-69L91-59L91-28L78-24
Q78-56 65-50L39-36L33-11Z" fill="url(#enamel)" stroke="#84675b" stroke-width="1.3"/>
<path d="M-51-65L-28-88Q-3-95 35-92L41-66Z" fill="#141d29"/>
<path d="M-49-66L-26-89L3-91L-20-65Z" fill="#4d5864" opacity=".5"/>
<path d="M41-92L46-66L73-69L53-90Z" fill="#13151d"/>
<path d="M42-66L46-40L32-12L72-51L90-61" stroke="#f59c62" stroke-width="2" fill="none" opacity=".58"/>
<path d="M-59-41H8L1-25H-52Z" fill="#080b11"/><path d="M-71-18H24" stroke="#b2b2c1" opacity=".7" stroke-width="2"/>
<path d="M-54-38H2M-52-34H0M-50-30H-4M-68-54L29-53M-71-12H23" stroke="#8a7978" opacity=".47" stroke-width="1.7"/>
<path d="M-32-89L-28-94L38-95L41-93M47-62L74-65" stroke="#cac3af" opacity=".63" fill="none"/>
<path d="M50-89L53-65L58-40M78-65L78-51M32-11L50-25" stroke="#140f11" fill="none" stroke-width="2.8"/>
<ellipse cx="87" cy="-55" rx="4" ry="5" fill="#ff541c"/>
{''.join(lights)}"""


def traffic():
    rng = Random(646)
    cars = []
    css = []
    # Two lanes converge at a shared vanishing point. Project constant world velocity.
    for i,(offset, lane, width) in enumerate([(0,792,1),(-3.9,712,.94),(-7.2,792,1.03)]):
        frames = []
        for j in range(91):
            z = 1/(4.75-(4.75-lane/1010)*j/90)
            x,y = 1190-lane*z, 490+123*z
            frames.append(rigid(x,y,.99*z*width))
        name = f'car-{i}'
        css.append(track(name, frames, 10.8, offset-.68))
        start = frames[round((.68-offset)/10.8*90)]
        cars.append(f'<g class="{name}" transform="{start}" filter="url(#rain-haze)">{sedan(rng,i==1)}</g>')
    return ''.join(cars), ''.join(css)


def crossing():
    vehicles, auto = traffic()
    person, gait = walker()
    return COLOURS+CAR_DEFS, vehicles+person, auto+gait
