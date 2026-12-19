/** Pause menu and settings. */
import { useEffect, useRef, useState } from 'react';
import { CAMERA_VIEWS } from '../camera/thirdPerson';
import { rig } from '../camera/rig';
import { player } from '../physics/player';
import { WORLD_PLACES, regionAt, type PlaceTarget } from '../story/corralejo';
import { arrivata, chiedi, useZone } from '../world/zone';
import { director } from '../story/director';
import { runtime } from '../store/runtime';
import { game, useGame, type CameraView } from '../store/game';
import { QUALITY, type QualityName } from '../store/quality';

const CAMERA_VIEW_LIST: readonly CameraView[] = ['near', 'mid', 'far'];

const MOMENTS: [number, string][] = [
  [0, "Ora d'oro"],
  [1, 'Ora blu'],
  [2, 'Notte'],
];

export function Pause() {
  const phase = useGame((s) => s.phase);
  const on = phase === 'pause';
  const [view, setView] = useState<'menu' | 'places' | 'settings' | 'controls'>('menu');
  const first = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (on) {
      setView('menu');
      requestAnimationFrame(() => first.current?.focus({ preventScroll: true }));
    }
  }, [on]);
  return (
    <div className={`veil${on ? '' : ' hidden'}`} aria-hidden={!on} role="dialog" aria-label="Pausa">
      <div className="panel interactive">
        {view === 'menu' && (
          <>
            <h2>Pausa</h2>
            <div className="menu">
              <button ref={first} className="btn btn--quiet" type="button" onClick={() => director.resume()}>
                Riprendi
              </button>
              <button className="btn btn--quiet" type="button" onClick={() => setView('places')}>
                Luoghi
              </button>
              <button className="btn btn--quiet" type="button" onClick={() => setView('settings')}>
                Impostazioni
              </button>
              <button className="btn btn--quiet" type="button" onClick={() => setView('controls')}>
                Comandi
              </button>
            </div>
          </>
        )}
        {view === 'places' && <Places back={() => setView('menu')} />}
        {view === 'settings' && <Settings back={() => setView('menu')} />}
        {view === 'controls' && <Controls back={() => setView('menu')} />}
      </div>
    </div>
  );
}

function Places({ back }: { back: () => void }) {
  const mancano = useZone((s) => s.mancano);
  const go = (p: PlaceTarget) => {
    if (!arrivata(mancano, p.id)) return chiedi(p.id);
    const cur = regionAt(runtime.player.pos);
    if (cur !== p.region) {
      director.flyTo(p);
      return;
    }
    director.cancelSeat();
    director.backToThird();
    player.teleport(p.pole[0], p.pole[1], p.heading, p.z);
    rig.third.reset();
    rig.third.alignBehind();
    rig.cut();
    director.resume();
  };
  return (
    <>
      <h2>Luoghi</h2>
      <div className="menu">
        {WORLD_PLACES.map((p) => (
          <button key={p.id} className="btn btn--quiet" type="button" onClick={() => go(p)}>
            {p.label} · {arrivata(mancano, p.id) ? p.subtitle : 'sta arrivando…'}
          </button>
        ))}
        <button className="btn btn--quiet" type="button" onClick={back}>
          Indietro
        </button>
      </div>
    </>
  );
}

