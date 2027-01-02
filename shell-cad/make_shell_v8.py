# 3D-printable shell v8 for GAMING-MOUSE-V1: v7 shape, plus side buttons, an on/off slider underneath and an opening for the charging light (board of 2026-12-31).
# The surface is our own set of curves below; no product surface is traced or imported.
# Run:  "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" make_shell_v8.py
# Axes: X = left(-)/right(+) from the mouse centre line, Y = 0 at the rear .. LENGTH at the front,
#       Z = 0 at the desk surface.  All mm.  Reads the KiCad board, never writes to it.
import os, re, math, time
import numpy as np
import FreeCAD as App, Part, MeshPart
from FreeCAD import Vector as V

# ============================ PARAMETERS ============================
# [M] = measurement / published figure, [A] = assumption, [B] = read from the board
LENGTH        = 118.3   # [A] overall length
PROFILE       = ((0, 8.0), (5, 15.2), (13.5, 24.3), (24, 31.7), (36, 36.9), (47, 38.9), (59, 38.7),
                 (66, 37.3), (72, 35.3), (80, 31.6), (89.7, 26.7), (100, 22.1), (109, 18.5), (118.3, 14.5))
                        # [A] (y, height) along the centre line, after the user's outline sketch. Kept 1-2 mm below the
                        #     sketch at the wheel, or the 24 mm wheel would be buried
FRONT_ROLL    = 2.0     # [A] radius of the front top edge
TAIL_Z        = 7.5     # [A] height of the tail tip
TAIL_SOLID    = 4.0     # [A] tail tip left solid up to about here (the hollow would fold over itself)
TAIL_IN       = 6.0     # [A] tail undercut at the desk
NOSE_Z        = 12.5    # [A] height of the nose tip
CHIN          = 5.5     # [A] nose undercut at the desk
REAR_W        = 62.2    # [A] widest outside width
REAR_ROUND    = 32.4    # [A] length of the rounded rear end; widest point is here
GRIP_W        = 58.4    # [A] narrowest outside width
GRIP_Y        = 56.0    # [A] narrowest point, from the rear
FRONT_W       = 59.6    # [A] outside width at the front
FRONT_FLARE_Y = 88.0    # [A] where the front flare reaches full width
FRONT_LEN     = 17.0    # [A] length over which the front sweeps back, seen from above
FRONT_P       = 2.2     # [A] front sweep: lower = more pointed
FRONT_Q       = 2.6     # [A] front corners: lower = rounder, higher = squarer
GROOVE_W      = 16.0    # [A] width of the channel the wheel sits in: the whole strip between the buttons
GROOVE_D      = 1.5     # [A] depth of that channel
GROOVE_REAR   = (80.0, 95.6)                # [A] starts behind the wheel with a straight step, up to here
GROOVE_FRONT  = (95.6, 105.0, 115.5)        # [A] in front of it: starts, full depth until, fades out
SECTION_N     = ((0, 2.2), (38, 2.35), (62, 2.8), (92, 3.8), (118, 4.0))  # [A] (y, squareness) of the cross-section
LEAN          = 1.0     # [A] sides tuck in this much at the bottom, from the grip forwards
LEAN_Z        = 15.0    # [A] height where the tuck ends
DISH          = 0.8     # [A] shallow finger groove on each main button
DISH_X        = 17.0    # [A] groove centre from the centre line
WALL          = 1.6     # [A] shell wall
BASE_T        = 1.6     # [A] base plate thickness
BOARD_FRONT   = 8.6     # [A] board front edge to the front tip of the shell
FRONT_POST_D  = 4.2     # [A] front standoffs, slimmer to clear the chin
POST_D        = 5.0     # [A] screw post / standoff diameter
PILOT_D       = 1.6     # [A] self-tapping pilot for M2
SCREW_D       = 2.4     # [A] M2 clearance hole
HEAD_D        = 4.4     # [A] M2 head counterbore diameter
HEAD_H        = 1.5     # [A] M2 head counterbore depth
PILOT_L       = 8.0     # [A] pilot depth in the rear shell posts
FOOT_T        = 0.8     # [A] PTFE feet thickness
LENS_RECESS   = 0.0     # [A] pocket under the lens; lowers the lens. gap = FOOT_T + BASE_T - LENS_RECESS
LENS_GAP_RANGE= (2.2, 2.6)  # [M] PixArt PAW3395 lens plane to surface, typical 2.4
LENS_TO_PCB   = 3.4     # [M] CRITICAL: lens reference plane to underside of the board. PixArt's PMW3389 drawing (same LM19-LSI lens): 7.40 - 1.60 - 2.40. Check with the real parts
SENSOR_OPEN   = (9.0, 12.0)  # [A] sensor opening X, Y. Replace with the lens datasheet's shape
USB_OPEN      = (12.8, 6.8) # [A] USB-C opening width, height (room for the cable's plastic grip)
USB_BODY      = (8.94, 7.3, 3.26)  # [A] USB-C socket width, depth, height
WHEEL_D       = 24.0    # [A] wheel diameter
WHEEL_W       = 6.0     # [A] wheel width
WHEEL_GRIPS   = 32      # [A] grip grooves around the rim
AXLE_HEX      = 1.6     # [A] axle, across flats. The encoder's hole is 1.72 in the Alps 3D model
AXLE_END      = 10.5    # [A] axle tip, right of the centre line: through the encoder
AXLE_STUB     = (3.2, 10.0) # [A] left axle end: diameter, and its tip from the centre line. It rests on the scroll click switch
CLICK_TOP     = 7.3     # [M] top of that switch's button above the board (from its part name, H7.3)
CLICK_TRAVEL  = 0.3     # [A] how far the axle's left end moves down for a scroll click
FORK          = (4.7, 6.3, 0.15, 1.6)  # [A] fork that guides the left axle end: from, to (left of the centre line), gap around the axle, prong width
WHEEL_CLR     = 1.0     # [A] clearance around the wheel
AXIS_H        = 9.0     # [M] Alps encoder shaft height above the board
ENC_TOP       = 12.6    # [M] Alps encoder top above the board (9 + 3.6)
BTN_GAP       = 0.5     # [A] split line between buttons and centre strip
EDGE_GAP      = (0.7, 2.0) # [A] button edge gap at the hinge / at the front (the front moves most when pressed)
HINGE_Y       = 66.0    # [A] main button hinge, from the rear
SEAM          = (0.5, 0.5)  # [A] groove across the back of the main buttons, where they bend: width, depth
BRIDGE        = (2.4, 4.0, 5.0)  # [A] hidden bridge that holds the strip's rear end: top and bottom below the top line, half width
STRIP_W       = 16.0    # [A] fixed strip between the buttons (centre to centre of the gaps)
SKIRT         = (5.7, 4.6) # [A] button edge depth below the top line, at the hinge / front
SW_BODY       = 6.5     # [M] main switch body height above the board (Omron D2F drawing: 1.5 + 5)
SW_H          = 7.35    # [M] its button when not pressed: the D2FC footprint file gives 7.35 max; it clicks at 7.0 +-0.3 (D2F drawing)
SW_BTN        = -1.95   # [M] its button is this far from the middle pin, towards pin 1 (COM)
PLUNGER_D     = 4.0     # [A] plunger post diameter
PLUNGER_GAP   = 0.1     # [A] air gap between plunger post and switch
HOOK_Y        = 94.0    # [A] centre of the two front snap hooks
HOOK_L        = 8.0     # [A] hook length
HOOK_T        = 1.2     # [A] hook thickness
LIGHT_D       = 1.9     # [A] light hole above the charging LED; takes a piece of clear 1.75 mm filament as a light pipe
LIGHT_X       = 5.9     # [A] its centre, right of the centre line (LED itself is at 6.2; this keeps clear of the button gap)
SIDE          = ((55.2, 21.6, 21.5), (75.0, 20.0, 16.5))  # [A] rear and front side buttons: middle y, height, height of the mounting pad
SIDE_SIZE     = (18.0, 5.4, 1.0)  # [A] their length, height, and how far they stand out
SIDE_TILT     = -4.0    # [A] degrees; negative slopes down towards the front
SIDE_GAP      = 0.35    # [A] gap around them
SIDE_IN       = (0.3, 2.2)    # [A] inside part: gap to the wall, thickness
SIDE_PAD      = 3.8     # [A] height of the mounting pad: has to fit between the base hook and the main button
SIDE_LEAF     = (1.0, 4.5)    # [A] bending strip at the outer end: thickness, length
SIDE_PEG      = (2.0, 2.3)    # [A] peg on the shell that holds each button, and its hole
SIDE_POST     = (3.4, 0.2)    # [A] arm that presses the switch: width, bottom above the board
SIDE_KNOB     = 23.95   # [M] tip of the side switches' knobs, left of the centre line, in their 3D model
PWR_LEVER     = (1.3, 0.35, 1.06, 0.8)  # [M] on/off switch lever in its 3D model: width, bottom and top above the board, offset from the middle
PWR_TRAVEL    = 2.0     # [A] room for the lever to move, end to end. The MSK12C02 datasheet (4.2) gives 1.6 +-0.2, so 1.8 at most
PWR_PAD       = (3.6, 6.0)  # [A] thumb pad in the bottom, across x along
PWR_X         = 22.5    # [A] pad centre, left of the centre line
PWR_FIT       = 0.2     # [A] gap around the sliding parts
DPI_SIZE      = (4.2, 6.0, 0.8)  # [A] DPI button: width, length, and how far it stands out
DPI_FIT       = 0.3     # [A] gap around it in its guide tube
DPI_RIM       = 1.0     # [A] rim at its lower end, so it can't fall out
DPI_SW        = 1.6     # [M] top of the DPI switch above the board, in its 3D model
TUBE_T        = 1.2     # [A] wall of its guide tube
TUBE_Z        = 11.2    # [A] lower end of the tube
BATTERY       = (26.0, 37.0, 6.0)  # [A] room for the battery: across, along, thick. A 502535 pack is 25.5 x 37 x 5.2 at most; never squeeze it
BATTERY_AT    = (-5.0, 45.5, 17.5) # [A] its middle (left of centre, away from the antenna), and its underside
RIB_T         = 2.0     # [A] ribs under the roof that the battery is taped to
MIN_FEATURE   = 1.2     # report anything thinner than this
# ====================================================================

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'v8'); os.makedirs(OUT, exist_ok=True)
PCB  = os.path.join(HERE, '..', 'GAMING-MOUSE-V1.kicad_pcb')
REPORT = []; T0 = time.time()
def stage(n): print('   [%5.1f s] %s' % (time.time()-T0, n), flush=True)
def say(*a):
    s = ' '.join(str(x) for x in a); REPORT.append(s); print(s, flush=True)

