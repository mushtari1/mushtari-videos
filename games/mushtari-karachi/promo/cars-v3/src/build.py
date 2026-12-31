# Needs: bpy 5.x as a Python module, numpy, PyMCubes (marching cubes). Run: python build.py <id> fq,side,rq white,silver,black
# Build one v2 car in Blender (bpy module): SDF body -> marching cubes -> materials/gaps -> wheels -> renders + game export.
# usage: python build.py ID [views] [paint]   views: comma list of fq,side,rq,top (default fq,side,rq)
import sys, os, math, json, time, struct
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import core, specs
from core import F
import bpy, bmesh

ID = sys.argv[1]; VIEWS = (sys.argv[2] if len(sys.argv) > 2 else 'fq,side,rq').split(','); OUT = os.environ.get('OUTD', os.path.join(D, 'out'))
H = float(os.environ.get('VOX', '.0065')); RES = float(os.environ.get('RES', '1'))
S = specs.SPECS[ID]; car = core.Car(S); L = car.L
t0 = time.time()

# ---------------- body ----------------
vol, org, h = core.evaluate(car, H)
V, T = core.march(vol, org, H); del vol
print('mc', len(V), len(T), round(time.time() - t0, 1), flush=True)
# fix orientation: normals outward
P0, P1, P2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
FN = np.cross(P1 - P0, P2 - P0); FC = (P0 + P1 + P2) / 3
cen = np.array([L / 2, 0, .7])
if np.sum(np.einsum('ij,ij->i', FN, FC - cen)) < 0: T = T[:, ::-1]; FN = -FN
FN /= np.maximum(np.linalg.norm(FN, axis=1, keepdims=True), 1e-12)
fX, fY, fZ = FC[:, 0].astype(F), FC[:, 1].astype(F), FC[:, 2].astype(F); nX, nY, nZ = FN[:, 0], FN[:, 1], FN[:, 2]

# ---------------- material zones ----------------
MATS = ['Body', 'Glass', 'Frit', 'Lens', 'LensRed', 'Interior', 'Trim', 'Chrome', 'Smoke', 'LedR', 'Tyre', 'RimA', 'RimB', 'Brake', 'Caliper', 'Plate', 'Body2', 'TyreT']
MI = {k: i for i, k in enumerate(MATS)}
mat = np.zeros(len(T), np.int32)
zt = car.ztop(fX); zb = car.zbot(fX)
mat[(fZ < zb + .018) & (nZ < -.3)] = MI['Trim']
# wheel wells: everything inside the arch and below the outer skin is black liner (clean edge along the rolled lip)
hwo = car.hwidth(fX, fZ).astype(F)
for a in S['axles']:
    d = np.sqrt((fX - a) ** 2 + (fZ - S['wr']) ** 2); Ra = S['wr'] + S['agap']
    rin = -((fX - a) * nX + (fZ - S['wr']) * nZ) / np.maximum(d, 1e-6)   # normal pointing at the axle
    mat[(d < Ra + .03) & (fY < hwo - .03) & (fY > S['wellY'] - .05)] = MI['Trim']
gh = (fZ > zt + .012)
if car.roof is not None:
    gw = car.gplan(fX) - S['tumble'] * np.maximum(fZ - zt, 0)
    fr = S.get('ws_frit', .05)
    ws = gh & (fX < S['roofmid']) & (nX < -.22)
    mat[ws & (fY < gw - fr - .02)] = MI['Frit']; mat[ws & (fY < gw - fr) & (fY >= gw - fr - .02)] = MI['Frit']
    mat[ws & (fY < gw - fr - .02) & (nX < -.25)] = MI['Glass']
    rg = gh & (fX > S['roofmid']) & (nX > S.get('rg_n', .18))
    mat[rg & (fY < gw - fr)] = MI['Frit']; mat[rg & (fY < gw - fr - .022) & (nX > S.get('rg_n', .18) + .07)] = MI['Glass']
    if S.get('roofblack'): mat[gh & (nZ > .6) & (mat == 0)] = MI['Frit']
