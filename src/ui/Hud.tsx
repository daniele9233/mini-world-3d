/** Things on screen while playing: control hints that fade away, camera view pills, the E prompt, the area name. */
import { useEffect, useState, useSyncExternalStore } from 'react';
import { CAMERA_VIEWS } from '../camera/thirdPerson';
import { input } from '../interactions/input';
import { WORLD_PLACES, regionAt } from '../story/corralejo';
import { arrivata, chiedi, useZone } from '../world/zone';
import { director } from '../story/director';
import { FREE_ALT_MAX, globeFlight } from '../story/globeFlight';
import { vespa } from '../story/vespa';
import { runtime } from '../store/runtime';
import { useGame, type CameraView } from '../store/game';

const VIEW_LIST: readonly CameraView[] = ['near', 'mid', 'far'];

export function Hints() {
  const phase = useGame((s) => s.phase);
  const hud = useGame((s) => s.hud);
  const seen = useGame((s) => s.hintsSeen);
  const flying = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => globeFlight.active,
  );
  const [shown, setShown] = useState(false);
  useEffect(() => {
    if (phase !== 'play' || seen) return;
    const start = performance.now();
    const t = setTimeout(() => setShown(true), 900);
    const id = setInterval(() => {
      const enough = input.moved && input.looked;
      if (enough || performance.now() - start > 16000) {
        setShown(false);
        useGame.setState({ hintsSeen: true });
      }
    }, 500);
    return () => {
      clearTimeout(t);
      clearInterval(id);
    };
  }, [phase, seen]);
  const on = shown && !seen && hud && phase === 'play' && !flying;
  return (
    <div className={`hints${on ? '' : ' hidden'}`} aria-hidden={!on}>
      <span className="hint">
        <span className="key">W</span>
        <span className="key">A</span>
        <span className="key">S</span>
        <span className="key">D</span> cammina e gira
      </span>
      <span className="hint">
        <span className="key">Shift</span> corri
      </span>
      <span className="hint">
        <span className="key">Spazio</span> salta
      </span>
      <span className="hint">
        <span className="key">V</span> distanza vista
      </span>
      <span className="hint">
        <span className="key">F</span> vola in aereo
      </span>
      <span className="hint">
        <span className="key">C</span> inquadratura
      </span>
      <span className="hint">
        <span className="key">Esc</span> pausa
      </span>
    </div>
  );
}

