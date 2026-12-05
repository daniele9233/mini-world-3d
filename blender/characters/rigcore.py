# rigcore.py - Gioia's control rig in pure numpy (glTF space: X = her left, Y = up, Z = forward, metres).
# Every bone is authored as a WORLD DELTA rotation D (3x3) relative to the rest pose; local quaternions come out at the end.
# Vectorised over frames: arrays are (N,3) or (N,3,3). Angles are given in DEGREES everywhere in the control layer.
import numpy as np
from glb_io import GLB

APPROVED = r'D:\3dGioia\storyboard\personaggi\lei\avatar\approvata_2026-12-01\gioia3d.glb'
FPS = 30.0
X, Y, Z = np.eye(3)
d2r = np.pi / 180


# ---------------------------------------------------------------- rotations
def _rot(a, i):
    a = np.asarray(a, float) * d2r
    c, s, o, z = np.cos(a), np.sin(a), np.ones_like(a), np.zeros_like(a)
    m = [[o, z, z, z, c, -s, z, s, c], [c, z, s, z, o, z, -s, z, c], [c, -s, z, s, c, z, z, z, o]][i]
    return np.stack(m, -1).reshape(a.shape + (3, 3))


Rx = lambda a: _rot(a, 0)
Ry = lambda a: _rot(a, 1)
Rz = lambda a: _rot(a, 2)


def mm(*M):
    r = M[0]
    for m in M[1:]:
        r = r @ m
    return r


def mv(M, v):
    return np.einsum('...ij,...j->...i', M, v)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def axang(axis, ang_deg):
    k = unit(np.asarray(axis, float))
    a = np.asarray(ang_deg, float) * d2r
    k = np.broadcast_to(k, a.shape + (3,))
    K = np.zeros(a.shape + (3, 3))
    K[..., 0, 1], K[..., 0, 2] = -k[..., 2], k[..., 1]
    K[..., 1, 0], K[..., 1, 2] = k[..., 2], -k[..., 0]
    K[..., 2, 0], K[..., 2, 1] = -k[..., 1], k[..., 0]
    s, c = np.sin(a)[..., None, None], np.cos(a)[..., None, None]
    return np.eye(3) + s * K + (1 - c) * (K @ K)


def rotvec(R):
    """log map -> rotation vector in radians"""
    q = mat2quat(R)
    q = np.where(q[..., 3:4] < 0, -q, q)
    n = np.linalg.norm(q[..., :3], axis=-1, keepdims=True)
    ang = 2 * np.arctan2(n, q[..., 3:4])
    return np.where(n > 1e-9, q[..., :3] / np.maximum(n, 1e-12) * ang, 2 * q[..., :3])


def expmap(v):
    a = np.linalg.norm(v, axis=-1)
    ax = np.where(a[..., None] > 1e-9, v / np.maximum(a[..., None], 1e-12), X)
    return axang(ax, a / d2r)


def powm(R, t):
    t = np.asarray(t, float)
    return expmap(rotvec(R) * (t[..., None] if t.ndim else t))


def slerpm(A, B, t):
    return A @ powm(np.swapaxes(A, -1, -2) @ B, t)


def T(M):
    return np.swapaxes(M, -1, -2)


def mat2quat(M):
    M = np.asarray(M, float)
    sh = M.shape[:-2]
    m = M.reshape(-1, 3, 3)
    q = np.empty((len(m), 4))
    tr = np.trace(m, axis1=1, axis2=2)
    c = np.stack([tr, m[:, 0, 0], m[:, 1, 1], m[:, 2, 2]], 1).argmax(1)
    for k in range(4):
        i = np.flatnonzero(c == k)
        if not len(i):
            continue
        a = m[i]
        if k == 0:
            s = np.sqrt(np.maximum(tr[i] + 1, 0)) * 2
            q[i] = np.stack([(a[:, 2, 1] - a[:, 1, 2]) / s, (a[:, 0, 2] - a[:, 2, 0]) / s, (a[:, 1, 0] - a[:, 0, 1]) / s, s / 4], 1)
        else:
            j = k - 1
            u, w = (j + 1) % 3, (j + 2) % 3
            s = np.sqrt(np.maximum(1 + a[:, j, j] - a[:, u, u] - a[:, w, w], 0)) * 2
            o = np.empty((len(i), 4))
            o[:, j] = s / 4
            o[:, u] = (a[:, j, u] + a[:, u, j]) / s
            o[:, w] = (a[:, j, w] + a[:, w, j]) / s
            o[:, 3] = (a[:, w, u] - a[:, u, w]) / s
            q[i] = o
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    return q.reshape(sh + (4,))


def quat2mat(q):
    q = np.asarray(q, float)
    q = q / np.linalg.norm(q, axis=-1, keepdims=True)
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w),
                     2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                     2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))


