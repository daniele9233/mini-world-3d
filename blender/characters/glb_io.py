# glb_io.py - tiny glTF-binary reader / editor (numpy only).
# Used to append animation clips to the APPROVED gioia3d.glb without touching meshes, materials or images.
import json, struct, copy
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


class GLB:
    def __init__(self, path):
        b = open(path, 'rb').read()
        magic, ver, length = struct.unpack_from('<III', b, 0)
        assert magic == 0x46546C67 and ver == 2
        off = 12
        self.js, self.bin = None, b''
        while off < length:
            l, t = struct.unpack_from('<II', b, off)
            off += 8
            if t == 0x4E4F534A:
                self.js = json.loads(b[off:off + l])
            elif t == 0x004E4942:
                self.bin = b[off:off + l]
            off += l

    def acc(self, i):
        a = self.js['accessors'][i]
        bv = self.js['bufferViews'][a['bufferView']]
        n, dt = NC[a['type']], CT[a['componentType']]
        o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = bv.get('byteStride')
        isz = np.dtype(dt).itemsize * n
        if stride and stride != isz:
            raw = np.frombuffer(self.bin, np.uint8, stride * a['count'], o).reshape(a['count'], stride)[:, :isz]
            arr = np.frombuffer(raw.tobytes(), dt)
        else:
            arr = np.frombuffer(self.bin, dt, a['count'] * n, o)
        arr = arr.reshape(a['count'], n) if n > 1 else arr
        if a.get('normalized'):
            arr = arr.astype(np.float32) / np.iinfo(dt).max
        return arr

    def node(self, name):
        return next(i for i, n in enumerate(self.js['nodes']) if n.get('name') == name)


def strip_animations(g):
    """Return (json, bin) with animations removed. Mesh/skin/image accessors and bufferViews must come first (they do)."""
    js = copy.deepcopy(g.js)
    used = set()
    for m in js['meshes']:
        for p in m['primitives']:
            used.update(p['attributes'].values())
            used.add(p['indices'])
    for s in js['skins']:
        used.add(s['inverseBindMatrices'])
    na = max(used) + 1
    assert used == set(range(na)), 'mesh accessors are not contiguous at the start'
    bv = {js['accessors'][i]['bufferView'] for i in used} | {im['bufferView'] for im in js['images']}
    nb = max(bv) + 1
    assert bv == set(range(nb)), 'mesh/image bufferViews are not contiguous at the start'
    end = max(v.get('byteOffset', 0) + v['byteLength'] for v in js['bufferViews'][:nb])
    for v in js['bufferViews'][nb:]:
        assert v.get('byteOffset', 0) >= end, 'animation data interleaved with mesh data'
    js['accessors'] = js['accessors'][:na]
    js['bufferViews'] = js['bufferViews'][:nb]
    js.pop('animations', None)
    return js, bytes(g.bin[:end])


def write_glb(path, js, bn):
    while len(bn) % 4:
        bn += b'\0'
    js['buffers'] = [{'byteLength': len(bn)}]
    j = json.dumps(js, separators=(',', ':')).encode('utf8')
    while len(j) % 4:
        j += b' '
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(bn)))
        f.write(struct.pack('<II', len(j), 0x4E4F534A))
        f.write(j)
        f.write(struct.pack('<II', len(bn), 0x004E4942))
        f.write(bn)


def add_animations(js, bn, clips):
    """clips: list of dict(name, times(n), rot={node: (n,4) xyzw}, trans={node: (n,3)}). LINEAR interpolation, float32."""
    buf = bytearray(bn)

    def put(arr, typ, minmax=False):
        arr = np.ascontiguousarray(arr, np.float32)
        while len(buf) % 4:
            buf.append(0)
        js['bufferViews'].append({'buffer': 0, 'byteLength': arr.nbytes, 'byteOffset': len(buf)})
        buf.extend(arr.tobytes())
        a = {'bufferView': len(js['bufferViews']) - 1, 'componentType': 5126, 'count': len(arr), 'type': typ}
        if minmax:
            a['min'] = [float(arr.min())]
            a['max'] = [float(arr.max())]
        js['accessors'].append(a)
        return len(js['accessors']) - 1

    js['animations'] = []
    for c in clips:
        ti = put(np.asarray(c['times'], np.float32), 'SCALAR', True)
        ch, sm = [], []
        for path, D, typ in (('translation', c['trans'], 'VEC3'), ('rotation', c['rot'], 'VEC4')):
            for node in sorted(D):
                sm.append({'input': ti, 'output': put(D[node], typ), 'interpolation': 'LINEAR'})
                ch.append({'sampler': len(sm) - 1, 'target': {'node': int(node), 'path': path}})
        an = {'name': c['name'], 'channels': ch, 'samplers': sm}
        if c.get('extras'):
            an['extras'] = c['extras']
        js['animations'].append(an)
    return js, bytes(buf)
