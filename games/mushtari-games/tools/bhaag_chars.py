import bpy, bmesh, math, sys, json
from mathutils import Vector, Euler
OUT = './'  # usage: python bhaag_chars.py (Blender 4.2+ as the bpy module); then gltf-transform weld + quantize; then base64 into js/bhaag_models.js
PI = math.pi

def srgb(h):
    c = [((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)

def mat(name, hexc, rough=.75, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(hexc); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m

def obj_from_bm(name, bm, m=None, smooth=True):
    if smooth:
        for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o

def sphere(name, loc, scale, m, seg=16, rings=10, rot=(0, 0, 0), fn=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1)
    if fn:
        for v in bm.verts: v.co = fn(v.co.copy())
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts); bmesh.ops.rotate(bm, matrix=Euler(rot).to_matrix(), verts=bm.verts, cent=(0, 0, 0)); bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return obj_from_bm(name, bm, m)

def lathe(name, prof, m, seg=20, loc=(0, 0, 0), sy=1.0, folds=0, famp=0.0, open_front=0.0):
    # prof: (r, z) bottom to top. folds: vertical cloth folds (count), famp: their depth growing toward the hem.
    bm = bmesh.new(); rings = []; z0 = prof[0][1]; z1 = prof[-1][1]
    for r, z in prof:
        k = (z1 - z) / max(1e-6, z1 - z0); ring = []
        for i in range(seg):
            a = 2 * PI * i / seg; rr = r * (1 + famp * k * (math.sin(a * folds) * .7 + math.sin(a * folds * 2.3 + 1.3) * .3)) if folds else r
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a) * sy, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            ang = 2 * PI * (i + .5) / seg
            if open_front and abs(ang - 1.5 * PI) < open_front: continue  # front (-Y) opening, e.g. a waistcoat
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return obj_from_bm(name, bm, m)

def solid(o, t):
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = t; s.offset = 1
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='s')

def rigid(o, bone):
    vg = o.vertex_groups.new(name=bone); vg.add([v.index for v in o.data.vertices], 1.0, 'REPLACE')

def g(p, c, s):  # gaussian bump on the unit sphere
    d = (p - Vector(c)).length; return math.exp(-(d * d) / (2 * s * s))

def face_shape(p):
    """Unit-sphere point -> sculpted head (unit space; scaled later). Front is -Y."""
    x, y, z = p.x, p.y, p.z
    if z < -.05:  # jaw narrows toward the chin
        t = min(1, (-z - .05) / .95); x *= 1 - .3 * t * t; y *= 1 - .12 * t
    if y > 0 and z > -.2: y *= 1.06  # back of the skull
    if y < 0 and z > .25: y *= .94  # flatter forehead
    q = Vector((x, y, z)); n = q.normalized()
    d = 0
    for sd in (1, -1):
        d -= .085 * g(n, (sd * .36, -.86, .08), .17)  # eye sockets
        d += .05 * g(n, (sd * .6, -.72, -.12), .2)   # cheekbones
    d += .05 * g(n, (0, -.92, .3), .2)               # brow ridge
    d += .22 * g(n, (0, -.99, -.12), .085) + .12 * g(n, (0, -.98, -.25), .07)  # nose bridge + tip
    d -= .03 * g(n, (0, -.95, -.44), .1)             # under the nose / lips line
    d += .025 * g(n, (0, -.93, -.5), .09)            # lips
    d += .06 * g(n, (0, -.8, -.82), .18)             # chin
    return q * (1 + d)