function Settings({ back }: { back: () => void }) {
  const volume = useGame((s) => s.volume);
  const muted = useGame((s) => s.muted);
  const quality = useGame((s) => s.quality);
  const cameraView = useGame((s) => s.cameraView);
  const time = useGame((s) => s.timeOfDay);
  const lock = useGame((s) => s.pointerLock);
  const [confirm, setConfirm] = useState(false);
  const [done, setDone] = useState(false);
  return (
    <>
      <h2>Impostazioni</h2>
      <div className="setting">
        <div className="setting__label">
          <span>Volume</span>
          <span>{muted ? 'spento' : `${Math.round(volume * 100)}%`}</span>
        </div>
        <input
          type="range"
          min={0}
          max={1}
          step={0.01}
          value={volume}
          aria-label="Volume"
          onChange={(e) => game().setVolume(Number(e.currentTarget.value))}
        />
        <label className="toggle">
          <input type="checkbox" checked={muted} onChange={() => game().toggleMute()} /> Silenzio (M)
        </label>
      </div>
      <div className="setting">
        <div className="setting__label">Qualità</div>
        <div className="segmented">
          {(Object.keys(QUALITY) as QualityName[]).map((q) => (
            <button key={q} type="button" aria-pressed={quality === q} onClick={() => game().setQuality(q)}>
              {QUALITY[q].label}
            </button>
          ))}
        </div>
      </div>
      <div className="setting">
        <div className="setting__label">Distanza visuale (V)</div>
        <div className="segmented">
          {CAMERA_VIEW_LIST.map((v) => (
            <button key={v} type="button" aria-pressed={cameraView === v} onClick={() => game().setCameraView(v)}>
              {CAMERA_VIEWS[v].label}
            </button>
          ))}
        </div>
      </div>
      <div className="setting">
        <div className="setting__label">Momento del giorno</div>
        <div className="segmented">
          {MOMENTS.map(([v, label]) => (
            <button key={v} type="button" aria-pressed={Math.round(time) === v} onClick={() => game().setTimeOfDay(v)}>
              {label}
            </button>
          ))}
        </div>
      </div>
      <div className="setting">
        <label className="toggle">
          <input type="checkbox" checked={lock} onChange={() => game().setPointerLock(!lock)} /> Blocca il puntatore per
          guardare intorno
        </label>
      </div>
      <div className="setting">
        {!confirm ? (
          <button className="btn btn--quiet danger" type="button" onClick={() => setConfirm(true)}>
            {done ? 'Progressi azzerati' : 'Azzera i progressi'}
          </button>
        ) : (
          <div className="menu">
            <span style={{ fontSize: 13, color: 'rgba(243,234,219,.7)' }}>I ricordi vissuti torneranno nuovi. Confermi?</span>
            <div style={{ display: 'flex', gap: 18 }}>
              <button
                className="btn btn--quiet danger"
                type="button"
                onClick={() => {
                  game().resetProgress();
                  setConfirm(false);
                  setDone(true);
                }}
              >
                Sì, azzera
              </button>
              <button className="btn btn--quiet" type="button" onClick={() => setConfirm(false)}>
                No
              </button>
            </div>
          </div>
        )}
      </div>
      <button className="btn btn--quiet" type="button" onClick={back}>
        Indietro
      </button>
    </>
  );
}

function Controls({ back }: { back: () => void }) {
  const rows: [string, string][] = [
    ['W A S D / frecce', 'cammina e gira la visuale'],
    ['Shift', 'corri'],
    ['Spazio', 'salta'],
    ['V', 'cambia distanza (Standard / Lontana / Ampia)'],
    ['F', 'prendi l’aereo per un altro luogo'],
    ['Trascina / rotella', 'guarda intorno / zoom'],
    ['E', 'rivivi un ricordo'],
    ['C', 'cambia inquadratura'],
    ...(import.meta.env.DEV ? ([['X', 'seleziona oggetti da modificare/togliere']] as [string, string][]) : []),
    ['1 2 3 4', 'saluta, sorride, si siede, si guarda intorno'],
    ['M', 'audio'],
    ['Esc', 'pausa'],
    ['F3', 'prestazioni'],
  ];
  return (
    <>
      <h2>Comandi</h2>
      <div className="controls">
        {rows.map(([k, v]) => (
          <span key={k} style={{ display: 'contents' }}>
            <span>{k}</span>
            <span>{v}</span>
          </span>
        ))}
      </div>
      <div style={{ marginTop: 26 }}>
        <button className="btn btn--quiet" type="button" onClick={back}>
          Indietro
        </button>
      </div>
    </>
  );
}