if S.get('rocker'): mat[(fZ < zb + S['rocker']) & (np.abs(nY) > .3) & (nZ < .5)] = MI['Trim']
if S.get('beltchrome'):
    a0, a1 = S['beltchrome']; mat[(fZ > zt + .002) & (fZ < zt + .016) & (np.abs(nY) > .3) & (fX > a0) & (fX < a1)] = MI[S.get('beltmat', 'Chrome')]
if S.get('clad'):  # black cladding: faces well inside the band; the edges are faded with vertex darkness below (no stair-steps)
    cl = S['clad']; mat[(fZ < zb + cl['h'] - .02) & (fY > car.hw - .2) & (nZ < .6)] = MI['Trim']
    for a in S['axles']:
        d = np.sqrt((fX - a) ** 2 + (fZ - S['wr']) ** 2); Ra = S['wr'] + S['agap']
        if cl['ring'] > 0: mat[(d > Ra - .005) & (d < Ra + cl['ring'] - .02) & (fY > car.hw - .2) & (fZ > .1)] = MI['Trim']
if S.get('bed'):
    bd = S['bed']; mat[(fX > bd['x0'] - .01) & (fX < L - bd['wall'] + .005) & (fY < car.hw - bd['wall'] - .015) & (fZ > bd['floor'] - .02) & (fZ < zt - .012)] = MI['Trim']
if S.get('police'):
    mat[(fZ > .56) & (fZ < .70) & (np.abs(nY) > .3) & (fX > .25) & (fX < 4.45) & (mat == 0)] = MI['Body2']
B0 = None
for k, m in car.masks.items():
    if 'mat' not in m: continue
    view = m['view']
    if view == 'front': u, v, sel = fY, fZ, (fX < m.get('xlim', .9)) & (nX < m.get('nmin', -.12))
    elif view == 'rear': u, v, sel = fY, fZ, (fX > L - m.get('xlim', .9)) & (nX > m.get('nmin', .1))
    elif view == 'top': u, v, sel = fX, fY, nZ > .3
    else:
        u, v, sel = fX, fZ, (np.abs(nY) > m.get('nmin', .3))
        if m['mat'] in ('Glass',) or m.get('gh'): sel &= gh
    if m.get('barmat'):
        sel = (fX < m.get('xlim', .9)) if view == 'front' else (fX > L - m.get('xlim', .9)) if view == 'rear' else sel
    ix = np.nonzero(sel)[0]
    if not len(ix): continue
    ps = core.poly_sdf(u[ix], v[ix], m['poly']); inn = ix[ps < 0]
    if m.get('barmat') and len(inn):
        dep0 = -car.field(fX[inn], fY[inn], fZ[inn], details=False); inn = inn[dep0 < m['cut'] + .02]
    if m.get('barmat') and len(inn):
        dep = -car.field(fX[inn], fY[inn], fZ[inn], details=False)
        mat[inn] = MI[m['mat']]; mat[inn[dep < m['cut'] * .55]] = MI[m['barmat']]
    else: mat[inn] = MI[m['mat']]
    if m.get('ring'):
        rr = ix[(ps >= 0) & (ps < m['ring'][0])]; mat[rr] = MI[m['ring'][1]]
for m in S.get('mirrors', []):
    hs, ar = core.mirror_sdf(m, fX, fY, fZ)
    mat[(ar < .006) & (hs > .002)] = MI['Trim']
    mat[(hs < .006) & (nX > .55) & (fX > m[0] + m[3] * .3)] = MI['Smoke']
    if S.get('mirrorblack'): mat[(hs < .006) & (mat == 0)] = MI['Trim']
for z in S.get('zones', []):  # free-form zones: callable on (X,Y,Z,nX,nY,nZ) -> bool
    mat[z[0](car, fX, fY, fZ, nX, nY, nZ)] = MI[z[1]]
