"""Original 3D round-brilliant diamond renders for the Heera Class (Blender bpy, Cycles CPU, free).
usage: <bpy-venv>/bin/python diamond3d.py <variant> <outdir> [frames] [res] [samples]
variant: top | top_yellow | top_inc | side | side_deep | side_shallow
top* = turntable loop (45 deg = one full repeat of the 8-fold cut, so it loops seamlessly)."""
import sys, math, os
import bpy, bmesh
from mathutils import Vector

variant, outdir = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 48
RES = int(sys.argv[4]) if len(sys.argv) > 4 else 640
SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 96
os.makedirs(outdir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- geometry: round brilliant, 57 facets ----------
def brilliant(pav_deg=40.75, crown_deg=34.5, table=0.57, star=0.5, lower=0.77, girdle=0.03):
    ta, tp = math.tan(math.radians(crown_deg)), math.tan(math.radians(pav_deg))
    U = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
    zgt, zgb = girdle / 2, -girdle / 2
    rt = table / math.cos(math.radians(22.5))  # table vertex radius
    rt = min(rt, 0.66)
    ztab = zgt + ta * (1 - rt)
    zc = zgb - tp
    bm = bmesh.new(); V = lambda x, y, z: bm.verts.new((x, y, z))
    T = [V(rt * U(45 * k)[0], rt * U(45 * k)[1], ztab) for k in range(8)]
    c22 = math.cos(math.radians(22.5))
    rs = rt * c22 + star * (1 - rt * c22)  # star tip, along 45k+22.5, as fraction table edge -> girdle
    rs = rs / c22
    St = []
    for k in range(8):
        a = 45 * k + 22.5; x, y = U(a); z = zgt + ta * (1 - rs * c22)
        St.append(V(rs * x, rs * y, z))
    GT = [V(U(5.625 * j)[0], U(5.625 * j)[1], zgt) for j in range(64)]
    GB = [V(U(5.625 * j)[0], U(5.625 * j)[1], zgb) for j in range(64)]
    G4 = lambda L, a, b: [L[x % 64] for x in range(4 * a, 4 * b + 1)]
    C = V(0, 0, zc)
    rl = lower / c22 if lower / c22 < 1 else 0.99
    M = []
    for k in range(8):
        a = 45 * k + 22.5; x, y = U(a); z = zc + tp * (rl * c22)
        M.append(V(rl * x, rl * y, z))
    F = lambda *vs: bm.faces.new(vs)
    F(*T)  # table
    for k in range(8):
        F(T[k], T[(k + 1) % 8], St[k][0] if False else St[k])  # star
        F(T[k], St[k - 1], GT[2 * k], St[k][0] if False else St[k]) if False else None
    bm.verts.ensure_lookup_table()
    for k in range(8):
        F(St[k - 1], GT[8 * k], St[k], T[k])                 # bezel (kite)
        F(St[k], *G4(GT, 2 * k, 2 * k + 1)[::-1])            # upper girdle halves (curved outer edge)
        F(St[k], *G4(GT, 2 * k + 1, 2 * k + 2)[::-1])
    for j in range(64):                                      # girdle band
        F(GT[j], GT[(j + 1) % 64], GB[(j + 1) % 64], GB[j])
    for k in range(8):
        F(C, M[k - 1], GB[8 * k], M[k])                      # pavilion main
        F(M[k], *G4(GB, 2 * k, 2 * k + 1))                   # lower girdle halves
        F(M[k], *G4(GB, 2 * k + 1, 2 * k + 2))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("dia"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("dia", me); sc.collection.objects.link(ob)
    return ob

pav = {"side_deep": 46.0, "side_shallow": 36.0}.get(variant, 40.75)
dia = brilliant(pav_deg=pav)

# ---------- material ----------
mat = bpy.data.materials.new("diamond"); mat.use_nodes = True; nt = mat.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputMaterial")
g = nt.nodes.new("ShaderNodeBsdfPrincipled"); I = g.inputs
I["Base Color"].default_value = (1, 1, 1, 1); I["Roughness"].default_value = 0.0; I["IOR"].default_value = 2.417
I["Transmission Weight"].default_value = 1.0; I["Transmission Dispersion Scale"].default_value = 1.0
I["Transmission Dispersion Abbe Number"].default_value = 28.0  # diamond is ~55; a bit stronger so the fire reads on a phone
nt.links.new(g.outputs[0], out.inputs["Surface"])
if variant == "top_yellow":
    g.inputs["Base Color"].default_value = (1.0, 0.86, 0.45, 1)
    va = nt.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (1.0, 0.80, 0.30, 1); va.inputs["Density"].default_value = 0.6
    nt.links.new(va.outputs[0], out.inputs["Volume"])
dia.data.materials.append(mat)

if variant == "top_inc":  # tiny dark crystals and a small feather inside, for the clarity loupe
    import random; rnd = random.Random(5)
    im = bpy.data.materials.new("inc"); im.use_nodes = True
    b = im.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.02, 0.02, 0.025, 1); b.inputs["Roughness"].default_value = 0.6
    for i in range(6):
        r = rnd.uniform(0.12, 0.5); a = rnd.uniform(0, 2 * math.pi)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(0.018, 0.035), location=(r * math.cos(a), r * math.sin(a), rnd.uniform(-0.15, 0.05)))
        o = bpy.context.object; o.scale = (1.6, 1.0, 0.7); o.rotation_euler = (rnd.random(), rnd.random(), rnd.random())
        o.data.materials.append(im); o.parent = dia
    bpy.ops.mesh.primitive_plane_add(size=0.16, location=(-0.25, 0.18, -0.05)); o = bpy.context.object
    o.rotation_euler = (0.9, 0.3, 0.6); o.scale = (1.0, 0.35, 1)
    fm = bpy.data.materials.new("feather"); fm.use_nodes = True
    fb = fm.node_tree.nodes["Principled BSDF"]; fb.inputs["Base Color"].default_value = (0.9, 0.92, 0.95, 1); fb.inputs["Alpha"].default_value = 0.55
    o.data.materials.append(fm); o.parent = dia

