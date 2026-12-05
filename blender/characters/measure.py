# measure.py - verify the delivered GLB against the approved one and measure every clip FROM THE FILE
# (three.js-style sampling: linear translation, slerp rotation, node TRS incl. scale, inverse bind matrices),
# then write public/models/gioia_anim.json.
import json, pickle, hashlib, sys
import numpy as np
from glb_io import GLB
from rigcore import quat2mat, Ry, mv, d2r, APPROVED

NEW = r'D:\3dGioia\storyboard\our-little-world\public\models\gioia.glb'
JSON_OUT = r'D:\3dGioia\storyboard\our-little-world\public\models\gioia_anim.json'
CACHE = r'D:\3dGioia\storyboard\our-little-world\blender\characters\_clips.pkl'


# ------------------------------------------------------------------ 1. integrity of the approved look
def bytes_of(g, bvi):
    v = g.js['bufferViews'][bvi]
    o = v.get('byteOffset', 0)
    return g.bin[o:o + v['byteLength']]


def verify(a, b):
    rep = []
    ja, jb = a.js, b.js
    for k in ('materials', 'textures', 'images', 'samplers', 'skins', 'scenes', 'nodes'):
        rep.append((k, ja.get(k) == jb.get(k)))
    ok_mesh = True
    for ma, mb in zip(ja['meshes'], jb['meshes']):
        pa, pb = ma['primitives'][0], mb['primitives'][0]
        ok_mesh &= (pa['attributes'].keys() == pb['attributes'].keys()) and pa.get('material') == pb.get('material')
        for k in list(pa['attributes']) + ['indices']:
            ia = pa['attributes'][k] if k != 'indices' else pa['indices']
            ib = pb['attributes'][k] if k != 'indices' else pb['indices']
            xa, xb = ja['accessors'][ia], jb['accessors'][ib]
            same = {q: xa.get(q) for q in ('count', 'type', 'componentType', 'normalized')} == {q: xb.get(q) for q in ('count', 'type', 'componentType', 'normalized')}
            same &= hashlib.md5(a.acc(ia).tobytes()).digest() == hashlib.md5(b.acc(ib).tobytes()).digest()
            ok_mesh &= same
    rep.append(('mesh attributes + indices (bytes)', ok_mesh))
    ok_img = all(bytes_of(a, ia['bufferView']) == bytes_of(b, ib['bufferView']) for ia, ib in zip(ja['images'], jb['images']))
    rep.append(('image bytes', ok_img))
    sk = ja['skins'][0]['inverseBindMatrices']
    rep.append(('inverse bind matrices', np.array_equal(a.acc(sk), b.acc(jb['skins'][0]['inverseBindMatrices']))))
    summary = [(m['name'], {k: ja['accessors'][v]['count'] for k, v in m['primitives'][0]['attributes'].items()}) for m in ja['meshes']]
    return rep, summary


# ------------------------------------------------------------------ 2. sampler (like three.js AnimationMixer)
def slerp(q0, q1, u):
    d = (q0 * q1).sum(-1, keepdims=True)
    q1 = np.where(d < 0, -q1, q1)
    d = np.abs(d)
    th = np.arccos(np.clip(d, -1, 1))
    s = np.sin(th)
    w0 = np.where(s > 1e-6, np.sin((1 - u) * th) / np.maximum(s, 1e-9), 1 - u)
    w1 = np.where(s > 1e-6, np.sin(u * th) / np.maximum(s, 1e-9), u)
    q = w0 * q0 + w1 * q1
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


class Clip:
    def __init__(self, g, an):
        js = g.js
        self.name = an['name']
        self.ch = {}
        for c in an['channels']:
            s = an['samplers'][c['sampler']]
            self.ch[(c['target']['node'], c['target']['path'])] = (g.acc(s['input']).astype(float), g.acc(s['output']).astype(float))
        self.dur = max(v[0][-1] for v in self.ch.values())

    def get(self, node, path, t):
        ti, v = self.ch[(node, path)]
        t = np.clip(t, ti[0], ti[-1])
        k = np.clip(np.searchsorted(ti, t, 'right') - 1, 0, len(ti) - 2)
        u = ((t - ti[k]) / (ti[k + 1] - ti[k]))[:, None]
        if path == 'rotation':
            return slerp(v[k], v[k + 1], u)
        return v[k] * (1 - u) + v[k + 1] * u


