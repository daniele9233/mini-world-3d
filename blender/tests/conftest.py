# -*- coding: utf-8 -*-
"""Fixture dei test dell'esempio Corralejo: la P6 costruita una volta sola (circa 22 s, senza Blender)."""
import os, sys
import numpy as np
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))


@pytest.fixture(scope='session')
def p6():
    from olw import carmen_p6
    return carmen_p6.build()


@pytest.fixture(scope='session')
def geo(p6):
    """Facce della P6: V vertici, F facce (quad; -1 nel quarto indice per i triangoli), M materiali, Tn tinta media
    per faccia, UV per angolo, cen centri, nrm normali dall'ordine dei vertici, uvc centro UV di ogni faccia."""
    V, F, UV, M, Tn = p6.g.arrays(); M = np.asarray(M); UV = np.asarray(UV)
    idx = np.where((F[:, 3] >= 0)[:, None], F, np.c_[F[:, :3], F[:, :1]]); P = V[idx]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return dict(V=V, F=F, M=M, Tn=np.asarray(Tn)[idx].mean(1), UV=UV, cen=P.mean(1), nrm=n, uvc=UV.mean(1), idx=idx)
