# collide.py - interpenetration measurements on the skinned meshes (nearest-vertex signed distance, millimetres)
import numpy as np
from scipy.spatial import cKDTree
from body import *

_M = RIG.mesh['L3_corpo']
_P = _M['P']
_T = _M['I']
_is = lambda *n: np.isin(DOM, n)
TORSO = _is('Hips', 'Spine', 'Spine1', 'Spine2') & (_P[:, 1] < 1.10) & (np.abs(_P[:, 0]) < np.where(_P[:, 1] > 1.0, .138, .2))
LEGU = {s: _is(s + 'UpLeg') for s in SIDES}
LEGL = {s: _is(s + 'Leg', s + 'Foot', s + 'ToeBase') for s in SIDES}
ARM = {}
for s in SIDES:
    d = np.linalg.norm(_P - RIG.r[s + 'Arm'], axis=1)
    # sleeve from 45% of the upper arm down, forearm, hand
    u = RIG.r[s + 'ForeArm'] - RIG.r[s + 'Arm']
    t = ((_P - RIG.r[s + 'Arm']) @ u) / (u @ u)
    ARM[s] = (_is(s + 'Arm') & (t > .8) & (_P[:, 1] < 1.06)) | _is(s + 'ForeArm', s + 'Hand')
HAND = {s: _is(s + 'Hand') for s in SIDES}
FORE = {s: _is(s + 'ForeArm') for s in SIDES}
BODY_T = TORSO | LEGU['Left'] | LEGU['Right']


def sub(mask, k):
    i = np.flatnonzero(mask)
    return i[::k]


# decimated index sets
IX = dict(body=np.flatnonzero(BODY_T), torso=np.flatnonzero(TORSO))
for s in SIDES:
    IX['arm' + s] = sub(ARM[s], 3)
    IX['hand' + s] = sub(HAND[s], 2)
    IX['fore' + s] = sub(FORE[s], 3)
    IX['thigh' + s] = np.flatnonzero(LEGU[s])
    IX['shin' + s] = np.flatnonzero(LEGL[s])
H = RIG.mesh['testa']
HI = sub(np.ones(len(H['P']), bool), 4)


def normals(V, T_, n):
    a, b, c = V[T_[:, 0]], V[T_[:, 1]], V[T_[:, 2]]
    f = np.cross(b - a, c - a)
    N = np.zeros((n, 3))
    for k in range(3):
        np.add.at(N, T_[:, k], f)
    return unit(N)


def winding(Q, A, B, C):
    """generalised winding number of points Q (m,3) w.r.t. triangles (t,3)"""
    w = np.zeros(len(Q))
    for i in range(0, len(Q), 64):
        q = Q[i:i + 64, None]
        a, b, c = A[None] - q, B[None] - q, C[None] - q
        la, lb, lc = [np.linalg.norm(k, axis=-1) for k in (a, b, c)]
        num = (a * np.cross(b, c)).sum(-1)
        den = la * lb * lc + (a * b).sum(-1) * lc + (b * c).sum(-1) * la + (c * a).sum(-1) * lb
        w[i:i + 64] = np.arctan2(num, den).sum(1) / (2 * np.pi)
    return w


def depth(pts, V, tri, maxd=.07):
    """signed distance of pts to a triangle soup (V, tri): negative = inside (winding > .5), metres"""
    used = np.unique(tri)
    d, _ = cKDTree(V[used]).query(pts)
    r = np.where(d < maxd, d, .2)
    k = np.flatnonzero(d < maxd)
    if len(k):
        w = np.abs(winding(pts[k], V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]))
        r[k] = np.where(w > .5, -d[k], d[k])
    return r


def tris(mask):
    return _T[mask[_T].all(1)]


TRI = dict(body=tris(BODY_T), handRight=tris(HAND['Right']))
for s in SIDES:
    TRI['thigh' + s], TRI['shin' + s] = tris(LEGU[s]), tris(LEGL[s])


def check(clip, frames=None, verbose=True, pairs=('arm-body', 'hand-head', 'hand-hand', 'legs')):
    p, D = clip['p'], clip['D']
    n = len(clip['times'])
    frames = range(0, n, max(1, n // 12)) if frames is None else frames
    rows = []
    for f in frames:
        V = RIG.skin('L3_corpo', p, D, frame=f)
        r = {}
        if 'arm-body' in pairs:
            for s in SIDES:
                a = IX['arm' + s]
                d = depth(V[a], V, TRI['body'])
                k = d.argmin()
                r['arm' + s[0]] = (d[k] * 1000, DOM[a[k]], np.round(V[a[k]], 2))
        if 'hand-head' in pairs:
            hv = RIG.skin('testa', p, D, HI, frame=f)
            for s in SIDES:
                a = IX['hand' + s]
                c = hv.mean(0)
                # head as a star-shaped blob around its centre: compare radius in the same direction
                q = V[a] - c
                tr = cKDTree(unit(hv - c))
                d, i = tr.query(unit(q))
                r['head' + s[0]] = ((np.linalg.norm(q, axis=1) - np.linalg.norm(hv[i] - c, axis=1)).min() * 1000,)
        if 'hand-hand' in pairs:
            d = depth(V[IX['handLeft']], V, TRI['handRight'])
            r['hands'] = (d.min() * 1000,)
        if 'legs' in pairs:
            for nm in ('shin', 'thigh'):
                d = depth(V[IX[nm + 'Left'][::3]], V, TRI[nm + 'Right'])
                r[nm] = (d.min() * 1000,)
        rows.append((f, r))
        if verbose:
            print('  f%3d t%.2f ' % (f, clip['times'][f]) + '  '.join('%s %6.1f%s' % (k, v[0], (' ' + str(v[1]) + str(v[2])) if len(v) > 1 and v[0] < 0 else '') for k, v in r.items()))
    return rows


def worst(rows):
    out = {}
    for f, r in rows:
        for k, v in r.items():
            if k not in out or v[0] < out[k][0]:
                out[k] = (float(v[0]), f)
    return out
