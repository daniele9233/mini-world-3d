# -*- coding: utf-8 -*-
"""GLB writer (no Blender exporter): merged static meshes by material and sector, per-vertex baked light, instanced sets, probes, colliders.
Axes: Blender (x,y,z) -> glTF (x,z,-y). Encodings: tint sRGB u8 + mask; _BA = sqrt(sky/1.5) rgb + sqrt(lobe); _BB = sqrt(bounce) rgb + spare; _BC = sqrt(lamps/4) rgb + spare."""
import json, struct, os
import numpy as np
from .core import *

def yup(v): v = np.asarray(v); return np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)
def u8(a): return np.clip(np.round(np.asarray(a) * 255), 0, 255).astype(np.uint8)
def enc(b): return dict(A=np.c_[u8(np.sqrt(np.clip(b['sky'] / 1.5, 0, 1))), u8(np.sqrt(np.clip(b['lobe'], 0, 1)))], B=np.c_[u8(np.sqrt(np.clip(b['bounce'], 0, 1))), np.full(len(b['sky']), 255, np.uint8)], C=np.c_[u8(np.sqrt(np.clip(b['lamps'] / 4, 0, 1))), np.full(len(b['sky']), 255, np.uint8)])

class Glb:
    def __init__(s): s.buf = bytearray(); s.j = dict(asset=dict(version='2.0', generator='olw'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization']); s.mats = {}
    def view(s, data, target=None):
        while len(s.buf) % 4: s.buf.append(0)
        v = dict(buffer=0, byteOffset=len(s.buf), byteLength=len(data));
        if target: v['target'] = target
        s.buf += data; s.j['bufferViews'].append(v); return len(s.j['bufferViews']) - 1
    def acc(s, arr, ctype, typ, norm=False, target=34962, mm=False, stride=None):
        a = np.ascontiguousarray(arr); d = dict(bufferView=s.view(a.tobytes(), target), componentType=ctype, count=len(a), type=typ)
        if stride: s.j['bufferViews'][-1]['byteStride'] = stride
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).astype(float).tolist(); d['max'] = a.max(0).astype(float).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors']) - 1
    def mat(s, k):
        if k not in s.mats: s.mats[k] = len(s.j['materials']); s.j['materials'].append(dict(name=k, pbrMetallicRoughness=dict(roughnessFactor=1, metallicFactor=0)))
        return s.mats[k]
    def mesh(s, name, pos, nrm, uv, idx, mat, extra=None):
        at = dict(POSITION=s.acc(pos.astype(np.float32), 5126, 'VEC3', mm=True), NORMAL=s.acc(np.c_[np.clip(np.round(nrm * 127), -127, 127).astype(np.int8), np.zeros(len(nrm), np.int8)], 5120, 'VEC3', True, stride=4))
        if uv is not None: at['TEXCOORD_0'] = s.acc(uv.astype(np.float32), 5126, 'VEC2')
        for k, v in (extra or {}).items(): at[k] = s.acc(v.astype(np.uint8), 5121, 'VEC4', True)
        p = dict(attributes=at, indices=s.acc(idx.astype(np.uint32).ravel(), 5125, 'SCALAR', target=34963), material=s.mat(mat)); s.j['meshes'].append(dict(name=name, primitives=[p])); s.j['nodes'].append(dict(name=name, mesh=len(s.j['meshes']) - 1)); s.j['scenes'][0]['nodes'].append(len(s.j['nodes']) - 1)
    def save(s, path):
        while len(s.buf) % 4: s.buf.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.buf))]; js = json.dumps(s.j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(s.buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A) + js); f.write(struct.pack('<II', len(s.buf), 0x004E4942) + s.buf)
        return os.path.getsize(path)

def corners(F):
    """Corner vertex ids and, for every triangle, its three corner indices."""
    tri = F[:, 3] < 0; mask = (F >= 0).ravel(); cid = -np.ones(F.size, np.int64); cid[mask] = np.arange(mask.sum()); cid = cid.reshape(F.shape); v = F.ravel()[mask]
    T = np.concatenate([cid[~tri][:, [0, 1, 2]], cid[~tri][:, [0, 2, 3]], cid[tri][:, :3]]); face = np.concatenate([np.nonzero(~tri)[0], np.nonzero(~tri)[0], np.nonzero(tri)[0]]); return v, T, face, mask