print('mats', {MATS[i]: int(c) for i, c in enumerate(np.bincount(mat, minlength=len(MATS))) if c}, flush=True)

# ---------------- gaps (vertex darkness) ----------------
vX, vY, vZ = V[:, 0].astype(F), V[:, 1].astype(F), V[:, 2].astype(F)
VN = np.zeros_like(V); np.add.at(VN, T[:, 0], FN); np.add.at(VN, T[:, 1], FN); np.add.at(VN, T[:, 2], FN)
VN /= np.maximum(np.linalg.norm(VN, axis=1, keepdims=True), 1e-9)
gap = np.ones(len(V), F)
for g in S.get('gaps', []):
    w = g.get('w', .0045); vw = g['view']
    if vw == 'side': sel = np.abs(VN[:, 1]) > .25; u, v = vX, vZ
    elif vw == 'top': sel = VN[:, 2] > .55; u, v = vX, vY
    elif vw == 'rear': sel = (VN[:, 0] > .2) & (vX > L - 1.2); u, v = vY, vZ
    else: sel = (VN[:, 0] < -.2) & (vX < 1.2); u, v = vY, vZ
    ix = np.nonzero(sel)[0]; d = core.seg_dist(u[ix], v[ix], g['pts'])
    gap[ix] = np.minimum(gap[ix], 1 - .85 * np.exp(-(d / w) ** 2))

# soft dark fade into the wheel wells (hides the stair-steps of the face-level liner edge)
hwv = car.hwidth(vX, vZ).astype(F)
for a in S['axles']:
    dv = np.sqrt((vX - a) ** 2 + (vZ - S['wr']) ** 2)
    sel = dv < S['wr'] + S['agap'] + .035
    dep = hwv - vY
    gap[sel] *= (1 - .97 * core.sstep(.008, .03, dep[sel])).astype(F)
if S.get('clad'):
    cl = S['clad']; zb_ = car.zbot(vX).astype(F); side = vY > car.hw - .2
    m = 1 - core.sstep(cl['h'] - .008, cl['h'] + .004, vZ - zb_)
    for a in S['axles']:
        dv = np.sqrt((vX - a) ** 2 + (vZ - S['wr']) ** 2); Ra = S['wr'] + S['agap']
        if cl['ring'] > 0: m = np.maximum(m, (1 - core.sstep(Ra + cl['ring'] - .01, Ra + cl['ring'] + .002, dv)) * (vZ > .1))
    gap[side] *= (1 - .96 * m[side]).astype(F)
zbv = car.zbot(vX).astype(F)
sel = (vZ < zbv + .03) & (VN[:, 2] < -.2); gap[sel] *= (1 - .9 * core.sstep(.03, .005, vZ[sel] - zbv[sel])).astype(F)
# ---------------- Blender scene ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def to_b(P): return np.stack([L / 2 - P[:, 0], P[:, 1], P[:, 2]], 1)

