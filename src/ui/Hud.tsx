/** Things on screen while playing: control hints that fade away, camera view pills, the E prompt, the area name. */
import { useEffect, useState } from 'react';
import { CAMERA_VIEWS } from '../camera/thirdPerson';
import { input } from '../interactions/input';
import { director } from '../story/director';
import { useGame, type CameraView } from '../store/game';

const VIEW_LIST: readonly CameraView[] = ['near', 'mid', 'far'];

export function Hints() {
  const phase = useGame((s) => s.phase);
  const hud = useGame((s) => s.hud);
  const seen = useGame((s) => s.hintsSeen);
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
  const on = shown && !seen && hud && phase === 'play';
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
  if (phase !== 'play' || !hud) return null;
  return (
    <div className="view-bar interactive" role="toolbar" aria-label="Visuale">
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