def weld(pos, nrm, uv, tint, enc3, tri):
    """Merge identical corners (position, normal, uv, tint); baked values are averaged. Returns arrays + remapped triangles."""
    u = np.unique(tri); lut = -np.ones(len(pos), np.int64); lut[u] = np.arange(len(u)); tri = lut[tri]; pos, nrm, uv, tint = pos[u], nrm[u], uv[u], tint[u]
    key = np.concatenate([np.round(pos * 2000), np.round(nrm * 40), np.round(uv * 500), u8(tint)], 1).astype(np.int64); h = np.zeros(len(key), np.uint64)
    for k in range(key.shape[1]): h = h * np.uint64(1099511628211) + key[:, k].astype(np.uint64) * np.uint64(14029467366897019727) + np.uint64(k + 1)
    _, first, inv = np.unique(h, return_index=True, return_inverse=True); cnt = np.bincount(inv).astype(float); out = {}
    for k, a in enc3.items():
        a = a[u].astype(float); out[k] = np.stack([np.bincount(inv, a[:, i]) / cnt for i in range(a.shape[1])], 1)
    return pos[first], nrm[first], uv[first], tint[first], out, inv[tri]

def write_static(path, V, F, UV, M, Tn, N, bk, sector_fn, skip=()):
    """Static world: arrays from Geo + corner normals N + baked dict per corner. One mesh per (material, sector)."""
    v, T, face, mask = corners(F); uv = UV.reshape(-1, 2)[mask]; g = Glb(); tm = M[face]; cen = V[v[T]].mean(1); sec = sector_fn(cen); stats = {}
    for k in sorted(set(M.tolist())):
        if k in skip: continue
        for s in np.unique(sec[tm == k]):
            t = T[(tm == k) & (sec == s)]; p, n, u, ti, e, idx = weld(V[v], N, uv, Tn[v], {'A': bk['sky'], 'L': bk['lobe'], 'B': bk['bounce'], 'C': bk['lamps']}, t); en = enc(dict(sky=e['A'], lobe=e['L'], bounce=e['B'], lamps=e['C']))
            g.mesh(f'{k}__{s}', yup(p), yup(n), u, idx, k, {'_TINT': u8(ti), '_BA': en['A'], '_BB': en['B'], '_BC': en['C']}); stats[k] = stats.get(k, 0) + len(idx)
    return g.save(path), stats

def write_instances(path_glb, path_bin, sets, light_fn):
    """Templates in a GLB (one mesh per (set, material)), instances in a bin: per set header in JSON. light_fn(pos(n,3), up(n,3)) -> dict of baked terms."""
    g = Glb(); meta = []; blob = bytearray()
    for name, st in sets.items():
        if not len(st): continue
        V, F, UV, M, Tn = st.template.arrays(); tri = F[:, 3] < 0; n = face_normals(V, F); VN = np.zeros_like(V)
        # smooth normals by angle: corner normals
        v, T, face, mask = corners(F); fid = np.repeat(np.arange(len(F)), np.where(tri, 3, 4)); N = corner_normals_np(V, F, n, v, fid); uv = UV.reshape(-1, 2)[mask]; parts = []
        for k in sorted(set(M.tolist())):
            t = T[M[face] == k]; p, nn, u, ti, _, idx = weld(V[v], N, uv, Tn[v], {}, t); mn = f'{name}__{k}'; g.mesh(mn, yup(p), yup(nn), u, idx, k, {'_TINT': u8(ti)}); parts.append(mn)
        m = np.array(st.m); c = np.array(st.t); C3 = np.zeros((3, 3)); C3[0, 0] = 1; C3[1, 2] = 1; C3[2, 1] = -1      # basis change
        pos = yup(m[:, :3, 3]); R3 = C3 @ m[:, :3, :3] @ C3.T; b = light_fn(m[:, :3, 3], m[:, :3, 2], name); e = enc(b); off = len(blob); cnt = len(m)
        blob += pos.astype('<f4').tobytes() + R3.transpose(0, 2, 1).reshape(cnt, 9).astype('<f4').tobytes() + u8(c).tobytes() + e['A'].tobytes() + e['B'].tobytes() + e['C'].tobytes()
        meta.append(dict(name=name, count=cnt, offset=off, parts=parts, radius=float(np.linalg.norm(V, axis=1).max()), tris=st.template.tris()))
    s1 = g.save(path_glb); open(path_bin, 'wb').write(blob); return s1, len(blob), meta

def corner_normals_np(V, F, fn, v, fid, angle=40.0):
    """Area-weighted corner normals with a smoothing angle (numpy, for small templates)."""
    tri = F[:, 3] < 0; a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; d = np.where(tri[:, None], c, V[np.where(tri, F[:, 2], F[:, 3])]); area = np.linalg.norm(np.cross(c - a, d - b), axis=1) / 2; area = np.where(tri, np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2, area); order = np.argsort(v, kind='stable'); N = fn[fid].copy(); cosA = math.cos(math.radians(angle)); vs = v[order]; st = np.r_[0, np.nonzero(np.diff(vs))[0] + 1, len(vs)]
    for s, e in zip(st[:-1], st[1:]):
        o = order[s:e]; f = fid[o]; nn = fn[f]; w = area[f]; ok = (nn @ nn.T) > cosA; N[o] = unit((ok[:, :, None] * (nn * w[:, None])[None]).sum(1))
    return N
