/** Things on screen while playing: control hints that fade away, camera view pills, the E prompt, the area name. */
import { useEffect, useState, useSyncExternalStore } from 'react';
import { CAMERA_VIEWS } from '../camera/thirdPerson';
import { input } from '../interactions/input';
import { WORLD_PLACES, regionAt } from '../story/corralejo';
import { director } from '../story/director';
import { globeFlight } from '../story/globeFlight';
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
  const flying = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => globeFlight.active,
  );
  if (phase !== 'play' || !hud || flying) return null;
  const curRegion = regionAt(runtime.player.pos);
  return (
    <div className="view-bar interactive" role="toolbar" aria-label="Visuale e viaggi">
      <div className="flight-wrap">
        <button
          type="button"
          className={`view-pill view-pill--fly${flightMenuOpen ? ' active' : ''}`}
          aria-expanded={flightMenuOpen}
          title="Prendi l'aereo per volare in un altro luogo (tasto F)"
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
              <span>Dove vuoi volare?</span>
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
              {WORLD_PLACES.map((p) => {
                const here = curRegion === p.region && (p.id === 'piazza' || p.id === 'roma');
                return (
                  <button
                    key={p.id}
                    type="button"
                    role="menuitem"
                    className={`flight-item${here ? ' here' : ''}`}
                    onClick={(e) => {
                      e.currentTarget.blur();
                      director.flyTo(p);
                    }}
                  >
                    <span className="flight-item__name">
                      <span className="flight-item__dot" aria-hidden="true" />
                      {p.label}
                    </span>
                    <span className="flight-item__sub">{p.subtitle}</span>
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

export function FlightOverlay() {
  const hud = useGame((s) => s.hud);
  const dest = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => (globeFlight.active ? globeFlight.dest : null),
  );
  const camMode = useSyncExternalStore(
    (cb) => globeFlight.subscribe(cb),
    () => globeFlight.camMode,
  );
  if (!dest || !hud) return null;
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
  const [label, setLabel] = useState('');
  useEffect(() => {
    if (prompt) setLabel(prompt.label);
  }, [prompt]);
  return (
    <div className={`prompt${prompt && hud ? ' on' : ''}`} aria-live="polite">
      <span className="key">E</span>
      {label}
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