# ---------------------------- board data ----------------------------
def need(ok, what):
    if not ok: print('ERROR in %s: %s' % (os.path.normpath(PCB), what), flush=True); raise SystemExit(1)   # FreeCAD hides SystemExit's own text
def parse(s):
    st = [[]]
    for m in re.finditer(r'\(|\)|"((?:[^"\\]|\\.)*)"|[^\s()]+', s):
        t = m.group(0); need(m.group(1) is not None or '"' not in t, 'damaged file, a quote is not closed')
        if t == '(': st.append([])
        elif t == ')': need(len(st) > 1, 'damaged file, one bracket too many'); x = st.pop(); st[-1].append(x)
        else: st[-1].append(m.group(1) if m.group(1) is not None else t)
    need(len(st) == 1 and len(st[0]) == 1 and st[0][0][:1] == ['kicad_pcb'], 'this is not a complete KiCad board file')
    return st[0][0]
def g(n, k): return [x for x in n if isinstance(x, list) and x and x[0] == k]
need(os.path.isfile(PCB), 'file not found')
with open(PCB, encoding='utf8') as fh: root = parse(fh.read())
pts = [tuple(map(float, q[1:3])) for k in ('gr_line', 'gr_arc') for e in g(root, k) if ['layer', 'Edge.Cuts'] in e
       for w in ('start', 'end') for q in g(e, w)]
need(pts, 'the board has no outline (Edge.Cuts)')
X0, X1 = min(p[0] for p in pts), max(p[0] for p in pts); Y0, Y1 = min(p[1] for p in pts), max(p[1] for p in pts)
BW, BL = X1 - X0, Y1 - Y0
_t = [t for n in g(root, 'general') for t in g(n, 'thickness') if len(t) > 1]; need(_t, 'the board thickness is missing'); PCB_T = float(_t[0][1])
FP = {}
for f in g(root, 'footprint'):
    ref = next((p[2] for p in g(f, 'property') if p[1] == 'Reference'), None)
    a = [float(v) for v in next(iter(g(f, 'at')), [])[1:]]
    if len(a) > 1: FP[ref] = (a[0], a[1], math.radians(a[2]) if len(a) > 2 else 0.0, f)
_missing = [r for r in 'H1 H2 H3 H4 J1 U4 U7 D2 SW9 SW10 SW11 SW12 SW13 SW14 SW15 SW16'.split() if r not in FP]
need(not _missing, 'these parts are missing: ' + ', '.join(_missing))
def bxy(ref, lx=0.0, ly=0.0):
    """footprint-local point -> board mm from the rear-left corner (y towards the front)"""
    x, y, r, _ = FP[ref]
    return (x + lx*math.cos(r) + ly*math.sin(r) - X0, Y1 - (y - lx*math.sin(r) + ly*math.cos(r)))
def padmid(ref):
    p = [[float(v) for v in g(q, 'at')[0][1:3]] for q in g(FP[ref][3], 'pad')]
    return bxy(ref, (min(a[0] for a in p)+max(a[0] for a in p))/2, (min(a[1] for a in p)+max(a[1] for a in p))/2)
YB = LENGTH - BOARD_FRONT - BL                      # board rear edge in shell Y
def S(p): return (p[0] - BW/2, p[1] + YB)            # board -> shell XY
HOLES  = {h: bxy(h) for h in ('H1', 'H2', 'H3', 'H4')}
OPT    = bxy('U7', 5.35, 5.66)                       # optical centre is 5.35/5.66 from pin 1 (PixArt fig. 4)
USB    = bxy('J1', 0, 2.6)                           # socket face, from the footprint's body outline
ENC    = bxy('SW15'); WHEEL = (BW/2, ENC[1])         # wheel on the centre line, on the encoder axis
KEEP   = None
for z in g(root, 'zone'):
    if g(z, 'keepout'):
        q = [tuple(map(float, p[1:3])) for p in g(g(g(z, 'polygon')[0], 'pts')[0], 'xy')]
        KEEP = (min(p[0] for p in q)-X0, Y1-max(p[1] for p in q), max(p[0] for p in q)-X0, Y1-min(p[1] for p in q))

# ----------------------------- heights ------------------------------
Z_BASE0 = FOOT_T; Z_BASE1 = FOOT_T + BASE_T
LENS_GAP = Z_BASE1 - LENS_RECESS
Z_PCB0 = LENS_GAP + LENS_TO_PCB; Z_PCB1 = Z_PCB0 + PCB_T
say('Board %.1f x %.1f x %.1f; shell Y of board: %.1f .. %.1f' % (BW, BL, PCB_T, YB, YB+BL))
for k, p in [*HOLES.items(), ('U7 optical', OPT), ('USB face', USB), ('wheel', WHEEL)] + [(r, padmid(r)) for r in ('SW9','SW10','SW11','SW12','SW13','SW14')]:
    say('  %-10s board (%.2f, %.2f)' % (k, *p))
