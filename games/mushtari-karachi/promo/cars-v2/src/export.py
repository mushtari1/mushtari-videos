# Game export for v2 bodies: decimated copy -> quantised GLB (KHR_mesh_quantization, three.js GLTFLoader reads it)
# and the compact .bin used by carbodies.js. Game frame: x = width, y = up, z = forward (nose at +z).
import numpy as np, json, struct, os

GAME_MAT = {'Smoke': 'Frit', 'LedR': 'LensRed', 'Body2': 'Body', 'Plate': 'Body'}
BASE = {'Body': ([.8, .8, .8, 1], .3, .2), 'Glass': ([.02, .03, .035, .55], .05, 0), 'Frit': ([.01, .01, .01, 1], .25, 0), 'Lens': ([.95, .95, .95, 1], .05, 0),
        'LensRed': ([.6, .02, .02, 1], .1, 0), 'Interior': ([.05, .05, .05, 1], .8, 0), 'Trim': ([.03, .03, .03, 1], .6, 0), 'Chrome': ([.9, .9, .9, 1], .1, 1)}

def game_export(bpy, body, ID, S, MATS, OUT, L, target=None):
    target = target or int(os.environ.get('TRIS', '26000'))
    sc = bpy.context.scene
    ob = body.copy(); ob.data = body.data.copy(); sc.collection.objects.link(ob)
    n0 = len(ob.data.polygons)
    dm = ob.modifiers.new('d', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.ratio = min(1, target / n0); dm.use_symmetry = True; dm.symmetry_axis = 'Y'
    bpy.context.view_layer.objects.active = ob
    for o in sc.objects: o.select_set(False)
    ob.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
    me = ob.data; me.calc_loop_triangles()
    nv = len(me.vertices); co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    vn = np.empty(nv * 3, np.float32); me.vertices.foreach_get('normal', vn); vn = vn.reshape(-1, 3)
    gap = np.ones(nv, np.float32)
    if 'gap' in me.color_attributes:
        c = np.empty(nv * 4, np.float32); me.color_attributes['gap'].data.foreach_get('color', c); gap = c.reshape(-1, 4)[:, 0]
    nt = len(me.loop_triangles); tv = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(-1, 3)
    tm = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    # blender (front +x, left +y, up +z) -> game (x = left(+y), y = up, z = front)
    P = np.stack([co[:, 1], co[:, 2], co[:, 0]], 1); N = np.stack([vn[:, 1], vn[:, 2], vn[:, 0]], 1)
    gname = np.array([GAME_MAT.get(MATS[i], MATS[i]) for i in range(len(MATS))])
    order = [k for k in BASE if k in set(gname[tm])]
    # ---- GLB ----
    lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; half = np.maximum((hi - lo) / 2, 1e-6)
    q = np.round((P - ctr) / half * 32767).astype('<i2'); q4 = np.zeros((nv, 4), '<i2'); q4[:, :3] = q
    n4 = np.zeros((nv, 4), 'i1'); n4[:, :3] = np.round(np.clip(N, -1, 1) * 127)
    c4 = np.zeros((nv, 4), 'u1'); g8 = np.round(np.clip(gap, 0, 1) * 255).astype('u1'); c4[:, 0] = c4[:, 1] = c4[:, 2] = g8; c4[:, 3] = 255
    it, ic = ('<u2', 5123) if nv < 65536 else ('<u4', 5125)
    blobs = [q4.tobytes(), n4.tobytes(), c4.tobytes()]; prims = []; accessors = [
        dict(bufferView=0, componentType=5122, normalized=True, count=nv, type='VEC3', min=[-32767] * 3, max=[32767] * 3),
        dict(bufferView=1, componentType=5120, normalized=True, count=nv, type='VEC3'),
        dict(bufferView=2, componentType=5121, normalized=True, count=nv, type='VEC4')]
    mats = []
    for k in order:
        idx = tv[gname[tm] == k].ravel().astype(it); blobs.append(idx.tobytes())
        accessors.append(dict(bufferView=len(blobs) - 1, componentType=ic, count=int(idx.size), type='SCALAR'))
        col, rough, metal = BASE[k]
        m = dict(name=k, pbrMetallicRoughness=dict(baseColorFactor=col, roughnessFactor=rough, metallicFactor=metal))
        if col[3] < 1: m['alphaMode'] = 'BLEND'
        if k in ('Lens', 'LensRed'): m['emissiveFactor'] = col[:3]
        mats.append(m); prims.append(dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=2), indices=len(accessors) - 1, material=len(mats) - 1))
    views, off, binb = [], 0, b''
    for i, b in enumerate(blobs):
        pad = (-len(binb)) % 4; binb += b'\0' * pad
        v = dict(buffer=0, byteOffset=len(binb), byteLength=len(b))
        if i < 3: v['byteStride'] = 8 if i == 0 else 4; v['target'] = 34962
        else: v['target'] = 34963
        views.append(v); binb += b
    binb += b'\0' * ((-len(binb)) % 4)
    gl = dict(asset=dict(version='2.0', generator='Mushtari cars v2 (Blender + numpy)'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'],
              scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=ID, mesh=0, translation=ctr.tolist(), scale=half.tolist())],
              meshes=[dict(name=ID, primitives=prims)], materials=mats, accessors=accessors, bufferViews=views, buffers=[dict(byteLength=len(binb))])
    js = json.dumps(gl, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
    glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binb)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(binb), 0x004E4942) + binb
    open(f'{OUT}/{ID}.glb', 'wb').write(glb)
    # ---- compact .bin (same layout as the v1 carbodies) ----
    lo2 = P.min(0); sc3 = P.max(0) - lo2
    qb = np.round((P - lo2) / sc3 * 65535).astype('<u2'); nq = np.round(np.clip(N, -1, 1) * 127).astype('i1')
    uq = np.zeros((nv, 2), '<u2'); uq[:] = (int(16 / 1024 * 65535), int((1 - 496 / 512) * 65535)); aq = g8
    hdr = {'id': ID, 'nv': nv, 'lo': lo2.tolist(), 'sc': sc3.tolist(), 'groups': []}; idx = []
    for k in order:
        t = tv[gname[tm] == k].ravel(); hdr['groups'].append({'m': k, 'start': len(idx), 'count': int(t.size)}); idx += t.tolist()
    hdr['it'] = 2 if nv < 65536 else 4
    blob = qb.tobytes() + nq.tobytes() + uq.tobytes() + aq.tobytes(); blob += b'\0' * ((-len(blob)) % 4)
    blob += np.array(idx, dtype='<u2' if nv < 65536 else '<u4').tobytes()
    hj = json.dumps(hdr).encode(); hj += b' ' * ((-len(hj)) % 4)
    open(f'{OUT}/{ID}.bin', 'wb').write(struct.pack('<I', len(hj)) + hj + blob)
    print('EXPORT', ID, 'tris', nt, 'verts', nv, 'glb', len(glb), 'bin', os.path.getsize(f'{OUT}/{ID}.bin'), flush=True)
    bpy.data.objects.remove(ob)
    return len(glb)
