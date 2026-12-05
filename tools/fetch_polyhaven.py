# -*- coding: utf-8 -*-
"""Scarica texture CC0 da Poly Haven (diff, normale GL, ARM). Uso: python fetch_polyhaven.py 2k nome nome ..."""
import sys, os, json, urllib.request, concurrent.futures as cf
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'textures', 'src')
UA = {'User-Agent': 'olw-asset-fetch/1.0'}
def j(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
def one(a):
    name, res = a; f = j(f'https://api.polyhaven.com/files/{name}'); done = []
    for key, short in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('arm', 'arm'), ('Displacement', 'disp')):
        if key not in f: done.append('NO ' + key); continue
        r = res if res in f[key] else sorted(f[key])[0]; e = f[key][r].get('jpg') or f[key][r].get('png')
        p = os.path.join(OUT, f'{name}_{short}.jpg' if e['url'].endswith('jpg') else f'{name}_{short}.png')
        if not os.path.exists(p): open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(e['url'], headers=UA), timeout=180).read())
        done.append(f'{short} {os.path.getsize(p)//1024}KB')
    return name, done
if __name__ == '__main__':
    res = sys.argv[1]
    with cf.ThreadPoolExecutor(6) as ex:
        for n, d in ex.map(one, [(n, res) for n in sys.argv[2:]]): print(n, d, flush=True)