def make_mesh(name, Vb, Tb, mats, vcol=None, smooth_deg=None, mirror=True):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(Vb)); me.vertices.foreach_set('co', Vb.astype(np.float32).ravel())
    me.loops.add(len(Tb) * 3); me.loops.foreach_set('vertex_index', Tb.astype(np.int32).ravel())
    me.polygons.add(len(Tb)); me.polygons.foreach_set('loop_start', np.arange(0, len(Tb) * 3, 3, dtype=np.int32))
    me.polygons.foreach_set('material_index', mats.astype(np.int32))
    me.update(); me.validate()
    if vcol is not None:
        ca = me.color_attributes.new('gap', 'FLOAT_COLOR', 'POINT')
        c = np.repeat(vcol[:, None], 4, 1); c[:, 3] = 1; ca.data.foreach_set('color', c.astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    return ob

body = make_mesh(ID, to_b(V), T[:, [0, 2, 1]], mat, gap)  # x flip -> reverse winding
body.data.polygons.foreach_set('use_smooth', np.ones(len(T), bool))
mm = body.modifiers.new('m', 'MIRROR'); mm.use_axis = (False, True, False); mm.use_clip = True; mm.merge_threshold = H * .3
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.modifier_apply(modifier='m')
print('body tris', len(body.data.polygons), round(time.time() - t0, 1), flush=True)
del V, T, FN, FC, P0, P1, P2

# ---------------- wheel ----------------
def wheel_mesh(S):
    wr, rr, tw = S['wr'], S['rimR'], S['tyreW']; hh = .003
    n = int(2 * (wr + .01) / hh) + 2; na = int((tw + .06) / hh) + 2
    xs = np.linspace(-wr - .01, wr + .01, n, dtype=F); as_ = np.linspace(-tw / 2 - .03, tw / 2 + .03, na, dtype=F)
    X = xs[:, None, None]; A = as_[None, :, None]; Z = xs[None, None, :]
    r = np.sqrt(X * X + Z * Z); th = np.arctan2(Z, X)
    # tyre: thick rubber ring, sidewall bulging a little past the rim, rounded shoulder, flat tread face
    mr, hr = (wr + rr - .012) / 2, (wr - rr + .012) / 2
    sw = (r - (rr - .012)) / max(wr - rr + .012, .01)             # 0 at the bead .. 1 at the tread
    bul = .012 * np.maximum(np.sin(np.clip(sw, 0, 1) * math.pi), 0) ** 1.2 - .006 * (1 - np.clip(sw * 4, 0, 1))
    ks = min(.045, tw * .22)
    qx = np.abs(r - mr) - hr + ks; qy = np.abs(A) - (tw / 2 + bul) + ks
    tyre = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - ks
    tyre = np.maximum(tyre, (rr - .012) - r)
    # tread: three circumferential grooves and angled sipes on the shoulders
    face = r > wr - .02
    gr = np.minimum(np.abs(A) - .006, np.abs(np.abs(A) - tw * .22) - .006)
    gcut = np.maximum(gr, (wr - .008) - r)
    pitch = .042; u = th * wr + np.abs(A) * .45
    sp = np.abs(np.mod(u, pitch) - pitch / 2) - .0045
    scut = np.maximum(np.maximum(sp, (wr - .006) - r), np.maximum(tw * .27 - np.abs(A), np.abs(A) - tw * .5 + .004))
    tyre = np.where(face, np.maximum(tyre, -np.minimum(gcut, scut)), tyre)
    # rim barrel + lip
    bar = np.maximum(np.maximum(r - rr - .004, (rr - .022) - r), np.abs(A + .005) - (tw / 2 - .004))
    lip = np.maximum(np.maximum(r - rr - .012, (rr - .012) - r), np.abs(A - (tw / 2 - .012)) - .008)
    rim = np.minimum(bar, lip)
    # spoke face (dished)
    face_a = tw / 2 - .03 - .035 * np.maximum(1 - r / rr, 0) ** 1.5
    st = S.get('rim', 'double5'); N = {'double5': 5, 'multi10': 10, 'split5': 5, 'y6': 6, 'steel': 0, 'six': 6}[st]
    if N:
        seg = 2 * math.pi / N; ang = np.mod(th + seg / 2, seg) - seg / 2
        if st in ('double5', 'split5'):
            off = .022 if st == 'double5' else .016
            arc = np.minimum(np.abs(ang * r - off), np.abs(ang * r + off)); wsp = .016 + .010 * (r / rr)
            sp = arc - wsp / 2
            if st == 'split5': sp = np.minimum(sp, np.abs(ang * r) - (.008 + .006 * r / rr))
        elif st == 'multi10':
            tw_ = ang + .25 * (r / rr) ** 2; sp = np.abs(tw_ * r) - (.010 + .012 * r / rr)
        else:
            sp = np.abs(ang * r) - (.018 + .03 * r / rr)
        sp = np.maximum(sp, r - rr + .005)
        hub = r - .085
        spokes = np.maximum(np.minimum(sp, hub), np.abs(A - face_a) - .018)
        nuts = np.full_like(r, 1.)
        for i in range(5):
            a_ = 2 * math.pi * i / 5 + seg / 2; nuts = np.minimum(nuts, np.sqrt((X - .05 * math.cos(a_)) ** 2 + (Z - .05 * math.sin(a_)) ** 2) - .009)
        spokes = np.maximum(spokes, -np.maximum(nuts, -(A - face_a - .010)))
        cap = np.maximum(r - .032, np.abs(A - face_a - .012) - .008)
        rim = np.minimum(np.minimum(rim, spokes), cap)
    else:  # steel wheel: dished disc with holes + plastic-free
        disc = np.maximum(r - rr + .005, np.abs(A - (tw / 2 - .05 - .02 * (r / rr))) - .006)
        holes = np.full_like(r, 1.)
        for i in range(6):
            a_ = 2 * math.pi * i / 6; holes = np.minimum(holes, np.sqrt((X - .1 * math.cos(a_)) ** 2 + (Z - .1 * math.sin(a_)) ** 2) - .018)
        disc = np.maximum(disc, -holes)
        rim = np.minimum(rim, disc)
        cap = np.maximum(r - .06, np.abs(A - (tw / 2 - .04)) - .012); rim = np.minimum(rim, cap)
    # brake disc + caliper
    bd = np.maximum(np.maximum(r - (rr - .035), .06 - r), np.abs(A + .01) - .012)
    cx_, cz_ = (rr - .05) * math.cos(.5), (rr - .05) * math.sin(.5)
    cal = np.maximum(np.maximum(np.abs((X - cx_) * math.cos(.5) + (Z - cz_) * math.sin(.5)) - .025, np.abs(-(X - cx_) * math.sin(.5) + (Z - cz_) * math.cos(.5)) - .06), np.abs(A + .01) - .032)
    fld = np.minimum(np.minimum(tyre, rim), np.minimum(bd, cal))
    Vw, Tw = __import__('mcubes').marching_cubes(-fld.astype(np.float64), 0)
    Vw = Vw * np.array([xs[1] - xs[0], as_[1] - as_[0], xs[1] - xs[0]]) + np.array([xs[0], as_[0], xs[0]])
    P0, P1, P2 = Vw[Tw[:, 0]], Vw[Tw[:, 1]], Vw[Tw[:, 2]]; C = (P0 + P1 + P2) / 3; Nn = np.cross(P1 - P0, P2 - P0)
    Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
    rC = np.sqrt(C[:, 0] ** 2 + C[:, 2] ** 2)
    m = np.full(len(Tw), MI['RimB'])
    m[rC > rr + .006] = MI['Tyre']
    m[(rC > S['wr'] - .03) & (np.abs(Nn[:, 1]) < .55)] = MI['TyreT']
    m[(rC <= rr + .006) & (Nn[:, 1] > .75) & (C[:, 1] > tw / 2 - .09)] = MI['RimA']
    m[(rC > rr - .03) & (rC <= rr + .014) & (C[:, 1] > tw / 2 - .03)] = MI['RimA']
    m[(rC < rr - .03) & (C[:, 1] < -.002) & (C[:, 1] > -.03) & (rC > .06)] = MI['Brake']
    calm = (np.abs((C[:, 0] - cx_) * math.cos(.5) + (C[:, 2] - cz_) * math.sin(.5)) < .028) & (np.abs(-(C[:, 0] - cx_) * math.sin(.5) + (C[:, 2] - cz_) * math.cos(.5)) < .063) & (C[:, 1] < .03)
    m[calm & (rC < rr)] = MI['Caliper']
    return Vw, Tw, m

Vw, Tw, mw = wheel_mesh(S)
wme = make_mesh(ID + '_wheel', Vw, Tw, mw).data
wme.polygons.foreach_set('use_smooth', np.ones(len(Tw), bool))
bpy.data.objects.remove(bpy.data.objects[ID + '_wheel'])
wheels = []
for a in S['axles']:
    for side in (1, -1):
        o = bpy.data.objects.new('wh', wme); sc.collection.objects.link(o)
        o.location = (L / 2 - a, side * (S['track'] / 2), S['wr']); o.scale = (1, side, 1)
        o.rotation_euler = (0, a * 7, 0); wheels.append(o)
print('wheel tris', len(Tw), flush=True)

# ---------------- plates ----------------
def surf_x(y, z, front=True):
    xs = np.linspace(-.05, 1.2, 1300) if front else np.linspace(L + .05, L - 1.2, 1300)
    f = car.field(xs.astype(F), np.full_like(xs, y, dtype=F), np.full_like(xs, z, dtype=F), details=False)
    i = np.argmax(f < 0); return xs[i]
def plate(name, front, y, z, w, hgt, text='MUSHTARI'):
    x = surf_x(0.0, z, front) + (-.012 if front else .012)
    PLATE_INFO.append(dict(front=front, x=float(x), z=float(z), w=float(w), h=float(hgt)))
    bpy.ops.mesh.primitive_plane_add(size=1); p = bpy.context.object; p.name = name
    p.scale = (w, hgt, 1); p.rotation_euler = (math.pi / 2, 0, math.pi / 2 if front else -math.pi / 2)
    p.location = (L / 2 - x, 0, z); p.data.materials.append(None)
    bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = text; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
    t.data.size = hgt * .62; t.data.extrude = .001
    t.rotation_euler = p.rotation_euler; t.location = (L / 2 - x + (.004 if front else -.004), 0, z)
    return p, t
plates = []; PLATE_INFO = []
if S.get('plates'):
    pf = S['plates'].get('front'); pr = S['plates'].get('rear')
    if pf: plates.append(plate('pf', True, *pf))
    if pr: plates.append(plate('pr', False, *pr))

extras = []
if S.get('police'):
    for side in (1, -1):
        bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = 'POLICE'; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
        t.data.size = .17; t.data.extrude = .002; t.rotation_euler = (math.pi / 2, 0, math.pi if side > 0 else 0)
        t.location = (L / 2 - 2.62, side * (car.hw + .012), .79); extras.append(t)
    bpy.ops.mesh.primitive_cube_add(size=1); lb = bpy.context.object; lb.scale = (.28, 1.05, .07); lb.location = (L / 2 - 2.70, 0, 1.475)
    bpy.ops.object.modifier_add(type='BEVEL'); lb.modifiers[-1].width = .02; lb.modifiers[-1].segments = 3
    bpy.ops.mesh.primitive_cube_add(size=1); l1 = bpy.context.object; l1.scale = (.26, .5, .06); l1.location = (L / 2 - 2.70, .26, 1.48)
    bpy.ops.mesh.primitive_cube_add(size=1); l2 = bpy.context.object; l2.scale = (.26, .5, .06); l2.location = (L / 2 - 2.70, -.26, 1.48)
    extras += [lb, l1, l2]
# ---------------- materials ----------------
PAINTS = {'white': ((.78, .79, .78), .0, .3), 'silver': ((.52, .54, .56), .85, .28), 'black': ((.012, .013, .016), .6, .3),
          'red': ((.45, .02, .03), .3, .3), 'blue': ((.03, .09, .3), .5, .3), 'grey': ((.18, .19, .2), .7, .3), 'police': ((.85, .86, .86), 0, .3), 'pearl': ((.80, .80, .78), .1, .3)}
def pm(name, col, rough=.5, metal=0., coat=0., emit=None, es=0., alpha=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .03
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m
def paint_mat(name, key):
    col, met, rough = PAINTS[key]; m = pm(name, col, rough, met, 1.)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'gap'
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1
    mix.inputs[6].default_value = (*col, 1); nt.links.new(a.outputs['Color'], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    return m
RM = {
    'Body': paint_mat('Body', S.get('paint', 'white')), 'Glass': pm('Glass', (.004, .005, .006), .03, 0, 0.), 'Frit': pm('Frit', (.006, .006, .007), .12, 0, .5),
    'Lens': pm('Lens', (.95, .95, .95), .1, 0, 0, (1, .98, .95), 6.), 'LensRed': pm('LensRed', (.33, .01, .012), .08, 0, 1., (1, .03, .02), .35),
    'Interior': pm('Interior', (.03, .03, .03), .8), 'Trim': pm('Trim', (.012, .012, .013), .7), 'Chrome': pm('Chrome', (.9, .9, .92), .07, 1.),
    'Smoke': pm('Smoke', (.05, .055, .06), .08, 1., .6), 'LedR': pm('LedR', (.8, .03, .02), .1, 0, 0, (1, .05, .02), 6.),
    'Tyre': pm('Tyre', (.032, .032, .034), .58), 'TyreT': pm('TyreT', (.024, .024, .026), .78), 'RimA': pm('RimA', (.75, .76, .78), .22, 1.), 'RimB': pm('RimB', (.09, .095, .1), .35, .8),
    'Brake': pm('Brake', (.35, .35, .36), .35, 1.), 'Caliper': pm('Caliper', (.12, .12, .13), .4), 'Plate': pm('Plate', (.9, .9, .88), .4), 'Body2': pm('Body2', (.02, .03, .1), .3, .4, 1.)}
RM['Glass'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .035; RM['Glass'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .16
for k in MATS: body.data.materials.append(RM[k]); wme.materials.append(RM[k])
for p, t in plates:
    p.data.materials[0] = RM['Plate']; t.data.materials.append(RM['Frit'])
if extras:
    for t in extras[:2]: t.data.materials.append(RM['Body2'])
    extras[2].data.materials.append(RM['Frit']); extras[3].data.materials.append(pm('pr', (.6, .02, .02), .1, 0, 0, (1, .05, .03), 8.)); extras[4].data.materials.append(pm('pb', (.02, .1, .7), .1, 0, 0, (.1, .3, 1), 8.))
if S.get('rimdark'): RM['RimA'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .36, .38, 1)

# ---------------- studio ----------------
def studio():
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); fl = bpy.context.object
    fm = pm('floor', (.42, .43, .45), .5); fl.data.materials.append(fm)
    fl.visible_camera = False; fl.visible_shadow = False; sc.render.film_transparent = True
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = .0; ramp.color_ramp.elements[0].color = (.05, .05, .055, 1)
    ramp.color_ramp.elements[1].position = .62; ramp.color_ramp.elements[1].color = (.75, .77, .8, 1)
    e = ramp.color_ramp.elements.new(.5); e.color = (.06, .065, .07, 1)
    e = ramp.color_ramp.elements.new(.53); e.color = (.32, .33, .35, 1)
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(lp.outputs['Is Glossy Ray'], mx.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.; mr.inputs['To Max'].default_value = .5
    nt.links.new(mx.outputs[0], mr.inputs['Value'])
    nt.links.new(ramp.outputs[0], bg.inputs[0]); nt.links.new(mr.outputs['Result'], bg.inputs[1])
    for loc, rot, en, sz in [((0, 0, 5.5), (0, 0, 0), 1300, (4.5, 2.5)), ((6, 5, 3.2), (math.radians(62), 0, math.radians(130)), 280, (3, 3)), ((-6, 4, 3), (math.radians(65), 0, math.radians(-130)), 160, (4, 2.5)), ((0, -6, 2.5), (math.radians(-70), 0, 0), 120, (6, 2))]:
        bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot); l = bpy.context.object; l.data.energy = en; l.data.shape = 'RECTANGLE'; l.data.size, l.data.size_y = sz
        if loc[2] < 5: l.data.use_shadow = False
        if os.environ.get('LMASK') and os.environ['LMASK'][len([o for o in sc.objects if o.type == 'LIGHT']) - 1] == '0': l.data.energy = 0
studio()
if os.environ.get('WORLDOFF'): sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0; [sc.world.node_tree.links.remove(l) for l in list(sc.world.node_tree.links) if l.to_socket.name == 'Strength']
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
tr = bpy.data.objects.new('t', None); sc.collection.objects.link(tr); con = co.constraints.new('TRACK_TO'); con.target = tr
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', '48')); sc.cycles.use_denoising = True
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'PNG'; sc.cycles.max_bounces = 6
Hc = S['H']
Lc = max(L, 3.6)
VIEWD = {'fq': ((Lc * .95 + .9, Lc * .78 + 1.0, 1.25 + Hc * .1), (0, 0, Hc * .42), 50, (1600, 900)),
         'rq': ((-(Lc * .9 + .9), Lc * .78 + 1.0, 1.4 + Hc * .1), (0, 0, Hc * .42), 50, (1600, 900)),
         'side': ((0, Lc * 2.75, Hc * .45 + .05), (0, 0, Hc * .45), 85, (1600, 640)),
         'ff': ((L * 1.2 + 2, 0, 1.0), (0, 0, .6), 60, (1000, 800)),
         'mz': ((L / 2 - S['mirrors'][0][0] + 1.1, S['mirrors'][0][1] + .9, S['mirrors'][0][2] + .35), (L / 2 - S['mirrors'][0][0], S['mirrors'][0][1] - .05, S['mirrors'][0][2]), 50, (500, 500)),
         'fz': ((L / 2 + 2.9, 2.75, .95 + Hc * .15), (L / 2 - 1.9, -.15, Hc * .40), 48, (1000, 760)),
         'wz': ((L / 2 - S['axles'][0] + .25, 2.3, S['wr'] + .1), (L / 2 - S['axles'][0], S['track'] / 2, S['wr']), 50, (700, 700)), 'top': ((0.01, 0, 12), (0, 0, 0), 50, (1600, 900))}
def render(view, paint, tag=''):
    loc, tgt, lens, res = VIEWD[view]
    co.location = loc; tr.location = tgt; cam.lens = lens
    rs = dict(kv.split(':') for kv in os.environ['RESV'].split(',')) if os.environ.get('RESV') else {}
    rf = float(rs.get(view, RES)); sc.render.resolution_x, sc.render.resolution_y = int(res[0] * rf), int(res[1] * rf)
    col, met, rough = PAINTS[paint]; b = RM['Body'].node_tree.nodes['Principled BSDF']; mix = [n for n in RM['Body'].node_tree.nodes if n.type == 'MIX'][0]
    mix.inputs[6].default_value = (*col, 1); b.inputs['Metallic'].default_value = met; b.inputs['Roughness'].default_value = rough
    sc.render.filepath = f'{OUT}/{ID}{tag}_{view}_{paint}.png'; bpy.ops.render.render(write_still=True); print('rendered', sc.render.filepath, round(time.time() - t0, 1), flush=True)

if os.environ.get('NOEXPORT') != '1':
    import export
    meta = export.lamp_meta(car, S, L, PLATE_INFO)
    export.game_export(bpy, body, ID, S, MATS, OUT, L, meta=meta)
    export.game_export(bpy, body, ID, S, MATS, OUT, L, target=int(os.environ.get('LODTRIS', '5000')), suffix='_lod', meta=meta)
paints = (sys.argv[3] if len(sys.argv) > 3 else 'white').split(',')
for i, v in enumerate(VIEWS):
    if not v: continue
    render(v, paints[i % len(paints)])
print('DONE', round(time.time() - t0, 1))