export function ViewBar() {
  const phase = useGame((s) => s.phase);
  const hud = useGame((s) => s.hud);
  const view = useGame((s) => s.cameraView);
  const setCameraView = useGame((s) => s.setCameraView);
  const pickMode = useGame((s) => s.pickMode);
  const setPickMode = useGame((s) => s.setPickMode);
  const flightMenuOpen = useGame((s) => s.flightMenuOpen);
  const setFlightMenuOpen = useGame((s) => s.setFlightMenuOpen);
  const mancano = useZone((s) => s.mancano);
  const flying = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => globeFlight.active,
  );
  const riding = useSyncExternalStore(
    (cb) => vespa.subscribe(cb),
    () => vespa.riding,
  );
  if (phase !== 'play' || !hud || flying) return null;
  const curRegion = regionAt(runtime.player.pos);
  return (
    <div className="view-bar interactive" role="toolbar" aria-label="Visuale e viaggi">
      <button
        type="button"
        className="view-pill view-pill--fly"
        title="Decolla e pilota liberamente l'aereo dove vuoi nel mini mondo"
        onClick={(e) => {
          e.currentTarget.blur();
          director.flyFree();
        }}
      >
        <span className="fly-ico" aria-hidden="true">✈</span> Pilota aereo
      </button>
      <div className="flight-wrap">
        <button
          type="button"
          className={`view-pill view-pill--fly${flightMenuOpen ? ' active' : ''}`}
          aria-expanded={flightMenuOpen}
          title="Scegli una destinazione o richiama la Vespa (tasto F)"
          onClick={(e) => {
            e.currentTarget.blur();
            setFlightMenuOpen(!flightMenuOpen);
          }}
        >
          <span className="fly-ico" aria-hidden="true">✈</span> Vola <span className="view-key">F</span>
        </button>
        {flightMenuOpen && (
          <div className="flight-menu" role="menu" aria-label="Dove vuoi volare">
            <div className="flight-menu__head">
              <span>Viaggi e veicoli</span>
              <button
                type="button"
                className="flight-menu__close"
                aria-label="Chiudi"
                onClick={() => setFlightMenuOpen(false)}
              >
                ×
              </button>
            </div>
            <div className="flight-menu__list">
              <button
                type="button"
                role="menuitem"
                className="flight-item"
                onClick={(e) => {
                  e.currentTarget.blur();
                  director.flyFree();
                }}
              >
                <span className="flight-item__name">
                  <span className="flight-item__dot" aria-hidden="true" />
                  ✈ Pilota l&apos;aereo (Volo libero)
                </span>
                <span className="flight-item__sub">Spazio sali · Q o Shift scendi · E atterra</span>
              </button>
              <button
                type="button"
                role="menuitem"
                className="flight-item"
                onClick={(e) => {
                  e.currentTarget.blur();
                  if (riding) director.dismountVespa();
                  else director.summonVespa();
                }}
              >
                <span className="flight-item__name">
                  <span className="flight-item__dot" aria-hidden="true" />
                  {riding ? '🛵 Scendi dalla Vespa' : '🛵 Porta qui la Vespa rossa'}
                </span>
                <span className="flight-item__sub">Guida liberamente ovunque (E per salire)</span>
              </button>
              {WORLD_PLACES.map((p) => {
                const qui = arrivata(mancano, p.id);
                const here = curRegion === p.region && (p.id === 'piazza' || p.id === 'roma');
                return (
                  <button
                    key={p.id}
                    type="button"
                    role="menuitem"
                    className={`flight-item${here ? ' here' : ''}`}
                    aria-disabled={!qui}
                    onClick={(e) => {
                      e.currentTarget.blur();
                      if (qui) director.flyTo(p);
                      else chiedi(p.id);
                    }}
                  >
                    <span className="flight-item__name">
                      <span className="flight-item__dot" aria-hidden="true" />
                      {p.label}
                    </span>
                    <span className="flight-item__sub">{qui ? p.subtitle : 'Sta arrivando…'}</span>
                  </button>
                );
              })}
            </div>
          </div>
        )}
      </div>
      <div className="view-pills" title="Cambia distanza della telecamera (tasto V)">
        {VIEW_LIST.map((v) => (
          <button
            key={v}
            type="button"
            className="view-pill"
            aria-pressed={view === v}
            onClick={(e) => {
              e.currentTarget.blur();
              director.backToThird();
              setCameraView(v);
            }}
          >
            {CAMERA_VIEWS[v].label}
          </button>
        ))}
        <span className="view-key">V</span>
      </div>
      {import.meta.env.DEV && (
        <button
          type="button"
          className={`view-pill view-pill--pick${pickMode ? ' active' : ''}`}
          aria-pressed={pickMode}
          title="Attiva selezione 3D per segnare oggetti da togliere o modificare (tasto X)"
          onClick={(e) => {
            e.currentTarget.blur();
            setPickMode(!pickMode);
          }}
        >
          {pickMode ? 'Selezione attiva (X)' : 'Seleziona oggetti (X)'}
        </button>
      )}
    </div>
  );
}

function Altimeter() {
  const [height, setHeight] = useState(0);
  useEffect(() => {
    const timer = window.setInterval(() => setHeight(Math.round(globeFlight.altitude)), 80);
    return () => window.clearInterval(timer);
  }, []);
  return <span className="flight-alt" aria-live="off">
    {height} m{height >= FREE_ALT_MAX ? ' · max' : height <= 7 ? ' · min' : ''}
  </span>;
}