# ---------- studio: dark world, bright soft strips seen only in reflections ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
wn = w.node_tree.nodes; wl = w.node_tree.links; bgn = wn["Background"]; bgn.inputs[1].default_value = 1.0
tc = wn.new("ShaderNodeTexCoord"); sep = wn.new("ShaderNodeSeparateXYZ"); ramp = wn.new("ShaderNodeValToRGB")
wl.new(tc.outputs["Generated"], sep.inputs[0]); wl.new(sep.outputs["Z"], ramp.inputs[0]); wl.new(ramp.outputs[0], bgn.inputs[0])
cr = ramp.color_ramp; cr.interpolation = "EASE"  # studio dome: dark floor, soft bright top, with dark bands for contrast
cr.elements[0].position = 0.0; cr.elements[0].color = (0.003, 0.004, 0.004, 1)
cr.elements[1].position = 1.0; cr.elements[1].color = (0.25, 0.25, 0.26, 1)
for pos, v in ((0.46, 0.005), (0.53, 0.25), (0.58, 0.01), (0.66, 0.6), (0.71, 0.01), (0.78, 0.8), (0.84, 0.02), (0.90, 0.45), (0.95, 0.03)):
    e = cr.elements.new(pos); e.color = (v, v, v * 1.03, 1)
def strip(name, loc, size, rot, strength, col=(1, 1, 1)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = (size[0], size[1], 1); o.rotation_euler = rot
    m = bpy.data.materials.new(name); m.use_nodes = True; ns = m.node_tree.nodes
    for n in list(ns): ns.remove(n)
    e = ns.new("ShaderNodeEmission"); e.inputs[0].default_value = col + (1,); e.inputs[1].default_value = strength
    o_ = ns.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], o_.inputs[0]); o.data.materials.append(m)
    o.visible_camera = False
    # face the diamond
    d = Vector((0, 0, 0)) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o
import random; R = random.Random(11)
strip("top", (0, 0, 7), (1.2, 1.2), (0, 0, 0), 3)
for i in range(14):
    a = i * 36 + R.uniform(-8, 8); el = R.uniform(25, 65); d = 6
    x = d * math.cos(math.radians(el)) * math.cos(math.radians(a)); y = d * math.cos(math.radians(el)) * math.sin(math.radians(a)); z = d * math.sin(math.radians(el))
    strip(f"s{i}", (x, y, z), (R.uniform(0.12, 0.35), R.uniform(1.5, 3.0)), (0, 0, 0), R.uniform(8, 16))
for i in range(7):  # small hard sparks: these make the rainbow "fire" flash as the stone turns
    a = i * 51.4 + 10; el = 20 + (i % 3) * 18; d = 6
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(d * math.cos(math.radians(el)) * math.cos(math.radians(a)), d * math.cos(math.radians(el)) * math.sin(math.radians(a)), d * math.sin(math.radians(el))))
    o = bpy.context.object; m = bpy.data.materials.new(f"spark{i}"); m.use_nodes = True; ns = m.node_tree.nodes
    for n in list(ns): ns.remove(n)
    e = ns.new("ShaderNodeEmission"); e.inputs[1].default_value = 900; oo = ns.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], oo.inputs[0])
    o.data.materials.append(m); o.visible_camera = False
for i in range(4):  # low rim lights so the pavilion has life
    a = 45 + 90 * i; strip(f"r{i}", (5 * math.cos(math.radians(a)), 5 * math.sin(math.radians(a)), -1.5), (0.4, 2.5), (0, 0, 0), 12)

# ---------- camera ----------
cam = bpy.data.cameras.new("cam"); cam.lens = 100; co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
if variant.startswith("top"):
    tilt = 28.0
else:
    tilt = 88.0  # profile, almost at girdle level
dist = 7.2
co.location = (0, -dist * math.sin(math.radians(tilt)), dist * math.cos(math.radians(tilt)) + (-0.25 if not variant.startswith("top") else 0))
co.rotation_euler = (math.radians(tilt), 0, 0)
cam.sensor_width = 36
if not variant.startswith("top"): cam.lens = 92

# ---------- render settings ----------
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = SPP
cy.use_denoising = True
try: cy.denoiser = "OPENIMAGEDENOISE"
except Exception: pass
cy.max_bounces = 24; cy.transmission_bounces = 24; cy.glossy_bounces = 16; cy.transparent_max_bounces = 8
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.filter_width = 1.2
sc.render.film_transparent = True
try: cy.film_transparent_glass = False
except Exception: pass
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"  # neutral, so a D colour stone stays icy white (AgX warmed it)
sc.view_settings.look = "None"
sc.render.threads_mode = "AUTO"; sc.view_settings.exposure = -0.3 if variant.startswith("top") else 0.55

frames = N if variant.startswith("top") else 1
only = os.environ.get("ONLY")
for f in range(frames):
    if only is not None and f != int(only): continue
    dia.rotation_euler = (0, 0, math.radians(45.0 * f / frames + 11.0))
    sc.render.filepath = os.path.join(outdir, f"{variant}_{f:03d}.png")
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, flush=True)
print("DONE", variant)