def build(cfg):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = {k: mat(k, *v) for k, v in cfg['mats'].items()}
    H = cfg.get('hh', .228)  # head height: total 1.62 / ~7 heads
    HZ = 1.62 - H * .52      # head centre
    SW = cfg.get('sw', .175) # shoulder joint half width
    # ---------- armature ----------
    arm_d = bpy.data.armatures.new('rig'); arm = bpy.data.objects.new('rig', arm_d); bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); eb = arm_d.edit_bones
    def bone(n, h, t, par=None, conn=False):
        b = eb.new(n); b.head = Vector(h); b.tail = Vector(t)
        if par: b.parent = eb[par]; b.use_connect = conn
        return b
    bone('hips', (0, 0, .9), (0, 0, 1.02))
    bone('spine', (0, 0, 1.02), (0, 0, 1.3), 'hips', True)
    bone('neck', (0, 0, 1.36), (0, 0, HZ - H * .3), 'spine')
    bone('head', (0, 0, HZ - H * .3), (0, 0, 1.62), 'neck', True)
    for s, sd in (('L', 1), ('R', -1)):
        bone('thigh.' + s, (sd * .085, 0, .86), (sd * .09, -.012, .48), 'hips')
        bone('shin.' + s, (sd * .09, -.012, .48), (sd * .095, .01, .085), 'thigh.' + s, True)
        bone('foot.' + s, (sd * .095, .01, .085), (sd * .095, -.12, .02), 'shin.' + s, True)
        bone('upperarm.' + s, (sd * SW, .005, 1.33), (sd * (SW + .02), .02, 1.05), 'spine')
        bone('forearm.' + s, (sd * (SW + .02), .02, 1.05), (sd * (SW + .03), -.01, .81), 'upperarm.' + s, True)
        bone('hand.' + s, (sd * (SW + .03), -.01, .81), (sd * (SW + .035), -.015, .66), 'forearm.' + s, True)
    for b in eb:
        b.align_roll(Vector((0, -1, 0)) if abs(b.vector.normalized().z) > .5 else Vector((0, 0, 1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    # ---------- body: skin-modifier skeleton with anatomical radii ----------
    R = cfg['radii']; W = cfg.get('wide', 1.0)
    P = [('pel', (0, 0, .9)), ('wai', (0, 0, 1.02)), ('che', (0, 0, 1.18)), ('upc', (0, 0, 1.29)), ('nek', (0, 0, 1.36)), ('nk2', (0, 0, HZ - H * .3))]
    for s, sd in (('L', 1), ('R', -1)):
        P += [('hip' + s, (sd * .085, 0, .86)), ('thm' + s, (sd * .088, -.006, .68)), ('kne' + s, (sd * .09, -.012, .48)), ('caf' + s, (sd * .092, .0, .33)), ('ank' + s, (sd * .095, .01, .085)),
              ('sho' + s, (sd * SW, .005, 1.33)), ('bic' + s, (sd * (SW + .01), .012, 1.19)), ('elb' + s, (sd * (SW + .02), .02, 1.05)), ('fra' + s, (sd * (SW + .025), .005, .93)), ('wri' + s, (sd * (SW + .03), -.01, .81))]
    E = [('pel', 'wai'), ('wai', 'che'), ('che', 'upc'), ('upc', 'nek'), ('nek', 'nk2')]
    for s in 'LR':
        E += [('pel', 'hip' + s), ('hip' + s, 'thm' + s), ('thm' + s, 'kne' + s), ('kne' + s, 'caf' + s), ('caf' + s, 'ank' + s),
              ('upc', 'sho' + s), ('sho' + s, 'bic' + s), ('bic' + s, 'elb' + s), ('elb' + s, 'fra' + s), ('fra' + s, 'wri' + s)]
    names = [n for n, _ in P]; me = bpy.data.meshes.new('body')
    me.from_pydata([c for _, c in P], [(names.index(a), names.index(b)) for a, b in E], []); body = bpy.data.objects.new('body', me); bpy.context.collection.objects.link(body)
    sk = body.modifiers.new('skin', 'SKIN'); sk.use_smooth_shade = True; sk.branch_smoothing = .6
    for i, n in enumerate(names):
        r = R[n[:3]]; body.data.skin_vertices[0].data[i].radius = (r[0] * (W if n[:3] in ('pel', 'wai', 'che', 'upc') else 1), r[1])
        body.data.skin_vertices[0].data[i].use_root = (n == 'pel')
    sub = body.modifiers.new('sub', 'SUBSURF'); sub.levels = 1
    bpy.context.view_layer.objects.active = body; body.select_set(True)
    bpy.ops.object.modifier_apply(modifier='skin'); bpy.ops.object.modifier_apply(modifier='sub')
    # cloth wrinkles: low-frequency noise displacement on the clothed part
    tx = bpy.data.textures.new('wr', 'CLOUDS'); tx.noise_scale = .045; tx.noise_depth = 2
    vg = body.vertex_groups.new(name='cloth'); vg.add([v.index for v in body.data.vertices if v.co.z < 1.37 and v.co.z > .1 and not (v.co.z < .84 and abs(v.co.x) > SW + .0)], 1.0, 'REPLACE')
    dm = body.modifiers.new('wr', 'DISPLACE'); dm.texture = tx; dm.strength = .012; dm.mid_level = .5; dm.vertex_group = 'cloth'
    bpy.ops.object.modifier_apply(modifier='wr'); body.vertex_groups.remove(body.vertex_groups['cloth'])
    for m in (M['shirt'], M['trouser'], M['skin'], M['cuff']): body.data.materials.append(m)
    for p in body.data.polygons:
        c = p.center; p.use_smooth = True
        if c.z > 1.365: p.material_index = 2  # neck
        elif c.z < .835 and abs(c.x) > SW - .01: p.material_index = 2  # wrists
        elif c.z < .87 and abs(c.x) > SW - .02: p.material_index = 3   # sleeve cuff
        elif c.z < .13: p.material_index = 3  # shalwar gathered at the ankle
        elif c.z < .86: p.material_index = 1
        else: p.material_index = 0
    # ---------- kameez / abaya skirt with folds (skinned to the legs) ----------
    hem = cfg['hem']; fl = cfg['flare']
    prof = [(fl, hem), (fl * .97, hem + .05), (fl * .9, (hem + .98) / 2), (.165 * W, .9), (.15 * W, .99), (.145 * W, 1.03)]
    skirt = lathe('skirt', prof, M['shirt'], 32, sy=.78, folds=7, famp=cfg.get('famp', .06))
    hemb = lathe('hemband', [(fl * 1.01, hem - .002), (fl * .99, hem + .03)], M['cuff'], 32, sy=.78, folds=7, famp=cfg.get('famp', .06))
    parts = []
    # ---------- head (sculpted) ----------
    HS = (H * .37, H * .44, H * .5)
    def S(d):  # surface point for a unit direction
        return Vector((HS[0] * face_shape(d).x, HS[1] * face_shape(d).y, HS[2] * face_shape(d).z)) + Vector((0, 0, HZ))
    parts.append((sphere('head', (0, 0, HZ), HS, M['skin'], 36, 26, fn=face_shape), 'head'))
    for sd in (1, -1):
        ed = Vector((sd * .36, -.9, .07)).normalized(); ep = S(ed); er = H * .052
        parts.append((sphere('eye', ep + Vector((0, er * .55, 0)), (er, er, er), M['white'], 14, 10), 'head'))
        parts.append((sphere('iris', ep + Vector((0, -er * .38, 0)), (er * .58, er * .2, er * .58), M['iris'], 12, 8), 'head'))
        parts.append((sphere('lid', ep + Vector((0, er * .45, er * .78)), (er * 1.12, er * .95, er * .4), M['skin'], 12, 8), 'head'))  # upper lid
        bp = S(Vector((sd * .37, -.86, .3)).normalized())
        parts.append((sphere('brow', bp + Vector((0, -.002, 0)), (H * .085, H * .016, H * .014), M['brow'], 10, 6, (0, sd * .12, 0)), 'head'))
        if not cfg.get('hijab'):
            ea = S(Vector((sd, .05, .0)).normalized())
            parts.append((sphere('ear', ea + Vector((sd * .006, .006, 0)), (H * .035, H * .07, H * .12), M['skin'], 12, 8, (.0, 0, 0)), 'head'))
    lp = S(Vector((0, -.93, -.52)).normalized())
    parts.append((sphere('lip', lp + Vector((0, .003, 0)), (H * .1, H * .03, H * .022), M['lip'], 12, 6), 'head'))
    hair_kill = None
    if cfg.get('hijab'):
        hj = M['hijab']
        def hood_keep(n): return not (n.y < -.42 and abs(n.x) < .62 and -.82 < n.z < .5)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=1)
        kill = [f for f in bm.faces if not hood_keep(f.calc_center_median().normalized())]
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        for v in bm.verts:
            n = v.co.normalized(); q = face_shape(n) * 1.13; v.co = Vector((q.x * HS[0], q.y * HS[1] * (1.04 if n.y > 0 else 1), q.z * HS[2])) + Vector((0, 0, HZ + .004))
        hood = obj_from_bm('hood', bm, hj); solid(hood, .006); parts.append((hood, 'head'))
        # wrap under the chin and around the neck, then a drape over the shoulders and chest (matching the abaya)
        nz = HZ - H * .45
        parts.append((lathe('wrap', [(.19, 1.17), (.215, 1.24), (.2, 1.3), (.135, 1.35), (.085, nz + .02), (.075, nz + .07)], hj, 32, sy=.9, folds=5, famp=.04), 'spine'))
        parts.append((sphere('pin', S(Vector((.5, -.6, -.62)).normalized()) + Vector((0, -.008, 0)), (.008, .006, .008), M['gold'], 8, 6), 'head'))
    else:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=22, radius=1)
        def keep(n):
            if n.y < -.35: return n.z > .6 - .25 * abs(n.x)  # hairline on the forehead
            if n.y < .1: return n.z > .32 - .1 * abs(n.x)      # temples, above the ears
            return n.z > -.35 if n.y > .45 else n.z > .1
        kill = [f for f in bm.faces if not keep(f.calc_center_median().normalized())]
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        for v in bm.verts:
            n = v.co.normalized(); q = face_shape(n) * (1.035 + .07 * max(0, n.z) ** 1.5 + .02 * max(0, n.y)); v.co = Vector((q.x * HS[0], q.y * HS[1], q.z * HS[2])) + Vector((0, 0, HZ))
        hair = obj_from_bm('hair', bm, M['hair']); solid(hair, .004); parts.append((hair, 'head'))
        if cfg.get('topi'):
            tz = HZ + HS[2] * .62
            parts.append((lathe('topi', [(HS[0] * 1.02, tz - .005), (HS[0] * 1.03, tz + .05), (HS[0] * .95, tz + .065), (.001, tz + .07)], M['topi'], 28), 'head'))
        if cfg.get('beard'):
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=22, radius=1)
            def bk(n): return n.y < .3 and (n.z < -.36 or (n.z < .1 and abs(n.x) > .5)) and not (n.y < -.55 and -.68 < n.z < -.3 and abs(n.x) < .3)
            kill = [f for f in bm.faces if not bk(f.calc_center_median().normalized())]
            bmesh.ops.delete(bm, geom=kill, context='FACES')
            for v in bm.verts:
                n = v.co.normalized(); q = face_shape(n) * (1.06 + .1 * max(0, -n.z - .5)); v.co = Vector((q.x * HS[0], q.y * HS[1], q.z * HS[2])) + Vector((0, 0, HZ))
            br = obj_from_bm('beard', bm, M['beard']); solid(br, .006); parts.append((br, 'head'))
            mp = S(Vector((0, -.93, -.38)).normalized())
            parts.append((sphere('mous', mp + Vector((0, -.004, 0)), (H * .13, H * .03, H * .025), M['beard'], 12, 6), 'head'))
    # ---------- hands with fingers ----------
    for s, sd in (('L', 1), ('R', -1)):
        hx, hy = sd * (SW + .032), -.012
        parts.append((sphere('palm', (hx, hy, .765), (.022, .036, .045), M['skin'], 12, 8), 'hand.' + s))
        for k in range(4):
            fy = hy - .026 + k * .017; ln = (.05, .056, .053, .044)[k]
            parts.append((lathe('fing', [(.006, .72 - ln), (.0085, .72 - ln + .008), (.0085, .72)], M['skin'], 8, loc=(hx + sd * .004, fy, 0)), 'hand.' + s))
        parts.append((lathe('thumb', [(.007, .73), (.009, .74), (.01, .775)], M['skin'], 8, loc=(hx - sd * .006, hy - .036, 0)), 'hand.' + s))
    # ---------- shoes ----------
    def shoe_fn(p):
        q = p.copy()
        if q.z < -.2: q.z = -.2 - (q.z + .2) * .15  # flat sole
        if q.y < 0: q.z *= 1 - .35 * (-q.y)        # lower at the toe
        return q
    for s, sd in (('L', 1), ('R', -1)):
        parts.append((sphere('shoe', (sd * .095, -.045, .05), (.047, .125, .055), M['shoe'], 16, 10, fn=shoe_fn), 'foot.' + s))
        parts.append((sphere('sole', (sd * .095, -.045, .012), (.05, .128, .012), M['sole'], 16, 4), 'foot.' + s))
    # ---------- extras ----------
    if cfg.get('vest'):
        v = lathe('vest', [(.168 * W, .96), (.172 * W, 1.02), (.18 * W, 1.12), (.178 * W, 1.24), (.15 * W, 1.32), (.09, 1.36)], M['vest'], 32, sy=.8, open_front=.22)
        solid(v, .006); parts.append((v, 'spine'))
        for k in range(4): parts.append((sphere('btn', (.03, -.14 * 1.0, 1.0 + k * .07), (.007, .004, .007), M['gold'], 8, 5), 'spine'))
    if cfg.get('bag'):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=Vector((.24, .1, .3)), verts=bm.verts)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.025, segments=3, affect='EDGES'); bmesh.ops.translate(bm, vec=Vector((0, .155, 1.13)), verts=bm.verts)
        parts.append((obj_from_bm('bag', bm, M['bag']), 'spine'))
        for sd in (1, -1): parts.append((lathe('strap', [(.011, .98), (.011, 1.33)], M['strap'], 8, loc=(sd * .1, -.005, 0), sy=1.6), 'spine'))
    if cfg.get('broom'):
        hx = -(SW + .032)
        parts.append((lathe('stick', [(.013, .02), (.013, .8)], M['stick'], 10, loc=(hx, -.03, 0)), 'hand.R'))
        parts.append((lathe('brush', [(.1, -.3), (.065, -.1), (.022, .04)], M['straw'], 16, loc=(hx, -.03, 0), folds=9, famp=.15), 'hand.R'))
    # ---------- skinning ----------
    for o in (body, skirt, hemb):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for o in (skirt, hemb):
        for n in list(o.vertex_groups.keys()):
            if n.startswith(('upperarm', 'forearm', 'hand', 'neck', 'head', 'foot')): o.vertex_groups.remove(o.vertex_groups[n])
    for o, b in parts: rigid(o, b)
    bpy.ops.object.select_all(action='DESELECT')
    for o, b in parts: o.select_set(True)
    for o in (skirt, hemb, body): o.select_set(True)
    bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
    ch = body; ch.name = cfg['name']
    for md in list(ch.modifiers): ch.modifiers.remove(md)
    am = ch.modifiers.new('arm', 'ARMATURE'); am.object = arm; ch.parent = arm
    mcol = []
    for m in ch.data.materials:
        b = m.node_tree.nodes["Principled BSDF"]; c = b.inputs["Base Color"].default_value
        mcol.append([ (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055) for x in c[:3] ] + [b.inputs["Roughness"].default_value])
    ca = ch.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for p in ch.data.polygons:
        c = mcol[p.material_index]
        for li in p.loop_indices: ca.data[li].color = (c[0], c[1], c[2], c[3])  # alpha channel carries roughness
        p.material_index = 0
    one = bpy.data.materials.new('char'); one.use_nodes = True
    nt = one.node_tree; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; nt.links.new(vc.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    ch.data.materials.clear(); ch.data.materials.append(one)
    ntri = sum(len(p.vertices) - 2 for p in ch.data.polygons)
    # ---------- animation ----------
    pb = arm.pose.bones
    for b in pb: b.rotation_mode = 'XYZ'
    def tip(n): bpy.context.view_layer.update(); return (arm.matrix_world @ pb[n].tail).copy()
    SIGN = {}
    for n, want, ax in (('thigh.L', -1, 1), ('shin.L', 1, 1), ('upperarm.L', -1, 1), ('forearm.L', -1, 1), ('spine', -1, 1), ('head', -1, 1), ('foot.L', 1, 2)):
        a0 = tip(n)[ax]; pb[n].rotation_euler.x = .4; a1 = tip(n)[ax]; pb[n].rotation_euler.x = 0
        SIGN[n.split('.')[0]] = 1 if (a1 - a0) * want > 0 else -1
    zs = {}
    for side in 'LR':
        a0 = tip('upperarm.' + side).x; pb['upperarm.' + side].rotation_euler.z = .3; a1 = tip('upperarm.' + side).x; pb['upperarm.' + side].rotation_euler.z = 0
        zs[side] = 1 if (a1 - a0) * (1 if side == 'L' else -1) > 0 else -1  # +z lifts the arm sideways (abduction)
    def setpose(P):
        s = SIGN
        if cfg.get('broom'): P = dict(P); P['uaR'] = 2.35 + .2 * P.get('uaL', 0); P['uazR'] = .35; P['elR'] = .55 + .25 * P.get('uaL', 0)
        for b in pb: b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)
        pb['hips'].location = (0, P.get('hipz', 0), 0)
        pb['hips'].rotation_euler = (P.get('hipx', 0) * s['spine'], P.get('twist', 0) * .5, 0)
        pb['spine'].rotation_euler = (P['lean'] * s['spine'], -P.get('twist', 0) * .9, 0)
        pb['neck'].rotation_euler = (P.get('head', 0) * .5 * s['head'], P.get('twist', 0) * .25, 0)
        pb['head'].rotation_euler = (P.get('head', 0) * .5 * s['head'], P.get('twist', 0) * .2, 0)
        for side in 'LR':
            pb['thigh.' + side].rotation_euler.x = P['th' + side] * s['thigh']
            pb['shin.' + side].rotation_euler.x = P['kn' + side] * s['shin']
            pb['foot.' + side].rotation_euler.x = P.get('an' + side, 0) * s['foot']
            pb['upperarm.' + side].rotation_euler.x = P['ua' + side] * s['upperarm']
            pb['upperarm.' + side].rotation_euler.z = P.get('uaz' + side, .08) * zs[side]
            pb['forearm.' + side].rotation_euler.x = P['el' + side] * s['forearm']
    def key(f):
        for b in pb: b.keyframe_insert('rotation_euler', frame=f); b.keyframe_insert('location', frame=f)
    def leg(p):  # biomechanical sprint curves for one leg at phase p
        th = .25 + .7 * math.sin(p)
        kn = .25 + 1.55 * max(0, math.cos(p + .45)) ** 1.4 + .25 * max(0, math.sin(p - PI / 2))
        an = .35 * math.sin(p + PI * .5) - .1
        return th, kn, an
    def run(p):
        thL, knL, anL = leg(p); thR, knR, anR = leg(p + PI)
        return dict(hipz=.028 * math.cos(2 * p) - .015, lean=.17, twist=.13 * math.sin(p), thL=thL, thR=thR, knL=knL, knR=knR, anL=anL, anR=anR,
                    uaL=-.62 * math.sin(p) + .05, uaR=-.62 * math.sin(p + PI) + .05, elL=1.35 + .22 * math.sin(p), elR=1.35 + .22 * math.sin(p + PI), uazL=.1, uazR=.1, head=-.1)
    ACT = []
    def action(name, frames, fn):
        a = bpy.data.actions.new(name); a.use_fake_user = True
        if arm.animation_data is None: arm.animation_data_create()
        arm.animation_data.action = a
        for f in frames: setpose(fn(f)); key(f)
        ACT.append(a)
    action('Run', range(0, 25, 2), lambda f: run(2 * PI * f / 24))
    action('Jump', [0, 10], lambda f: dict(hipz=0, lean=.1, thL=1.15, thR=-.3, knL=1.6, knR=1.1, anL=.2, anR=.3, uaL=-.5, uaR=1.4, elL=1.2, elR=.9, uazL=.35, uazR=.2, head=.05))
    action('Slide', [0, 10], lambda f: dict(hipz=-.38, hipx=-.35, lean=-.75, thL=1.5, thR=1.35, knL=.25, knR=.55, anL=-.4, anR=-.4, uaL=-.4, uaR=-.4, elL=.3, elR=.3, uazL=.35, uazR=.35, head=.6))
    def fall(f):
        k = min(1, f / 14); k = k * k * (3 - 2 * k)
        A = run(0); B = dict(hipz=-.62, hipx=1.25, lean=.1, thL=.35, thR=.1, knL=.6, knR=1.1, anL=-.3, anR=-.3, uaL=1.8, uaR=1.6, elL=.5, elR=.7, uazL=.7, uazR=.6, head=-.5, twist=0)
        return {kk: A.get(kk, 0) * (1 - k) + B[kk] * k for kk in B}
    action('Fall', [0, 4, 8, 12, 14, 24], fall)
    def idle(f):
        p = 2 * PI * f / 60
        return dict(hipz=.004 * math.sin(2 * p), lean=.015 * math.sin(p), twist=.04 * math.sin(p), thL=.02, thR=-.02, knL=.05, knR=.03, uaL=.04 * math.sin(p), uaR=-.04 * math.sin(p), elL=.22, elR=.22, uazL=.09, uazR=.09, head=.03 * math.sin(p + 1))
    action('Idle', range(0, 61, 6), idle)
    def wave(f):
        P = idle(f * 2); P['uaR'] = .3; P['uazR'] = 2.5; P['elR'] = 1.0 + .35 * math.sin(2 * PI * f / 15); P['head'] = -.03; return P
    action('Wave', range(0, 31, 3), wave)
    arm.animation_data.action = None
    for a in ACT:
        tr = arm.animation_data.nla_tracks.new(); tr.name = a.name; st = tr.strips.new(a.name, 0, a); st.name = a.name
    for b in pb: b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)
    arm.scale = (cfg.get('scale', 1),) * 3
    # optional quick preview render
    if '--render' in sys.argv:
        arm.animation_data.action = ACT[int(sys.argv[sys.argv.index('--render') + 1])]
        for tr in arm.animation_data.nla_tracks: tr.mute = True
        bpy.context.scene.frame_set(int(sys.argv[sys.argv.index('--render') + 2]))
        bpy.ops.object.light_add(type='SUN', location=(3, -4, 6)); bpy.context.object.data.energy = 3.5; bpy.context.object.rotation_euler = (.7, .3, .4)
        w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
        bpy.ops.object.camera_add(location=(1.6, -3.2, 1.25), rotation=(math.radians(88), 0, math.radians(26))); cam = bpy.context.object; cam.data.lens = 50; bpy.context.scene.camera = cam
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.device = 'CPU'; sc.render.resolution_x = 360; sc.render.resolution_y = 480
        sc.render.filepath = OUT + cfg['name'] + '_prev.png'; bpy.ops.render.render(write_still=True)
        cam.location = (.35, -.95, 1.52); cam.rotation_euler = (math.radians(90), 0, math.radians(20)); cam.data.lens = 85; sc.render.resolution_x = 320; sc.render.resolution_y = 320
        bpy.context.scene.frame_set(0); arm.animation_data.action = ACT[4]; bpy.context.scene.frame_set(0)
        sc.render.filepath = OUT + cfg['name'] + '_face.png'; bpy.ops.render.render(write_still=True)
        arm.animation_data.action = None
        for tr in arm.animation_data.nla_tracks: tr.mute = False
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); ch.select_set(True)
    fp = OUT + cfg['name'] + '.glb'
    kw = dict(filepath=fp, export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_skins=True, export_yup=True, export_texcoords=False, export_def_bones=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    try: bpy.ops.export_scene.gltf(**kw)
    except TypeError as e:
        print('export arg issue', e); kw.pop('export_def_bones'); bpy.ops.export_scene.gltf(**kw)
    return dict(name=cfg['name'], tris=ntri, sign=SIGN, zs=zs)

base = dict(white=(0xf2efe8, .3), iris=(0x2a1a12, .2), brow=(0x1e140c, .9), lip=(0x8a4a42, .55), sole=(0x3a2c22, .9), gold=(0xc9a24a, .35, .8))
teen = dict(pel=(.125, .1), wai=(.115, .085), che=(.135, .095), upc=(.14, .09), nek=(.045, .047), nk2=(.043, .045), hip=(.08, .082), thm=(.07, .072), kne=(.058, .06), caf=(.054, .058), ank=(.045, .045),
            sho=(.055, .055), bic=(.045, .046), elb=(.04, .04), fra=(.038, .035), wri=(.03, .026))
CH = [
    dict(name='bilal', mats=dict(base, skin=(0xb07a55, .55), shirt=(0xd8d4cc, .85), trouser=(0xd2cec6, .9), cuff=(0xc8c3b8, .9), shoe=(0x5a3a24, .55), hair=(0x1a120c, .9), vest=(0x2f3b33, .75), bag=(0x6b4a2e, .7), strap=(0x4a3020, .7)),
         radii=teen, hem=.5, flare=.2, vest=1, bag=1, hh=.228, sw=.172),
    dict(name='zara', mats=dict(base, skin=(0xc28e6a, .55), shirt=(0x1f5a5e, .85), trouser=(0x1f5a5e, .85), cuff=(0x16484b, .85), shoe=(0x1e1a1a, .5), hijab=(0x2a6b6e, .9), bag=(0x8a5a3a, .7), strap=(0x5a3a22, .7)),
         radii=dict(teen, che=(.13, .095), upc=(.128, .088), sho=(.05, .05)), hem=.07, flare=.27, famp=.08, hijab=1, bag=1, hh=.22, sw=.158, scale=.965),
    dict(name='chacha', mats=dict(base, skin=(0x9e6a48, .6), shirt=(0xece6da, .85), trouser=(0xe4ddcf, .9), cuff=(0xd8d0c0, .9), shoe=(0x4a3020, .55), hair=(0x8a8680, .95), beard=(0xd8d6d0, 1), topi=(0xf4f2ee, .8), vest=(0x4e3424, .75), stick=(0x8a5a2f, .7), straw=(0xb8954a, 1)),
         radii=dict(teen, pel=(.145, .12), wai=(.145, .115), che=(.15, .11), upc=(.15, .1)), wide=1.0, hem=.42, flare=.24, vest=1, topi=1, beard=1, broom=1, hh=.218, sw=.18, scale=1.07),
]
only = [a for a in sys.argv if a in ('bilal', 'zara', 'chacha')]
res = [build(c) for c in CH if not only or c['name'] in only]
print('RESULT', json.dumps(res))