export function FlightOverlay() {
  const hud = useGame((s) => s.hud);
  const active = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => globeFlight.active,
  );
  const mode = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => globeFlight.mode,
  );
  const dest = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => (globeFlight.active ? globeFlight.dest : null),
  );
  const overZone = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => globeFlight.overZone,
  );
  const landing = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => globeFlight.freeLanding,
  );
  const camMode = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => globeFlight.camMode,
  );
  if (!active || !hud) return null;
  if (mode === 'free') {
    return (
      <div className="flight-toast flight-free interactive" role="status" aria-live="polite">
        <div className="flight-toast__route">
          <span className="fly-ico" aria-hidden="true">✈</span>
          <span>
            {landing ? (
              <em>Atterraggio in corso…</em>
            ) : (
              <>
                <Altimeter />{overZone ? <> · <em>{overZone}</em></> : null}
                <small className="flight-keys">WASD guida · Spazio sali · Q o Shift scendi</small>
              </>
            )}
          </span>
        </div>
        <button
          type="button"
          className="flight-toast__skip"
          title="Cambia telecamera di volo tra vista dietro l'aereo e vista globale (tasto C)"
          onClick={(e) => {
            e.currentTarget.blur();
            globeFlight.toggleCamMode();
          }}
        >
          {camMode === 'chase' ? 'Vista: Aereo (C)' : 'Vista: Globo (C)'}
        </button>
        {!landing && (
          <button
            type="button"
            className="flight-toast__skip"
            title="Atterra dolcemente nel punto sotto l'aereo (tasto E)"
            onClick={(e) => {
              e.currentTarget.blur();
              globeFlight.landHere();
            }}
          >
            Atterra qui (E)
          </button>
        )}
      </div>
    );
  }
  if (!dest) return null;
  return (
    <div className="flight-toast interactive" role="status" aria-live="polite">
      <div className="flight-toast__route">
        <span className="fly-ico" aria-hidden="true">✈</span>
        <span>
          In volo verso <em>{dest.label}</em>
          {dest.subtitle ? <small> · {dest.subtitle}</small> : null}
        </span>
      </div>
      <button
        type="button"
        className="flight-toast__skip"
        title="Cambia telecamera di volo tra vista dietro l'aereo e vista globale (tasto C)"
        onClick={(e) => {
          e.currentTarget.blur();
          globeFlight.toggleCamMode();
        }}
      >
        {camMode === 'chase' ? 'Vista: Aereo (C)' : 'Vista: Globo (C)'}
      </button>
      <button
        type="button"
        className="flight-toast__skip"
        onClick={(e) => {
          e.currentTarget.blur();
          globeFlight.skip();
        }}
      >
        Atterra subito
      </button>
    </div>
  );
}

export function Prompt() {
  const prompt = useGame((s) => s.prompt);
  const hud = useGame((s) => s.hud);
  const riding = useSyncExternalStore(
    (cb) => vespa.subscribe(cb),
    () => vespa.riding,
  );
  const [label, setLabel] = useState('');
  useEffect(() => {
    if (prompt) setLabel(prompt.label);
  }, [prompt]);
  const onClick = () => {
    if (!prompt) return;
    if (prompt.id === 'vespa:mount') director.mountVespa();
    else if (prompt.id === 'vespa:dismount') director.dismountVespa();
  };
  const clickable = prompt?.id === 'vespa:mount' || prompt?.id === 'vespa:dismount';
  return (
    <div
      className={`prompt${prompt && hud ? ' on' : ''}${clickable ? ' interactive' : ''}`}
      aria-live="polite"
      onClick={clickable ? onClick : undefined}
      style={clickable ? { cursor: 'pointer' } : undefined}
    >
      <span className="key">E</span>
      {label}
      {riding && prompt?.id === 'vespa:dismount' ? (
        <span style={{ opacity: 0.78, marginLeft: 10, fontSize: '0.88em' }}>· WASD/Frecce · S/↓ retromarcia · Shift turbo</span>
      ) : null}
    </div>
  );
}

export function AreaName() {
  const name = useGame((s) => s.areaName);
  const hud = useGame((s) => s.hud);
  const [text, setText] = useState('');
  useEffect(() => {
    if (name) setText(name);
  }, [name]);
  return <div className={`area${name && hud ? ' on' : ''}`}>{text}</div>;
}

export function MuteMark() {
  const muted = useGame((s) => s.muted);
  const phase = useGame((s) => s.phase);
  return <div className={`mute-mark fade${muted && phase !== 'loading' ? '' : ' hidden'}`}>Audio spento</div>;
}