class Model:
    def __init__(self, g):
        self.g = g
        js = g.js
        N = js['nodes']
        self.N = N
        self.par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
        sk = js['skins'][0]
        self.joints = sk['joints']
        self.ibm = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.name = {N[j]['name']: j for j in self.joints}
        m = js['meshes'][[mm['name'] for mm in js['meshes']].index('L3_corpo')]['primitives'][0]['attributes']
        self.P, self.J, self.W = g.acc(m['POSITION']).astype(float), g.acc(m['JOINTS_0']).astype(int), g.acc(m['WEIGHTS_0']).astype(float)
        self.order = []
        todo = list(self.joints)
        while todo:
            for j in list(todo):
                if self.par.get(j) not in todo:
                    self.order.append(j)
                    todo.remove(j)

    def globals(self, clip, t):
        G = {}
        n = len(t)
        for j in self.order:
            nd = self.N[j]
            T_ = clip.get(j, 'translation', t) if (j, 'translation') in clip.ch else np.tile(nd.get('translation', [0, 0, 0]), (n, 1))
            Q = clip.get(j, 'rotation', t) if (j, 'rotation') in clip.ch else np.tile(nd.get('rotation', [0, 0, 0, 1]), (n, 1))
            S = np.array(nd.get('scale', [1, 1, 1]))
            M = np.zeros((n, 4, 4))
            M[:, :3, :3] = quat2mat(Q) * S
            M[:, :3, 3] = T_
            M[:, 3, 3] = 1
            p = self.par.get(j)
            G[j] = G[p] @ M if p in G else M          # parent of Hips is the root node (identity transform)
        return G

    def skin(self, G, idx):
        P, J, W = self.P[idx], self.J[idx], self.W[idx]
        out = 0
        Ph = np.c_[P, np.ones(len(P))]
        for c in range(4):
            for k in np.unique(J[:, c]):
                s = np.flatnonzero((J[:, c] == k) & (W[:, c] > 0))
                if not len(s):
                    continue
                M = G[self.joints[k]] @ self.ibm[k]
                v = np.einsum('nij,vj->nvi', M[:, :3, :], Ph[s])
                if np.isscalar(out):
                    out = np.zeros((v.shape[0], len(P), 3))
                out[:, s] += v * W[s, c][None, :, None]
        return out


def intervals(mask, t, loop):
    """boolean samples -> [[t0,t1],...] (loops: an interval crossing the seam is reported as [t0, t1+T])"""
    iv, on = [], None
    for i, m in enumerate(mask):
        if m and on is None:
            on = i
        if not m and on is not None:
            iv.append([t[on], t[i - 1]])
            on = None
    if on is not None:
        iv.append([t[on], t[-1]])
    if loop and len(iv) > 1 and iv[0][0] == t[0] and iv[-1][1] == t[-1]:
        T_ = t[-1]
        if iv[-1][0] >= T_ - 1e-6:          # only the duplicated last sample: same contact as the one starting at 0
            iv = iv[:-1]
        else:
            iv = [[iv[-1][0], iv[0][1] + T_]] + iv[1:-1]
    return [[round(float(a), 3), round(float(b), 3)] for a, b in iv]