say('Lens-to-surface gap: feet %.2f + base %.2f - recess %.2f = %.2f (PixArt %.1f-%.1f) %s' % (FOOT_T, BASE_T, LENS_RECESS, LENS_GAP, *LENS_GAP_RANGE,
    'OK' if LENS_GAP_RANGE[0] <= LENS_GAP <= LENS_GAP_RANGE[1] else '*** OUT OF RANGE ***'))
say('Heights above desk: base top %.2f, board %.2f-%.2f' % (Z_BASE1, Z_PCB0, Z_PCB1))

# ---------------------------- outer shape ---------------------------
from scipy.interpolate import CubicSpline, PchipInterpolator
WY = WHEEL[1] + YB
def smooth(t): t = min(max(t, 0), 1); return t*t*t*(t*(6*t-15)+10)
_line = CubicSpline(*zip(*PROFILE))
_sec = PchipInterpolator(*zip(*SECTION_N))
def line_top(y): return float(_line(min(max(y, 0), LENGTH)))   # height along the centre line, without the front roll
def top(y):
    d = min(y, LENGTH)-(LENGTH-FRONT_ROLL)
    return line_top(y)-(FRONT_ROLL-math.sqrt(max(FRONT_ROLL**2-d*d, 0)) if d > 0 else 0)
def half_w(y):
    if y < REAR_ROUND: w = REAR_W/2*max(0, 1-((REAR_ROUND-max(y, 0))/REAR_ROUND)**2.2)**(1/2.2)
    elif y < GRIP_Y: w = REAR_W/2+(GRIP_W-REAR_W)/2*smooth((y-REAR_ROUND)/(GRIP_Y-REAR_ROUND))
    else: w = GRIP_W/2+(FRONT_W-GRIP_W)/2*smooth((y-GRIP_Y)/(FRONT_FLARE_Y-GRIP_Y))
    d = (min(y, LENGTH)-(LENGTH-FRONT_LEN))/FRONT_LEN
    return w*(1-d**FRONT_P)**(1/FRONT_Q) if d > 0 else w
