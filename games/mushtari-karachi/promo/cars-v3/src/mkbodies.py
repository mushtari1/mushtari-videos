# pack the v3 .bin bodies into carbodies.js (full) and carbodies-lod.js (LOD) for cars.js
import base64, sys, os
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out') + '/'; dst = sys.argv[1]
ids = ['shaheen', 'raftaar', 'badshah', 'dala', 'pahalwan', 'bulbul', 'chhotu', 'jeeta', 'police']
for suf, var, fn, note in (('', 'MushtariCarBodies', 'carbodies.js', 'full bodies (near cars)'), ('_lod', 'MushtariCarBodiesLod', 'carbodies-lod.js', 'light LOD bodies (far cars and low quality)')):
    parts = []
    for i in ids:
        b = open(O + i + suf + '.bin', 'rb').read(); parts.append('%s:"%s"' % (i, base64.b64encode(b).decode()))
    open(os.path.join(dst, fn), 'w').write('// Mushtari car bodies v3, %s: our own designs modelled in Blender (no makes, badges or logos). Generated file.\nwindow.%s={%s};\n' % (note, var, ','.join(parts)))
    print(fn, os.path.getsize(os.path.join(dst, fn)))