def measure(model, clip, info, hz=120):
    T_ = clip.dur
    n = int(round(T_ * hz))
    t = np.linspace(0, T_, n + 1)
    G = model.globals(clip, t)
    dom = np.array([model.N[model.joints[k]]['name'] for k in model.J[np.arange(len(model.J)), model.W.argmax(1)]])
    out = dict(duration=round(float(T_), 4), loop=bool(info.get('loop')))
    meta = info.get('meta', {})
    v = meta.get('speed_nominal', 0.)
    gdir = np.array([0, 0, 1.]) if info['name'] == 'WalkBack' else np.array([0, 0, -1.])
    yaw = None
    if 'root_yaw' in info:
        ty = np.asarray(info['times'])
        yaw = np.interp(t, ty, np.asarray(info['root_yaw']))
    res = {}
    plant_k = info['plant']
    tk = np.asarray(info['times'])
    for s in ('Left', 'Right'):
        idx = np.flatnonzero(np.isin(dom, [s + 'Foot', s + 'ToeBase']) & (model.P[:, 1] < .022))
        V = model.skin(G, idx)
        if yaw is not None:
            V = np.einsum('nij,nvj->nvi', Ry(yaw), V)
        h = V[..., 1].min(1)
        pk = np.interp(t, tk, np.asarray(plant_k[s], float)) > .999
        res[s] = dict(h=h, V=V, plant=pk)
    # nominal speed from the planted foot travel (mid 50% of each flat-foot stance)
    if v:
        sp = []
        for s in ('Left', 'Right'):
            V, pk = res[s]['V'], res[s]['plant']
            lo = V[..., 1] < (V[..., 1].min(1, keepdims=True) + .002)
            vel = np.gradient(V[..., 2], t, axis=0)
            per = np.where(lo, vel, np.nan)
            vz = np.nanmean(per, axis=1)
            for a, b in intervals(pk, t, out['loop']):
                k = (t >= a + .25 * (b - a)) & (t <= b - .25 * (b - a)) if b <= T_ else (t >= a + .25 * (b - a)) | (t <= b - T_ - .25 * (b - a))
                sp.append(np.nanmean(vz[k]))
        speed = float(abs(np.mean(sp)))
        out['speed'] = round(speed, 3)
        v = speed
    else:
        out['speed'] = 0.0
    out['contacts'] = {}
    out['check'] = {}
    for s in ('Left', 'Right'):
        V, pk, h = res[s]['V'], res[s]['plant'], res[s]['h']
        iv = intervals(pk, t, out['loop'])
        out['contacts'][s] = iv
        if not pk.any():
            out['check'][s] = dict(planted=False, min_sole_mm_air=round(float(h.min() * 1000), 1))
            continue
        # slide: integral of the horizontal speed of the sole points that touch the ground, relative to the moving ground
        # slip: vertices touching the ground (within 1.5 mm) at two consecutive samples must not move relative to the
        # (moving) ground; their mean displacement is integrated over each contact. Rolling on heel/ball/toe gives ~0.
        G0 = V - (v * gdir)[None, None, :] * t[:, None, None]
        inc = V[..., 1] < np.maximum(h[:, None], 0) + .0015
        both = inc[:-1] & inc[1:]
        dsp = np.linalg.norm((G0[1:] - G0[:-1])[..., [0, 2]], axis=-1)
        step = np.where(both.any(1), (dsp * both).sum(1) / np.maximum(both.sum(1), 1), 0.)
        spd = np.r_[step, 0.] / np.gradient(t)
        spd = np.where(pk, spd, 0.)
        dt = np.gradient(t)
        worst = 0.
        for a, b in iv:
            k = (t >= a) & (t <= b) if b <= T_ else (t >= a) | (t <= b - T_)
            worst = max(worst, float(np.nansum(spd[k] * dt[k])))
        out['check'][s] = dict(slide_mm=round(worst * 1000, 1), max_slide_speed_cm_s=round(float(np.nanmax(spd)) * 100, 1),
                               sole_min_mm=round(float(h[pk].min() * 1000), 1), sole_max_while_planted_mm=round(float(h[pk].max() * 1000), 1))
    # knee and elbow flexion from the evaluated bones
    pos = {model.N[j]['name']: G[j][:, :3, 3] for j in model.order}
    kn = []
    for s in ('Left', 'Right'):
        th, sh = pos[s + 'Leg'] - pos[s + 'UpLeg'], pos[s + 'Foot'] - pos[s + 'Leg']
        ang = np.degrees(np.arccos(np.clip((th * sh).sum(1) / np.linalg.norm(th, axis=1) / np.linalg.norm(sh, axis=1), -1, 1)))
        kn.append(ang)
        ua, fa = pos[s + 'ForeArm'] - pos[s + 'Arm'], pos[s + 'Hand'] - pos[s + 'ForeArm']
        el = np.degrees(np.arccos(np.clip((ua * fa).sum(1) / np.linalg.norm(ua, axis=1) / np.linalg.norm(fa, axis=1), -1, 1)))
        out['check'].setdefault('joints', {})[s] = dict(knee_min_deg=round(float(ang.min()), 1), knee_max_deg=round(float(ang.max()), 1), elbow_min_deg=round(float(el.min()), 1))
    return out


if __name__ == '__main__':
    A, B = GLB(APPROVED), GLB(NEW)
    rep, summary = verify(A, B)
    for k, ok in rep:
        print('%-36s %s' % (k, 'IDENTICAL' if ok else 'DIFFERENT'))
    print('meshes', summary)
    model = Model(B)
    info = {c['name']: c for c in pickle.load(open(CACHE, 'rb'))}
    out = {}
    for an in B.js['animations']:
        c = Clip(B, an)
        m = measure(model, c, info[c.name])
        meta = info[c.name].get('meta', {})
        out[c.name] = m
        ch = m['check']
        print('%-10s %5.2fs speed %5.3f ' % (c.name, m['duration'], m['speed']) + '  '.join('%s slide %s mm sole %s..%s mm' % (s[0], ch[s].get('slide_mm'), ch[s].get('sole_min_mm'), ch[s].get('sole_max_while_planted_mm')) for s in ('Left', 'Right')) +
              '  knee>=%.1f elbow>=%.1f' % (min(ch['joints'][s]['knee_min_deg'] for s in ('Left', 'Right')), min(ch['joints'][s]['elbow_min_deg'] for s in ('Left', 'Right'))))
    pickle.dump(out, open(CACHE.replace('_clips', '_measure'), 'wb'))