NV = 25; SKIRT_EXTRA = 1.5
def section(y):
    """NV points, right bottom -> over the top -> left bottom, evenly spaced"""
    w, h, n = half_w(y), top(y)-Z_BASE1, float(_sec(y)); a = np.linspace(0, math.pi/2, 400)
    x = w*np.cos(a)**(2/n); z = Z_BASE1+h*np.sin(a)**(2/n); x[-1] = 0; z[0] = Z_BASE1
    f = np.clip((LEAN_Z-z)/(LEAN_Z-Z_BASE1), 0, 1); x -= LEAN*f*f*smooth((y-REAR_ROUND)/(GRIP_Y-REAR_ROUND))
    z -= DISH*np.exp(-((x-DISH_X)/6)**2)*smooth((y-HINGE_Y)/25)*np.clip((z-Z_BASE1)/h, 0, 1)**4
    s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]; q = np.linspace(0, s[-1], NV//2+1)
    x, z = np.interp(q, s, x), np.interp(q, s, z); z = np.r_[z, z[-2::-1]]
    nose = CHIN*np.clip((NOSE_Z-z)/NOSE_Z, 0, 1)**2.2*smooth((y-86)/28); tail = TAIL_IN*np.clip((TAIL_Z-z)/TAIL_Z, 0, 1)**2.0*(1-smooth(y/26))
    G = np.c_[np.r_[x, -x[-2::-1]], y-nose+tail, z]
    # run the sides on below the joint; they are trimmed flat afterwards, so edge ripple never reaches the part
    lo = [p+(p-q)*SKIRT_EXTRA/(q[2]-p[2]) for p, q in ((G[0], G[1]), (G[-1], G[-2]))]
    return np.vstack([lo[0], G, lo[1]])
_a = np.linspace(.15, math.pi/2, 11)                  # stations bunch up towards both rounded ends
STATIONS = np.r_[REAR_ROUND*(1-np.cos(_a)), np.linspace(REAR_ROUND, LENGTH-FRONT_LEN, 19)[1:],
    LENGTH-FRONT_LEN+FRONT_LEN*(1-np.linspace(1, 6.8/half_w(LENGTH-FRONT_LEN), 13)[1:]**FRONT_Q)**(1/FRONT_P)]   # ends inside the notch
GRID = np.array([section(y) for y in STATIONS])
def solid(G):
    """closed solid from a grid of points whose first/last rows are planar and whose sides lie on z = const"""
    s = Part.BSplineSurface(); s.interpolate([[V(*map(float, p)) for p in row] for row in G]); f = s.toShape()
    u0, u1, v0, v1 = s.bounds(); vm = s.parameter(V(*map(float, G[len(G)//2][len(G[0])//2])))[1]; ln = lambda p, q: Part.makeLine(V(*map(float, p)), V(*map(float, q)))
    fs = [s.toShape(u0, u1, v0, vm), s.toShape(u0, u1, vm, v1)]; a, b = s.vIso(v0).toShape(), s.vIso(v1).toShape()
    for u, row in ((u0, G[0]), (u1, G[-1])):           # end caps: level lines joining left and right halves
        c = s.uIso(u); p, q = c.toShape(v0, vm), c.toShape(vm, v1); best = None
        for w in (q, Part.Wire(q).reversed().Edges[0]):
            k = Part.makeRuledSurface(p, w)
            if best is None or k.Area < best.Area: best = k
        fs += best.Faces
    bot = Part.Face(Part.Wire(Part.__sortEdges__([a, b, ln(G[0][0], G[0][-1]), ln(G[-1][0], G[-1][-1])]))); fs.append(bot)
    sh = Part.makeShell(fs); sh.sewShape(); q = Part.makeSolid(sh)
    if q.Volume < 0: q.reverse()
    return q, bot
outer, _ = solid(GRID)
# inner surface: every grid point moved WALL inwards along the true surface normal
_s = Part.BSplineSurface(); _s.interpolate([[V(*map(float, p)) for p in row] for row in GRID]); IN = GRID.copy()
for i, row in enumerate(GRID):
    for j, p in enumerate(row):
        n = _s.normal(*_s.parameter(V(*map(float, p)))); c = V(-p[0], (60-p[1])*.6, 12-p[2]); n = n if n.dot(c) > 0 else n*-1
        d = np.array([n.x, n.y, n.z])
        if j in (0, len(row)-1): h = np.array([n.x, n.y, 0]); d = h/(h@h)      # bottom edge: slide level, keep the true wall thickness
        IN[i, j] = p+WALL*d
IN = IN[STATIONS >= TAIL_SOLID]                         # the cavity stops short of the narrow tail tip
inner, ib = solid(IN); inner = inner.fuse(ib.extrude(V(0, 0, -1)))
def box(x0, y0, z0, x1, y1, z1): return Part.makeBox(x1-x0, y1-y0, z1-z0, V(x0, y0, z0))
outer = outer.cut([box(-60, -20, -20, 60, LENGTH+20, Z_BASE1), box(-60, -20, -20, 60, STATIONS[0]+.12, 60), box(-60, STATIONS[-1]-.2, -20, 60, LENGTH+20, 60)])   # flat joint, clean tail and nose tips
inner = inner.cut(box(-60, -20, -20, 60, IN[0, :, 1].min()+1.0, 60)).cut(box(-60, IN[-1, :, 1].max()-.6, -20, 60, LENGTH+20, 60)).Solids[0]
BOTTOM = max((f for f in outer.Faces if f.BoundBox.ZLength < 1e-3 and abs(f.CenterOfMass.z-Z_BASE1) < 1e-3), key=lambda f: f.Area)
WALLS = outer.cut(inner)
say('Outer body valid %s, cavity valid %s' % (outer.isValid(), inner.isValid())); stage('outer shape')
def wall_x(y, z):                                      # inner wall position at a height
    e = Part.makeLine(V(0, y, z), V(60, y, z)).common(inner); return e.BoundBox.XMax
# ------------------------------ helpers -----------------------------
def cyl(p, d, z0, z1): return Part.makeCylinder(d/2, z1-z0, V(p[0], p[1], z0))
def ycyl(y, z, d, x0, x1): return Part.makeCylinder(d/2, x1-x0, V(x0, y, z), V(1, 0, 0))
def prism(poly, x0, x1): # poly in (y,z)
    return Part.Face(Part.makePolygon([V(x0, a, b) for a, b in poly+poly[:1]])).extrude(V(x1-x0, 0, 0))

# ------------------------------ top shell ---------------------------
shell = WALLS
adds = []
a0, a2 = GROOVE_REAR; b0, b1, b2 = GROOVE_FRONT
def groove(y):                                         # fades to 0.3 ABOVE the surface, so the cut crosses it cleanly
    return (GROOVE_D+.3)*(1 if y <= a2 else 1-smooth((y-b1)/(b2-b1)))-.3
def ribbon(d0, d1, y0, y1):                            # band that follows the top line, d0..d1 below the groove floor
    q = [(float(y), line_top(y)-groove(y)-d0) for y in np.linspace(y0, y1, 60)]; return q+[(y, z+d0-d1) for y, z in reversed(q)]
gw = GROOVE_W/2; ZONES = ((a0, b2),)
for y0, y1 in ZONES: adds.append(prism(ribbon(.05, WALL, y0+BTN_GAP/2, y1), -gw+BTN_GAP/2, gw-BTN_GAP/2).common(outer))   # channel floor
def under(d0, d1, y0, y1):                             # band d0..d1 below the top line
    q = [(float(y), line_top(y)-d0) for y in np.linspace(y0, y1, 12)]; return q+[(y, z+d0-d1) for y, z in reversed(q)]
bt, bb, bw = BRIDGE
for d0, d1, y0, y1 in ((bt, bb, HINGE_Y-4, a0+3), (WALL-.4, bb, HINGE_Y-4, HINGE_Y-1), (GROOVE_D+.3, bb, a0+.5, a0+3)):   # the buttons close over this bridge
    adds.append(prism(under(d0, d1, y0, y1), -bw, bw).common(outer))
dx, dy = S(padmid('SW13'))
def oblong(d, z0, z1):                                 # the DPI button's outline, d larger all round
    w, l = DPI_SIZE[0]/2+d, DPI_SIZE[1]/2+d; q = box(dx-w, dy-l+w, z0, dx+w, dy+l-w, z1)
    return q.fuse([cyl((dx, dy+k*(l-w)), 2*w, z0, z1) for k in (-1, 1)]).removeSplitter()
adds.append(oblong(DPI_FIT+TUBE_T, TUBE_Z, 60).common(prism(under(bt, 60, HINGE_Y-4, a0+3), -20, 20)))   # guide tube under the bridge
fx0, fx1, fg, fp = FORK; axz = Z_PCB1+AXIS_H; fr = AXLE_STUB[0]/2+fg
fork = box(-fx1, WY-fr-fp, axz-1.9, -fx0, WY+fr+fp, 60).common(prism(ribbon(WALL/2, 60, a0+1, b2), -20, 20))
fork = fork.cut([box(-20, WY-fr, 0, 0, WY+fr, axz), ycyl(WY, axz, 2*fr, -20, 0)]); adds.append(fork)     # open at the bottom: drops over the axle
bw_, bl_, bh_ = BATTERY; bx, by, bz = BATTERY_AT
for k in (-1, 0, 1):                                   # ribs the battery is taped to, with a stop at each side
    y = by+k*(bl_/2-5); adds.append(box(bx-bw_/2-1.5, y-RIB_T/2, bz+bh_, bx+bw_/2+1.5, y+RIB_T/2, 60).common(outer))
    for e in (-1, 1): x = bx+e*(bw_/2+.9); adds.append(box(x-.6, y-RIB_T/2, bz+bh_-3, x+.6, y+RIB_T/2, 60).common(outer))
for h in ('H1', 'H2'):                                 # rear posts hold the shell
    adds.append(cyl(S(HOLES[h]), POST_D, Z_PCB1, 60).common(outer))
hx = min(wall_x(HOOK_Y+d, 11.2) for d in (-HOOK_L/2, 0, HOOK_L/2))   # inner wall at the hooks
for s in (-1, 1):                                      # ledges the base hooks catch on
    f = Part.Face(Part.makePolygon([V(s*a, HOOK_Y-HOOK_L/2-1, b) for a, b in ((hx+.8, 8.6), (hx-1.25, 10.6), (hx-1.25, 11.8), (hx+.8, 11.8), (hx+.8, 8.6))]))
    adds.append(f.extrude(V(0, HOOK_L+2, 0)).common(outer))
shell = shell.fuse(adds).removeSplitter()
ux, uy = S(USB); uz = Z_PCB1 + USB_BODY[2]/2
cuts = [box(ux-USB_OPEN[0]/2, LENGTH-WALL-6, uz-USB_OPEN[1]/2, ux+USB_OPEN[0]/2, LENGTH+5, uz+USB_OPEN[1]/2)]
wz = Z_PCB1 + AXIS_H; wr = WHEEL_D/2 + WHEEL_CLR; ww = WHEEL_W/2 + WHEEL_CLR
cuts += [ycyl(WY, wz, 2*wr, -ww, ww), *[prism(ribbon(0, -30, y0, y1), -gw, gw) for y0, y1 in ZONES]]
for h in ('H1', 'H2'): cuts.append(cyl(S(HOLES[h]), PILOT_D, Z_PCB1-.1, Z_PCB1+PILOT_L))
ys = list(np.linspace(HINGE_Y, LENGTH+4, 24)); G = BTN_GAP/2
mix = lambda q, y: q[0]+(q[1]-q[0])*min(1, (y-HINGE_Y)/(LENGTH-HINGE_Y))
line = [(float(y), line_top(y)-mix(SKIRT, y)) for y in ys]
band = [(y, z+mix(EDGE_GAP, y)/2) for y, z in line] + [(y, z-mix(EDGE_GAP, y)/2) for y, z in reversed(line)]
above = [(y, z-G) for y, z in line] + [(LENGTH+4, 60.), (HINGE_Y, 60.)]
for s in (-1, 1):
    x0, x1 = sorted((s*(STRIP_W/2-G), s*50)); cuts.append(prism(band, x0, x1))          # edge gap
    x0, x1 = sorted((s*(STRIP_W/2-G), s*(STRIP_W/2+G))); cuts.append(prism([q for q in above if q[0] >= a0]+[(a0, 60.), (a0, line_top(a0)-mix(SKIRT, a0)-G)], x0, x1))  # beside the strip
deep = (WALL+bt)/2                                     # the gaps stop between the buttons and the bridge
cuts.append(prism(under(-9, deep, dy, a0+G), -G, G))                                # where the buttons meet
cuts.append(prism(under(-9, deep, a0-G, a0+G), -STRIP_W/2-G, STRIP_W/2+G))               # behind the strip
cuts.append(oblong(.5, 0, 60).common(prism(under(-9, deep, HINGE_Y-4, a0+3), -20, 20)))   # DPI button: wider between the moving main buttons
cuts.append(oblong(DPI_FIT, 0, 60))                                                       # and close-fitting in the bridge and tube
m = App.Matrix(); cz = Z_BASE1; slab = outer.common(box(-60, HINGE_Y-SEAM[0]/2, line_top(HINGE_Y)-SKIRT[0], 60, HINGE_Y+SEAM[0]/2, 60))
core = outer.common(box(-60, HINGE_Y-2, cz, 60, HINGE_Y+2, 60)); m.scale(1-2*SEAM[1]/GRIP_W, 1, 1-SEAM[1]/(line_top(HINGE_Y)-cz)); core.translate(V(0, 0, -cz)); core = core.transformGeometry(m); core.translate(V(0, 0, cz))
sx = DPI_SIZE[0]/2+.5+WALL; cuts += [slab.cut(core).common(box(min(s*sx, s*60), 0, 0, max(s*sx, s*60), LENGTH, 60)) for s in (-1, 1)]   # seam across the back; stops beside the DPI button, or a sliver would be left behind it
ly = S(bxy('D2'))[1]; cuts.append(cyl((LIGHT_X, ly), LIGHT_D, Z_PCB1+3, 60))          # charging light
sy = sorted(S(padmid(r))[1] for r in ('SW11', 'SW12'))                                     # side buttons: separate parts behind two openings
def side_button(c, y, end):
    """c: middle, y: its switch, end: -1 if it bends at the rear, 1 at the front"""
    L, H, out = SIDE_SIZE; gap, th = SIDE_IN; lt, ll = SIDE_LEAF; a = math.radians(SIDE_TILT)
    def pill(d, x):
        r = H/2+d; q = []
        for k, a0_ in ((1, -90), (-1, 90)): q += [(k*(L-H)/2+r*math.cos(math.radians(a0_+i*15)), r*math.sin(math.radians(a0_+i*15))) for i in range(13)]
        q = [V(x, c[0]+u*math.cos(a)-v*math.sin(a), c[1]+u*math.sin(a)+v*math.cos(a)) for u, v in q]; return Part.makePolygon(q+q[:1])
    moved = lambda s, x: (lambda q: (q.translate(V(x, 0, 0)), q)[1])(s.copy())
    layer = lambda g0, g1, tool: tool.common(moved(inner, g0)).cut(moved(inner, g1))       # follows the inside of the wall
    bar = lambda d, x0=-40, x1=-15: Part.Face(pill(d, x0)).extrude(V(x1-x0, 0, 0))
    face = Part.makeLoft([pill(0, -15), pill(0, -26.0), pill(-1.5, -31.0)], True, True).common(moved(outer, -out)).cut(moved(inner, gap+th))
    e = c[0]+end*L/2; ez = c[1]+math.sin(a)*end*L/2; span = lambda y0, y1, z0, z1: box(-40, min(y0, y1), z0, -20, max(y0, y1), z1)
    pz = c[2]; lz = min(ez, max(ez-1.5, pz)); p0 = e+end*(ll+1)                            # the front pad sits lower, clear of the main button's edge
    leaf = layer(gap, gap+lt, span(e-end*4, p0+end, lz-2, lz+2)); pad = layer(0, gap+th, span(p0, p0+end*5, pz-SIDE_PAD/2, pz+SIDE_PAD/2))
    peg = ycyl(p0+end*2.5, pz, SIDE_PEG[0], -40, -20); hole = ycyl(p0+end*2.5, pz, SIDE_PEG[1], -40, -20)
    w, b = SIDE_POST; arm = box(-26.4, y-w/2, Z_PCB1+b, -SIDE_KNOB-PLUNGER_GAP, y+w/2, c[1]).common(moved(inner, gap))
    mid = (SIDE[0][0]+SIDE[1][0])/2+end*.25; rim = bar(1.3).common(box(-60, min(mid, mid+end*50), 0, 0, max(mid, mid+end*50), 60))   # 0.5 between the two rims
    part = face.fuse([layer(gap, gap+lt, rim), leaf, pad.cut(hole), arm]).removeSplitter()
    return part, peg.common(outer).cut(moved(inner, gap+th)), bar(SIDE_GAP).common(WALLS)
SB = [side_button(SIDE[0], sy[0], -1), side_button(SIDE[1], sy[1], 1)]; cuts += [q[2] for q in SB]; side = Part.makeCompound([q[0] for q in SB])
def cut_all(s, tools):                                # one at a time, and proven: a combined cut can silently skip tools
    for i, c in enumerate(tools):
        s = s.cut(c); left = s.common(c).Volume
        if left > .01 or not s.isValid(): raise RuntimeError('cut %d failed, %.2f mm3 left' % (i, left))
    return s
top_shell = cut_all(shell, cuts); TOP_CUTS = list(cuts)
# plungers go on after the gap cuts, otherwise the edge gap slices them off the buttons
top_shell = top_shell.fuse([cyl(S(bxy(s, SW_BTN)), PLUNGER_D, Z_PCB1+SW_H+PLUNGER_GAP, 60).common(outer) for s in ('SW9', 'SW10')] + [q[1] for q in SB]).removeSplitter()
raised = outer.copy(); raised.translate(V(0, 0, DPI_SIZE[2]))
dpi = oblong(0, Z_PCB1+DPI_SW+.1, 60).common(raised).fuse(oblong(DPI_RIM, Z_PCB1+DPI_SW+.1, TUBE_Z-.4)).removeSplitter()
stage('top shell')

# -------------------------------- base ------------------------------
base = BOTTOM.extrude(V(0, 0, -BASE_T)); adds = []
for h in HOLES: adds.append(cyl(S(HOLES[h]), POST_D if h in ('H1', 'H2') else FRONT_POST_D, Z_BASE1-.2, Z_PCB0))
for s in (-1, 1):                                      # snap hooks
    xi = hx-1.25-.3-HOOK_T; xo = xi+HOOK_T
    pr = [(xi, Z_BASE1-.2), (xo, Z_BASE1-.2), (xo, 12.0), (xo+1.1, 12.0), (xo, 14.0), (xi, 14.0)]
    adds.append(Part.Face(Part.makePolygon([V(s*a, HOOK_Y-HOOK_L/2, b) for a, b in pr+pr[:1]])).extrude(V(0, HOOK_L, 0)))
base = base.fuse(adds).removeSplitter()
ox, oy = S(OPT); cuts = [box(ox-SENSOR_OPEN[0]/2, oy-SENSOR_OPEN[1]/2, 0, ox+SENSOR_OPEN[0]/2, oy+SENSOR_OPEN[1]/2, Z_BASE1+1)]
for h in ('H1', 'H2'): cuts += [cyl(S(HOLES[h]), SCREW_D, 0, 20), cyl(S(HOLES[h]), HEAD_D, 0, Z_BASE0+HEAD_H)]
for h in ('H3', 'H4'): cuts.append(cyl(S(HOLES[h]), PILOT_D, Z_BASE0+MIN_FEATURE, 20))
_, py = S(bxy('SW16'))                                # on/off slider: clips around the board's left edge and shows in the bottom
def make_slider():
    lw, l0, l1, off = PWR_LEVER; f = PWR_FIT; y = py-off; e = -BW/2; pw, pl = PWR_PAD; tip = S(bxy('SW16', 0, 2.85))[0]
    pad = box(-PWR_X-pw/2, y-pl/2, Z_BASE0+.1, -PWR_X+pw/2, y+pl/2, Z_BASE1+.5)
    for k in (-1.5, 0, 1.5): pad = pad.cut(ycyl(y+k, Z_BASE0+.1, .8, -PWR_X-pw, -PWR_X+pw))      # grip
    plate = box(-PWR_X-pw/2-1.2, y-pl/2-PWR_TRAVEL-.6, Z_BASE1+.1, -PWR_X+pw/2+1.2, y+pl/2+PWR_TRAVEL+.6, Z_BASE1+1.5)   # wider than the slot: can't fall out
    block = box(e+.4, y-pl/2, Z_BASE1+.1, -PWR_X+pw/2, y+pl/2, Z_PCB0-2*f)                        # just under the board: can't lift
    arm = box(e-2.2, y-2.3, Z_BASE1+.1, e-1.5*f, y+2.3, Z_PCB1+2.0)
    foot = box(e-2.2, y-2.3, Z_BASE1+.1, -PWR_X, y+2.3, Z_BASE1+1.5)
    lip = box(e-1.5*f-.1, y-2.3, Z_PCB1+f, tip+1.25, y+2.3, Z_PCB1+2.0)                            # over the board's edge
    notch = box(e-5, y-lw/2-f/2, Z_PCB1+l0-f-.01, e+5, y+lw/2+f/2, 60).common(box(tip-.4, -99, 0, 0, 200, 60))
    return pad.fuse([plate, block, arm, foot, lip]).cut(notch).removeSplitter()
slider = make_slider(); sl = PWR_PAD[1]+PWR_TRAVEL+2*PWR_FIT; sw = PWR_PAD[0]+2*PWR_FIT
cuts.append(box(-PWR_X-sw/2, py-sl/2, 0, -PWR_X+sw/2, py+sl/2, Z_BASE1+1))
base = base.cut(cuts).removeSplitter()

stage('base')
# ----------------------- board and stand-in parts -------------------
bs = Part.Shape(); bs.read(os.path.join(HERE, 'board-routed.step')); bs.translate(V(-BW/2, YB, Z_PCB0))
def at(ref_or_pt, w, l, z0, z1):
    x, y = S(padmid(ref_or_pt) if isinstance(ref_or_pt, str) else ref_or_pt); return box(x-w/2, y-l/2, z0, x+w/2, y+l/2, z1)
P = {}
for r in ('SW9', 'SW10'): P[r+' main switch'] = at(r, 5.8, 12.8, Z_PCB1, Z_PCB1+SW_BODY).fuse(at(bxy(r, SW_BTN), 2.9, 1.2, Z_PCB1+SW_BODY-.5, Z_PCB1+SW_H))   # [M] D2F drawing
P['SW13 DPI switch'] = at('SW13', 4.0, 3.0, Z_PCB1, Z_PCB1+1.6)                                                         # [A]
P['J1 USB-C'] = box(ux-USB_BODY[0]/2, uy-USB_BODY[1], Z_PCB1, ux+USB_BODY[0]/2, uy, Z_PCB1+USB_BODY[2])
P['SW15 encoder'] = box(28.8-BW/2, WY-5.4, Z_PCB1, 34.9-BW/2, WY+5.4, Z_PCB1+ENC_TOP)                                      # [M] Alps drawing
P['U7 sensor'] = at((OPT[0], OPT[1]), 10.9, 16.2, Z_PCB1, Z_PCB1+3.0)                                                   # [A] height
P['U7 lens'] = cyl(S(OPT), 19.0, LENS_GAP, Z_PCB0)                                                                      # [A] LM19-LSI
P['U4 MCU'] = at(bxy('U4'), 15.5, 10.5, Z_PCB1, Z_PCB1+2.06)
P['battery space'] = box(bx-bw_/2, by-bl_/2, bz, bx+bw_/2, by+bl_/2, bz+bh_)
P['DPI button'] = dpi; P['side buttons'] = side; P['power slider'] = slider
def make_wheel():
    h = WHEEL_W/2; rim = ycyl(WY, wz, WHEEL_D, -h, h); rim = rim.makeChamfer(.7, [e for e in rim.Edges if e.Curve.TypeId == 'Part::GeomCircle'])
    for i in range(WHEEL_GRIPS):                       # grooves across the rim
        a = 2*math.pi*i/WHEEL_GRIPS; rim = rim.cut(ycyl(WY+math.cos(a)*(WHEEL_D/2+.2), wz+math.sin(a)*(WHEEL_D/2+.2), 1.5, -h-1, h+1))
    for s in (-1, 1):                                  # hollow on each side, around the hub
        x0, x1 = sorted((s*(h-1.6), s*(h+1))); rim = rim.cut(ycyl(WY, wz, WHEEL_D-5, x0, x1).cut(ycyl(WY, wz, 6.0, x0-1, x1+1)))
    r = AXLE_HEX/math.sqrt(3); pts = [V(h-1, WY+r*math.sin(k*math.pi/3), wz+r*math.cos(k*math.pi/3)) for k in range(7)]
    axle = Part.Face(Part.makePolygon(pts)).extrude(V(AXLE_END-h+1, 0, 0))
    return rim.fuse([axle, ycyl(WY, wz, AXLE_STUB[0], -AXLE_STUB[1], -h+1)]).removeSplitter()
wheel = P['wheel'] = make_wheel()
allp = dict(P)
for i, s in enumerate(bs.Solids):
    b = s.BoundBox; c = b.Center; n = 'board.step solid %d @board(%.1f,%.1f)' % (i, c.x+BW/2, c.y-YB)
    allp['PCB' if b.XLength > 40 else n] = s

# ------------------------------- checks -----------------------------
say('\nSOLIDS (1 each expected): top %d (valid %s), base %d (valid %s), wheel %d (valid %s), slider %d (valid %s), side buttons %d of 2 (valid %s), DPI button %d (valid %s)' % (len(top_shell.Solids), top_shell.isValid(), len(base.Solids), base.isValid(), len(wheel.Solids), wheel.isValid(), len(slider.Solids), slider.isValid(), len(side.Solids), side.isValid(), len(dpi.Solids), dpi.isValid()))
say('Outer size: %.2f x %.2f x %.2f (height incl. feet %.2f)' % (top_shell.BoundBox.XLength, top_shell.BoundBox.YLength, top_shell.BoundBox.ZLength, top_shell.BoundBox.ZMax))
say('\nOVERLAPS (volume mm3):'); bad = 0
v = top_shell.common(base).Volume
if v > 1e-3: say('  top shell / base: %.3f' % v); bad += 1
for m, t in (('top shell', top_shell), ('base', base)):
    # everything at once first (fast); only name the parts one by one if something touches
    if t.common(Part.makeCompound(list(allp.values()))).Volume < 1e-3: continue
    for n, s in allp.items():
        v = s.common(t).Volume
        if v > 1e-3: say('  %s / %s: %.3f' % (n, m, v)); bad += 1
pcb_ = allp['PCB']
for n in ('DPI button', 'side buttons', 'battery space'):
    for m, o in allp.items():
        if m not in P:
            v = o.common(P[n]).Volume
            if v > 1e-3: say('  %s / %s: %.3f' % (m, n, v)); bad += 1
for n, s in allp.items():                              # the axle passes through the real encoder model
    if n != 'wheel' and n not in P:
        v = s.common(wheel).Volume
        if v > 1e-3: say('  %s / wheel: %.3f' % (n, v)); bad += 1
click = wheel.copy(); click.rotate(V(7.7, WY, wz), V(0, 1, 0), -math.degrees(math.atan(CLICK_TRAVEL/(7.7+8.8))))   # scroll click: the left end goes down
low = click.common(box(-9.3, WY-5, 0, -8.3, WY+5, 60)).BoundBox.ZMin-wheel.common(box(-9.3, WY-5, 0, -8.3, WY+5, 60)).BoundBox.ZMin
if not -CLICK_TRAVEL*1.1 < low < -CLICK_TRAVEL*.9: say('  scroll click check is wrong: the axle moved %+.2f' % low); bad += 1
for n, o in (('top shell', top_shell), ('board', pcb_), ('base', base)):
    v = click.common(o).Volume
    if v > 1e-3: say('  wheel clicked / %s: %.3f' % (n, v)); bad += 1
for i, (n, o) in enumerate(P.items()):                 # the separate parts against each other
    if n in ('wheel', 'DPI button', 'side buttons', 'power slider', 'battery space'):
        for n2, o2 in list(P.items())[i+1:]:
            v = o.common(o2).Volume
            if v > 1e-3: say('  %s / %s: %.3f' % (n, n2, v)); bad += 1
real = Part.makeCompound([s for n, s in allp.items() if n not in P and not (abs(s.BoundBox.XMin-S(bxy('SW16', 0, 2.85))[0]) < .1)])   # all but the lever, which moves too
for d in (-PWR_TRAVEL/2, 0, PWR_TRAVEL/2):              # the slider at both ends and in the middle
    q = slider.copy(); q.translate(V(0, PWR_LEVER[3]+d, 0))
    for n, o in (('board', real), ('base', base), ('top shell', top_shell), ('wheel', wheel)):
        v = q.common(o).Volume
        if v > 1e-3: say('  power slider at %+.1f / %s: %.3f' % (d, n, v)); bad += 1
lever = min(bs.Solids, key=lambda q: abs(q.BoundBox.XMin-S(bxy('SW16', 0, 2.85))[0])+abs(q.BoundBox.Center.y-(py-PWR_LEVER[3])))
v = slider.common(lever).Volume                        # the slider is drawn where its notch meets the lever
if v > 1e-3: say('  power slider / switch lever: %.3f' % v); bad += 1
say('  none' if not bad else '  %d overlap(s)' % bad)
say('\nSMALLEST GAPS (mm):')
pcb = allp['PCB']
for n in ['SW9 main switch','SW10 main switch','SW13 DPI switch','J1 USB-C','SW15 encoder','U7 sensor','U4 MCU','wheel','battery space','DPI button','power slider','side buttons']:
    say('  %-20s to top shell %.2f' % (n, P[n].distToShape(top_shell)[0]))
say('  lens stand-in to base %.2f (0 = rests on it), to standoffs/hooks clear' % P['U7 lens'].distToShape(base)[0])
b = pcb.BoundBox
for n, x0 in (('left', -BW/2), ('right', BW/2-3)):
    say('  board %-5s edge to wall %.2f' % (n, pcb.common(box(x0, YB+4, 0, x0+3, YB+BL-10, 30)).distToShape(WALLS)[0]))
say('  board to wall anywhere %.2f; rear %.2f' % (pcb.distToShape(WALLS)[0], pcb.common(box(-5, YB, 0, 5, YB+3, 30)).distToShape(WALLS)[0]))
for r in ('SW11', 'SW12'):
    q = [s for n, s in allp.items() if n.startswith('board.step') and abs(s.BoundBox.Center.x+BW/2-2) < 1.5 and abs(s.BoundBox.Center.y-YB-bxy(r)[1]) < 1]
    if q: say('  %s side switch to its button %.2f' % (r, min(s.distToShape(side)[0] for s in q)))
sbg = SB[0][0].distToShape(SB[1][0])[0]; say('  side buttons to each other %.2f%s' % (sbg, '' if sbg > .3 else '  <-- THEY TOUCH'))
say('  wheel to PCB slot %.2f, wheel to base %.2f' % (P['wheel'].distToShape(pcb)[0], P['wheel'].distToShape(base)[0]))
sc = min((s for n, s in allp.items() if n not in P and n != 'PCB'), key=lambda q: abs(q.BoundBox.Center.x-S(padmid('SW14'))[0])+abs(q.BoundBox.Center.y-S(padmid('SW14'))[1]))
say('  wheel axle to the scroll click switch %.2f' % wheel.distToShape(sc)[0])
rim = lambda s, x: Part.makeLine(V(x, dy, Z_PCB1+DPI_SW), V(x, dy, 40)).common(s).BoundBox; x = dx+DPI_SIZE[0]/2+.7   # measured where the rim sits under the tube
say('  DPI button to its switch %.2f, its rim to the guide tube %.2f' % (dpi.BoundBox.ZMin-(Z_PCB1+DPI_SW), rim(top_shell, x).ZMin-rim(dpi, x).ZMax))
say('  battery space to the parts on the board %.2f' % min(s.distToShape(P['battery space'])[0] for n, s in allp.items() if n not in P))
say('  wheel axle in the encoder hole: %.2f across flats in 1.72' % AXLE_HEX)
say('  wheel above the shell: %.2f straight up, %.2f measured square to the slope' % (wz+WHEEL_D/2-top(WY), WHEEL_D/2-min(math.hypot(y-WY, top(y)-wz) for y in np.linspace(WY-15, WY+15, 301))))
say('  shell above the USB opening, thinnest: %.2f' % min(Part.makeLine(V(x, y, uz), V(x, y, 40)).common(top_shell).Length for x in (-6, 0, 6) for y in np.arange(LENGTH-6, top_shell.BoundBox.YMax-.3, .25)))
say('  power slider to the switch lever %.2f' % slider.distToShape(lever)[0])
say('  power slider to base %.2f, to board %.2f, pad above the desk %.2f' % (slider.distToShape(base)[0], slider.distToShape(pcb)[0], slider.BoundBox.ZMin))
say('  hook overlap on ledge %.2f' % (xo+1.1-(hx-1.25)))
if KEEP:
    k = box(KEEP[0]-BW/2, KEEP[1]+YB, 0, KEEP[2]-BW/2, KEEP[3]+YB, 60)
    say('\nANTENNA keep-out: board x %.1f-%.1f, y %.1f-%.1f = %s side, shell Y %.1f-%.1f' % (KEEP[0], KEEP[2], KEEP[1], KEEP[3], 'RIGHT' if KEEP[0] > BW/2 else 'LEFT', KEEP[1]+YB, KEEP[3]+YB))
    say('  battery space to keep-out %.2f' % P['battery space'].distToShape(k)[0])
    for h in HOLES: say('  %s screw post to keep-out %.2f' % (h, cyl(S(HOLES[h]), POST_D, 1, 20).distToShape(k)[0]))

def mesh(s, tol=.03): return MeshPart.meshFromShape(Shape=s.copy(), LinearDeflection=tol, AngularDeflection=.15 if tol < .1 else .3, Relative=False)
def clean_mesh(s):                                     # finer and finer until no triangles cross
    for tol, ang in ((.03, .15), (.02, .2), (.02, .1), (.01, .15)):
        m = MeshPart.meshFromShape(Shape=s.copy(), LinearDeflection=tol, AngularDeflection=ang, Relative=False)
        if m.isSolid() and not m.hasSelfIntersections(): break
    return m
MT, MB, MW, MS, MC, MD = [clean_mesh(q) for q in (top_shell, base, wheel, slider, side, dpi)]
def tris(m): return np.array([[p for p in f.Points] for f in m.Facets], float)
def thickness(T, name, near_cuts=None, seed=1, n=6000):
    """ray from random surface points, inwards along the normal, to the opposite face"""
    rng = np.random.default_rng(seed); a, e1, e2 = T[:, 0], T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]
    N = np.cross(e1, e2); A = np.linalg.norm(N, axis=1); ok = A > 1e-9; a, e1, e2, N, A = a[ok], e1[ok], e2[ok], N[ok], A[ok]; N /= A[:, None]
    i = np.r_[rng.choice(len(A), n, p=A/A.sum()), np.where(A > .02)[0][:6000]]; u, v = rng.random((2, len(i))); f = u+v > 1; u[f], v[f] = 1-u[f], 1-v[f]
    O = a[i]+u[:, None]*e1[i]+v[:, None]*e2[i]; D = -N[i]; O = O+D*1e-4; out = np.full(len(i), np.inf)
    o = np.lexsort((O[:, 2]//6, O[:, 1]//6, O[:, 0]//6)); O, D = O[o], D[o]          # neighbours together
    lo, hi = T[ok].min(1), T[ok].max(1); R = 8.0; aa, ee1, ee2, NN = a, e1, e2, N        # only walls thinner than R matter
    for j in range(0, len(i), 100):
        c0, c1 = O[j:j+100].min(0)-R, O[j:j+100].max(0)+R; near = ((hi >= c0) & (lo <= c1)).all(1); a, e1, e2, N = aa[near], ee1[near], ee2[near], NN[near]
        d, o = D[j:j+100, None], O[j:j+100, None]; h = np.cross(d, e2[None]); q = (e1[None]*h).sum(2)
        with np.errstate(all='ignore'):
            w = o-a[None]; U = (w*h).sum(2)/q; Q = np.cross(w, e1[None]); W = (d*Q).sum(2)/q; t = (e2[None]*Q).sum(2)/q
            t = np.where((np.abs(q) > 1e-12) & (U >= 0) & (W >= 0) & (U+W <= 1) & (t > 1e-3), t, np.inf)
        k = t.argmin(1); d1 = t.min(1); opp = np.abs((N[k]*D[j:j+100]).sum(1)) > .85   # surfaces within ~30 deg of parallel; sharp edges are not walls
        out[j:j+100] = np.where(opp, d1, np.nan)
    out[out > R] = R; ok = np.isfinite(out); O, out = O[ok], out[ok]; thin = out < MIN_FEATURE-.02; say('  %s: median %.2f, 1st percentile %.2f, minimum %.2f; %.1f%% of samples under %.1f' % (name, np.median(out), np.percentile(out, 1), out.min(), 100*thin.mean(), MIN_FEATURE))
    if near_cuts is not None and thin.any():          # a cut through a sloping wall leaves a sharp rim; that is not a thin wall
        far = [min(Part.Vertex(V(*map(float, q))).distToShape(c)[0] for c in near_cuts) for q in O[thin]]; say('     farthest thin spot from a button gap, seam or opening: %.2f mm%s' % (max(far), ' (sharp rims beside the cuts)' if max(far) < WALL else '  <-- A THIN WALL'))
    cells = {}
    for p, t in zip(O[thin], out[thin]): cells.setdefault(tuple((np.round(p/6)*6).astype(int)), []).append(t)
    for c, t in sorted(cells.items(), key=lambda z: min(z[1]))[:14]: say('     thin near X%+d Y%d Z%d: %.2f (%d samples)' % (*c, min(t), len(t)))
stage('gaps and overlaps'); say('\nWALL THICKNESS (sampled, between facing surfaces):'); thickness(tris(MT), 'top shell', TOP_CUTS); thickness(tris(MB), 'base')

stage('thickness')
# ------------------------------- outputs ----------------------------
doc = App.newDocument('shell')
def put(n, s): o = doc.addObject('Part::Feature', n); o.Shape = s; return o
put('top_shell', top_shell); put('base', base); put('board', bs)
for n, s in P.items(): put('standin_'+re.sub(r'\W+', '_', n), s)
if KEEP: put('MARK_antenna_keepout', box(KEEP[0]-BW/2, KEEP[1]+YB, Z_PCB1, KEEP[2]-BW/2, KEEP[3]+YB, Z_PCB1+3))
doc.recompute(); doc.saveAs(os.path.join(OUT, 'shell.FCStd'))
top_shell.exportStep(os.path.join(OUT, 'top_shell.step')); base.exportStep(os.path.join(OUT, 'base.step')); wheel.exportStep(os.path.join(OUT, 'wheel.step')); slider.exportStep(os.path.join(OUT, 'power_slider.step')); side.exportStep(os.path.join(OUT, 'side_buttons.step')); dpi.exportStep(os.path.join(OUT, 'dpi_button.step'))
MT.write(os.path.join(OUT, 'top_shell.stl')); MB.write(os.path.join(OUT, 'base.stl')); MW.write(os.path.join(OUT, 'wheel.stl')); MS.write(os.path.join(OUT, 'power_slider.stl')); MC.write(os.path.join(OUT, 'side_buttons.stl')); MD.write(os.path.join(OUT, 'dpi_button.stl'))
say('\nSTL watertight: top %s, base %s, wheel %s, slider %s, side buttons %s, DPI button %s' % tuple(m.isSolid() for m in (MT, MB, MW, MS, MC, MD)))
say('STL self-intersections: top %s, base %s, wheel %s, slider %s, side buttons %s, DPI button %s' % tuple(m.hasSelfIntersections() for m in (MT, MB, MW, MS, MC, MD)))
say('Volume, STEP / STL: top %.0f / %.0f, base %.0f / %.0f mm3' % (top_shell.Volume, MT.Volume, base.Volume, MB.Volume))

stage('files written')
# ------------------------------- preview ----------------------------
from PIL import Image, ImageDraw
def render(items, az, el, W=900, H=620, scale=6.2):
    """items: (triangles, rgb, alpha); painter-free z-buffer, translucent layers blended on top"""
    a, e = math.radians(az), math.radians(el); f = np.array([math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)])
    r = np.array([-math.sin(a), math.cos(a), 0]); u = np.cross(f, r); C = np.array([0, LENGTH/2, 17]); L = f*.6+u*.6+r*.35; L /= np.linalg.norm(L)
    img = np.full((H, W, 3), 248.); zb = np.full((H, W), -1e9)
    for T, col, al in sorted(items, key=lambda q: -q[2]):
        N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n = np.linalg.norm(N, axis=1); T = T[n > 1e-9]; N = N[n > 1e-9]/n[n > 1e-9][:, None]
        keep = N@f > 0; T, N = T[keep], N[keep]; q = T-C; px = W/2+scale*(q@r); py = H/2-scale*(q@u); pz = q@f; lz = zb.copy(); li = np.zeros((H, W, 3)); hit = np.zeros((H, W), bool)
        sh = .45+.55*np.clip(N@L, 0, 1)
        ar = .5*np.abs((px[:, 1]-px[:, 0])*(py[:, 2]-py[:, 0])-(px[:, 2]-px[:, 0])*(py[:, 1]-py[:, 0]))
        i = np.repeat(np.arange(len(T)), np.ceil(ar*10).astype(int)+2); rng = np.random.default_rng(0); a1, b1 = rng.random((2, len(i)), dtype=np.float32); w = a1+b1 > 1; a1[w], b1[w] = 1-a1[w], 1-b1[w]
        P3 = lambda c: c[i, 0]+a1*(c[i, 1]-c[i, 0])+b1*(c[i, 2]-c[i, 0])
        ix, iy, iz = np.rint(P3(px)).astype(int), np.rint(P3(py)).astype(int), P3(pz); k = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H); ix, iy, iz, i = ix[k], iy[k], iz[k], i[k]
        o = np.argsort(iz); ix, iy, iz, i = ix[o], iy[o], iz[o], i[o]; best = np.full(H*W, -1); best[iy*W+ix] = np.arange(len(o)); best = best.reshape(H, W); hit = best >= 0
        hit[hit] = iz[best[hit]] > zb[hit]; lz[hit] = iz[best[hit]]; li[hit] = np.array(col)*sh[i[best[hit]]][:, None]
        img[hit] = al*li[hit]+(1-al)*img[hit]
        if al == 1: zb = lz
    return Image.fromarray(img.clip(0, 255).astype('uint8'))
DARK = ('DPI button', 'side buttons', 'power slider', 'wheel'); TT, TB = tris(MT), tris(MB); BD = tris(mesh(bs, .3)); ST = [(tris(mesh(s, .2)), (70, 75, 85) if n in DARK else (190, 150, 60), 1) for n, s in P.items()]
SH = (120, 160, 205); BC = (90, 95, 105); GR = (40, 130, 80)
views = [('Left side: side buttons, light hole', render([(TT, SH, 1), (TB, BC, 1)]+ST[-4:], 150, 30)),
         ('Shell see-through, board inside', render([(TT, SH, .35), (TB, BC, 1), (BD, GR, 1)]+ST, 145, 32)),
         ('From above, see-through (front at the right)', render([(TT, SH, .35), (TB, BC, 1), (BD, GR, 1)]+ST, 0, 89.9)),
         ('Side (front at the right)', render([(TT, SH, 1), (TB, BC, 1)]+ST[-4:], 0, 0)),
         ('Front', render([(TT, SH, 1), (TB, BC, 1)]+ST, 90, 6)), ('From below: on/off slider, sensor opening', render([(TT, SH, 1), (TB, (150, 155, 165), 1)]+ST[-4:], 150, -50)),]
sheet = Image.new('RGB', (1800, 1860), 'white'); dr = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(views): sheet.paste(im, (900*(i % 2), 620*(i//2))); dr.text((900*(i % 2)+15, 620*(i//2)+12), n, fill=(20, 20, 20), font_size=24)
sheet.save(os.path.join(OUT, 'preview.png'))
with open(os.path.join(OUT, 'check_report.txt'), 'w', encoding='utf8') as fh: fh.write('\n'.join(REPORT)+'\n')
stage('done')