def fromto(a, b):
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float))
    c = np.cross(a, b)
    s = np.linalg.norm(c, axis=-1)
    return axang(np.where(s[..., None] > 1e-9, c, X), np.arctan2(s, (a * b).sum(-1)) / d2r)


def basis(e1, hint):
    """orthonormal basis with columns (hint made orthogonal, e1, cross)"""
    e1 = unit(e1)
    h = np.broadcast_to(np.asarray(hint, float), e1.shape)
    x = unit(h - (h * e1).sum(-1, keepdims=True) * e1)
    return np.stack([x, e1, np.cross(x, e1)], -1)


MIR = np.diag([-1.0, 1, 1])


def mirror(M):
    return MIR @ M @ MIR


def ypr(yaw=0, pitch=0, roll=0):
    """global orientation: yaw (+ = to her left), pitch (+ = forward/down), roll (+ = leans to her right, left side up)"""
    return mm(Ry(yaw), Rx(pitch), Rz(roll))


# ---------------------------------------------------------------- curves
def mj(x):
    """minimum-jerk 0..1"""
    x = np.clip(x, 0, 1)
    return x * x * x * (10 + x * (6 * x - 15))


def ramp(t, t0, t1):
    return mj((np.asarray(t, float) - t0) / (t1 - t0))


def bump(t, a, b, c, d):
    """0 -> 1 between a,b ; hold ; 1 -> 0 between c,d"""
    return ramp(t, a, b) * (1 - ramp(t, c, d))


def asym(t, t0, t1, k=.5):
    """min-jerk with its fastest point shifted: k<.5 = starts fast and settles slowly (ease-out heavy)"""
    x = np.clip((np.asarray(t, float) - t0) / (t1 - t0), 0, 1)
    p = np.log(.5) / np.log(k)
    return mj(x ** p)


def keys(t, ks, kind='cs', d0=0., d1=0.):
    """Bezier-like curve through keys [(t,v),...]: 'cs' = C2 spline with given end slopes, 'pc' = no-overshoot (auto-clamped)"""
    from scipy.interpolate import CubicSpline, PchipInterpolator
    kt, kv = np.array([k[0] for k in ks], float), np.array([k[1] for k in ks], float)
    tt = np.clip(t, kt[0], kt[-1])
    if kind == 'pc':
        return PchipInterpolator(kt, kv)(tt)
    return CubicSpline(kt, kv, bc_type=((1, d0), (1, d1)))(tt)


def per(ph, ks):
    """periodic C2 spline over phase 0..1 through keys"""
    from scipy.interpolate import CubicSpline
    kt, kv = np.array([k[0] for k in ks], float), np.array([k[1] for k in ks], float)
    if kt[-1] < kt[0] + 1 - 1e-9:
        kt, kv = np.append(kt, kt[0] + 1), np.append(kv, kv[0])
    return CubicSpline(kt, kv, bc_type='periodic')((np.asarray(ph, float) - kt[0]) % 1 + kt[0])


def osc(ph, a, p=0., n=1):
    """a*cos(2 pi n (ph-p)) : +a at phase p"""
    return a * np.cos(2 * np.pi * n * (np.asarray(ph, float) - p))


