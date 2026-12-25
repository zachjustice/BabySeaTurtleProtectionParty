"""Turns an approved design into a game file: python3 pack.py. Reads models/<design>.json, writes ../../models/<slot>.gltf.json for each line in PICKS.
The game wants +z to the business end, +y up and the cutting edge toward -y (docs/CONTRACT.md). The stage uses +y to the business end and +x for the edge."""
import json, base64, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
# slot: (design, metres to slide it along the handle so the grip sits right, scale)
PICKS = {'shovel': ('shovel_d', 0, 1), 'hammer': ('hammer_b', .12, 1), 'ninja': ('sword_b', .1, 1), 'buster': ('buster_b', .3, 1)}
def pack(slot, id, slide, k):
    j = json.load(open(f'{HERE}/models/{id}.json')); turn = lambda a: np.c_[-a[:, 2], -a[:, 0], a[:, 1]]
    p = (turn(np.array(j['p'], np.float32).reshape(-1, 3)) * k + [0, 0, slide]).astype('<f4'); n = turn(np.array(j['n'], np.float32).reshape(-1, 3)); n = np.c_[np.round(n * 127), np.zeros(len(n))].astype('i1'); c = np.array(j['c'], 'u1').reshape(-1, 4); i = np.array(j['i'], '<u2')
    parts = [p.tobytes(), n.tobytes(), c.tobytes(), i.tobytes()]; off = np.cumsum([0] + [len(b) for b in parts]).tolist(); buf = b''.join(parts); buf += b'\0' * (-len(buf) % 4)
    g = {'asset': {'version': '2.0', 'generator': 'art/gear/pack.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': slot}],
         'meshes': [{'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'COLOR_0': 2}, 'indices': 3}]}], 'buffers': [{'byteLength': len(buf), 'uri': 'data:application/octet-stream;base64,' + base64.b64encode(buf).decode()}],
         'bufferViews': [{'buffer': 0, 'byteOffset': off[a], 'byteLength': len(parts[a]), 'target': 34963 if a == 3 else 34962, **({'byteStride': 4} if a in (1, 2) else {})} for a in range(4)],
         'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': len(p), 'type': 'VEC3', 'min': p.min(0).tolist(), 'max': p.max(0).tolist()}, {'bufferView': 1, 'componentType': 5120, 'normalized': True, 'count': len(p), 'type': 'VEC3'}, {'bufferView': 2, 'componentType': 5121, 'normalized': True, 'count': len(p), 'type': 'VEC4'}, {'bufferView': 3, 'componentType': 5123, 'count': len(i), 'type': 'SCALAR'}]}
    f = f'{HERE}/../../models/{slot}.gltf.json'; json.dump(g, open(f, 'w'), separators=(',', ':')); print(slot, id, len(i) // 3, 'triangles', os.path.getsize(f) // 1000, 'kB, z', p[:, 2].min().round(2), 'to', p[:, 2].max().round(2))
if __name__ == '__main__': [pack(s, *v) for s, v in PICKS.items()]
