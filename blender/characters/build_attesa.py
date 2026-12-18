# build_attesa.py - sorgente delle animazioni per gli avatar della schermata di attesa (17/12):
# le 16 animazioni approvate (identiche, dalla cache _clips.pkl scritta da build.py insieme a gioia.glb)
# + le 6 nuove di clips_attesa.py. Scrive solo _attesa_src.glb e _attesa_meta.json qui in blender/characters:
# public/models/gioia.glb e gioia_anim.json NON si toccano.
# Poi: python personaggi/.../strumenti/anima.py <cartella> <nome> <uscita> sorgente=<_attesa_src.glb> meta=<_attesa_meta.json>
import json, pickle, sys
from clips_attesa import *
from preview_tools import export, HERE

CACHE = HERE + '/_clips.pkl'
META = r'D:\3dGioia\storyboard\our-little-world\public\models\gioia_anim.json'
NOTE = dict(
    Impatient='3.3 s: inspira, braccia al cielo coi palmi in su («uffa!»), giu\' sulle cosce, sbuffa. Parte e torna alla posa zero.',
    FootTap='2.4 s ciclo: peso a sinistra, mani sui fianchi, la punta destra batte 6 volte (il tallone resta a terra).',
    Think='4.6 s: guancia appoggiata alla mano destra, sinistra sul fianco, sguardo in alto a sinistra e a destra.',
    DrinkTea='5.2 s: tazza davanti al petto con due mani, sorso, sospiro contento. La tazza e\' un oggetto a parte agganciato a RightHand (cup).',
    Annoyed='3.8 s: peso sul fianco destro, mano destra sul fianco, occhi al cielo, sbuffo e gesto di sufficienza con la sinistra.',
    Sly='3.6 s: mani dietro la schiena, testa piegata, dondola sui talloni, spallucce.')


def main():
    old = pickle.load(open(CACHE, 'rb'))
    assert [c['name'] for c in old][:3] == ['Idle', 'IdleLook', 'Walk'], [c['name'] for c in old]
    P0 = end_pose(idle(), 0)
    # la posa zero di oggi deve essere quella della cache (stessa Idle): altrimenti le nuove partirebbero da un'altra posa
    d = max(qang(P0['lq'][b], old[0]['lq'][b][0]) for b in P0['lq'])
    assert d < 1e-3, d
    new = build_all(P0)
    export(old + new, HERE + '/_attesa_src.glb')
    meta = json.load(open(META, encoding='utf-8'))
    for c in new:
        e = dict(duration=float(c['times'][-1]), loop=bool(c.get('loop')), speed=0.0,
                 contacts={'Left': [[0.0, float(c['times'][-1])]], 'Right': [[0.0, float(c['times'][-1])]]},
                 note=NOTE[c['name']], first_pose='Idle[0]' if not c.get('loop') else c['name'] + '[0]',
                 last_pose='Idle[0]' if not c.get('loop') else 'equals first (perfect loop)', attesa=True)
        if 'cup' in c:
            e['cup'] = c['cup']
        meta['clips'][c['name']] = e
    json.dump(meta, open(HERE + '/_attesa_meta.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('scritto _attesa_src.glb con', len(old) + len(new), 'animazioni:', [c['name'] for c in old + new])


if __name__ == '__main__':
    main()