# ---------------------------------------------------------------- rig
class Rig:
    def __init__(self, path=APPROVED):
        g = self.g = GLB(path)
        js = g.js
        N = js['nodes']
        par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
        sk = js['skins'][0]
        self.joints = [N[j]['name'] for j in sk['joints']]
        self.node = {N[j]['name']: j for j in sk['joints']}
        self.parent = {N[j]['name']: (N[par[j]]['name'] if par[j] in sk['joints'] else None) for j in sk['joints']}
        order = []
        while len(order) < len(self.joints):
            for b in self.joints:
                if b not in order and (self.parent[b] is None or self.parent[b] in order):
                    order.append(b)
        self.order = order
        self.lq, self.lt, self.R, self.r = {}, {}, {}, {}
        for b in order:
            n = N[self.node[b]]
            self.lq[b] = np.array(n.get('rotation', [0, 0, 0, 1]), float)
            self.lt[b] = np.array(n.get('translation', [0, 0, 0]), float)
            p = self.parent[b]
            Rl = quat2mat(self.lq[b])
            self.R[b] = Rl if p is None else self.R[p] @ Rl
            self.r[b] = self.lt[b] if p is None else self.r[p] + self.R[p] @ self.lt[b]
        self.mesh = {}
        for m in js['meshes']:
            p = m['primitives'][0]
            a = p['attributes']
            self.mesh[m['name']] = dict(P=g.acc(a['POSITION']).astype(float), J=g.acc(a['JOINTS_0']).astype(int),
                                        W=g.acc(a['WEIGHTS_0']).astype(float), I=g.acc(p['indices']).reshape(-1, 3).astype(int))
        # leg data
        self.L = {}
        for s, sg in (('Left', 1), ('Right', -1)):
            t0, s0 = self.r[s + 'Leg'] - self.r[s + 'UpLeg'], self.r[s + 'Foot'] - self.r[s + 'Leg']
            l = unit(t0 + s0)
            k = unit(X - (X @ l) * l)
            sp = (s0 @ k) * k
            sq = s0 - sp
            a, b = t0 @ sq, t0 @ np.cross(k, sq)
            self.L[s] = dict(t0=t0, s0=s0, k=k, sp=sp, a=a, b=b, straight=np.arctan2(b, a) / d2r, amp=np.hypot(a, b),
                             c0=(t0 @ t0 + s0 @ s0) / 2 + t0 @ sp)
            # foot landmarks on the ground (rest, model space)
            fx = self.r[s + 'Foot'][0]
            self.L[s].update(ankle=self.r[s + 'Foot'], toe=self.r[s + 'ToeBase'], heel=np.array([fx, 0, -.054]), ball=np.array([fx, 0, .102]), tip=np.array([fx, .004, .172]))
        # arm data (left; right = mirror)
        A = {}
        S, E, H = self.r['LeftArm'], self.r['LeftForeArm'], self.r['LeftHand']
        u, f = E - S, H - E
        A['u'], A['f'] = u, f
        A['N'] = fromto(u, -Y)                       # rest upper arm -> hanging straight down
        A['h'] = A['N'].T @ -X                       # elbow hinge axis in rest space (positive = flexes forward)
        fp = f - (f @ A['h']) * A['h']
        A['e0'] = np.arctan2(np.cross(unit(u), unit(fp)) @ A['h'], unit(u) @ unit(fp)) / d2r   # rest elbow flexion
        hl = unit(np.array([.527, -.85, -.009]))      # hand long axis (PCA of the hand mesh), thumb side, palm normal
        ht = np.array([.117, .062, .991])
        ht = unit(ht - (ht @ hl) * hl)
        A['hl'], A['ht'], A['hp'] = hl, ht, np.cross(ht, hl)
        if A['hp'] @ np.array([-.842, -.523, .132]) < 0:
            A['hp'] = -A['hp']
        self.A = A

    # ------------------------------------------------------------ forward kinematics
    def positions(self, hips, D):
        p = {'Hips': np.asarray(hips, float)}
        for b in self.order[1:]:
            q = self.parent[b]
            p[b] = p[q] + mv(D[q], self.r[b] - self.r[q])
        return p

    def locals(self, D):
        """local quaternions (N,4) xyzw, sign-continuous"""
        out = {}
        for b in self.order:
            Q = D[b] @ self.R[b]
            p = self.parent[b]
            q = mat2quat(Q if p is None else T(D[p] @ self.R[p]) @ Q)
            ref = self.lq[b]
            if (q[0] * ref).sum() < 0:
                q[0] = -q[0]
            for i in range(1, len(q)):
                if (q[i] * q[i - 1]).sum() < 0:
                    q[i] = -q[i]
            out[b] = q
        return out

    def from_locals(self, lq):
        D = {}
        for b in self.order:
            Rl = quat2mat(lq[b])
            p = self.parent[b]
            Q = Rl if p is None else (D[p] @ self.R[p]) @ Rl
            D[b] = Q @ self.R[b].T
        return D

    def skin(self, mesh, p, D, idx=None, frame=None):
        """skinned vertices: (N,V,3), or (V,3) for a single frame"""
        m = self.mesh[mesh]
        P, J, W = (m['P'], m['J'], m['W']) if idx is None else (m['P'][idx], m['J'][idx], m['W'][idx])
        fr = slice(None) if frame is None else slice(frame, frame + 1)
        out = 0
        for c in range(4):
            for j in np.unique(J[:, c]):
                s = np.flatnonzero((J[:, c] == j) & (W[:, c] > 0))
                if not len(s):
                    continue
                b = self.joints[j]
                v = np.einsum('nij,vj->nvi', D[b][fr], P[s] - self.r[b]) + p[b][fr][:, None, :]
                if np.isscalar(out):
                    out = np.zeros((v.shape[0], len(P), 3))
                out[:, s] += v * W[s, c][None, :, None]
        return out if frame is None else out[0]

    # ------------------------------------------------------------ leg IK
    def leg(self, side, hip, ankle, axis, soft=True, minflex=4.):
        """two-bone IK with a true hinge. Returns D_up, D_leg, flexion(deg from straight), reach error (m)."""
        L = self.L[side]
        v = ankle - hip
        d = np.linalg.norm(v, axis=-1)
        dmax = np.sqrt(2 * (L['c0'] + L['amp'] * np.cos(minflex * d2r)))
        dd = np.minimum(d, dmax)
        c = np.clip((dd * dd / 2 - L['c0']) / L['amp'], -1, 1)
        phi = L['straight'] + np.arccos(c) / d2r
        Rk = axang(L['k'], phi)
        w = L['t0'] + mv(Rk, L['s0'])
        F0, F1 = basis(w, L['k']), basis(v, axis)
        Du = F1 @ T(F0)
        return Du, Du @ Rk, np.arccos(c) / d2r, d - dd

    # ------------------------------------------------------------ foot: ankle position and D from a pivot
    def foot(self, side, pos, yaw, pitch, pivot):
        """pos (N,3) world position of the pivot landmark ('heel'|'ball'|'tip'|'ankle'); returns D_foot, ankle position"""
        L = self.L[side]
        D = mm(Ry(yaw), Rx(pitch))
        return D, pos + mv(D, L['ankle'] - L[pivot])

    # ------------------------------------------------------------ arms (authored as left; side='Right' mirrors)
    def arm_fk(self, side, B, flex=0, abd=0, twist=0, elbow=12, pron=0, wflex=0, wdev=0, pf=.5):
        """B: (N,3,3) base frame in WORLD for that side. Angles in left-arm convention. Returns D_arm, D_fore, D_hand"""
        A = self.A
        if side == 'Right':
            B = mirror(B)
        Da = mm(B, Rx(-np.asarray(flex, float)), Rz(abd), Ry(-np.asarray(twist, float)), A['N'])
        De = Da @ axang(A['h'], np.asarray(elbow, float) - A['e0'])
        Df = De @ axang(A['f'], np.asarray(pron, float) * pf)
        Dh = mm(De, axang(A['f'], pron), axang(-A['ht'], wflex), axang(A['hp'], wdev))
        if side == 'Right':
            Da, Df, Dh = mirror(Da), mirror(Df), mirror(Dh)
        return Da, Df, Dh

    def hand_frame(self, side, fingers, palm):
        """world D for the hand from the finger direction and the palm normal (both world vectors (N,3))"""
        A = self.A
        fingers, palm = np.asarray(fingers, float), np.asarray(palm, float)
        if side == 'Right':
            fingers, palm = fingers @ MIR, palm @ MIR
        F0 = basis(A['hl'], A['hp'])
        D = basis(fingers, palm) @ F0.T
        return mirror(D) if side == 'Right' else D

    def arm_ik(self, side, sh, wrist, pole, Dh, pf=.5, minflex=10.):
        """two-bone IK. sh, wrist: world (N,3); pole: direction the elbow points to; Dh: world D of the hand."""
        A = self.A
        sh, wrist, pole = [np.asarray(a, float) for a in (sh, wrist, pole)]
        if side == 'Right':
            sh, wrist, pole, Dh = sh @ MIR, wrist @ MIR, pole @ MIR, mirror(Dh)
        u, f, h = A['u'], A['f'], A['h']
        v = wrist - sh
        d = np.linalg.norm(v, axis=-1)
        sp = (f @ h) * h
        sq = f - sp
        a, b = u @ sq, u @ np.cross(h, sq)
        st, amp, c0 = np.arctan2(b, a) / d2r, np.hypot(a, b), (u @ u + f @ f) / 2 + u @ sp
        dmax = np.sqrt(2 * (c0 + amp * np.cos(minflex * d2r)))
        dd = np.minimum(d, dmax)
        c = np.clip((dd * dd / 2 - c0) / amp, -1, 1)
        phi = st + np.arccos(c) / d2r
        Rk = axang(h, phi)
        w = u + mv(Rk, f)
        e1 = unit(v)
        ax = np.cross(np.broadcast_to(pole, e1.shape), e1)
        F0, F1 = basis(w, h), basis(e1, ax)
        Da = F1 @ T(F0)
        De = Da @ Rk
        # twist of the hand about the forearm axis -> share it with the forearm bone
        fa = unit(f)
        q = mat2quat(T(De) @ Dh)
        tw = 2 * np.arctan2((q[..., :3] * fa).sum(-1), q[..., 3]) / d2r
        tw = (tw + 180) % 360 - 180
        if tw.ndim:
            tw = np.unwrap(tw * d2r) / d2r
        Df = De @ axang(fa, tw * pf)
        if side == 'Right':
            Da, Df, Dh = mirror(Da), mirror(Df), mirror(Dh)
        return Da, Df, Dh, dict(elbow=np.arccos(c) / d2r, twist=tw, err=d - dd)
