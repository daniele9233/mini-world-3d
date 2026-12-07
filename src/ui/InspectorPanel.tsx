/**
 * Dev-only floating review drawer: lets Daniele click 3D objects to mark them ("togli", "sposta", "modifica"),
 * add a quick note, jump between Piazza / P1 / P4, and save structured JSON + annotated screenshots to disk for the AI.
 */
import { rig } from '../camera/rig';
import { player } from '../physics/player';
import { director } from '../story/director';
import { WORLD_PLACES } from '../story/corralejo';
import { useGame } from '../store/game';
import { useFeedback, type PinAction } from '../components/feedbackStore';

const ACTIONS: { id: PinAction; label: string }[] = [
  { id: 'togli', label: 'Togli' },
  { id: 'sposta', label: 'Sposta' },
  { id: 'modifica', label: 'Modifica' },
  { id: 'altro', label: 'Nota' },
];

function jumpTo(x: number, y: number, heading: number, z = 0) {
  director.cancelSeat();
  director.backToThird();
  player.teleport(x, y, heading, z);
  rig.third.reset();
  rig.third.alignBehind();
  rig.cut();
}

export function InspectorPanel() {
  const phase = useGame((s) => s.phase);
  const hud = useGame((s) => s.hud);
  const pickMode = useGame((s) => s.pickMode);
  const setPickMode = useGame((s) => s.setPickMode);

  const pins = useFeedback((s) => s.pins);
  const hover = useFeedback((s) => s.hover);
  const activeId = useFeedback((s) => s.activeId);
  const saving = useFeedback((s) => s.saving);
  const status = useFeedback((s) => s.status);
  const updatePin = useFeedback((s) => s.updatePin);
  const removePin = useFeedback((s) => s.removePin);
  const clearPins = useFeedback((s) => s.clearPins);
  const setActiveId = useFeedback((s) => s.setActiveId);
  const saveToDisk = useFeedback((s) => s.saveToDisk);

  if (!import.meta.env.DEV || phase !== 'play' || !hud || !pickMode) return null;

  return (
    <aside className="inspector interactive" aria-label="Selezione oggetti 3D">
      <div className="inspector__head">
        <div>
          <div className="inspector__title">Seleziona oggetti 3D</div>
          <div className="inspector__sub">Click sinistro = segna · Destro = ruota · WASD = cammina</div>
        </div>
        <button type="button" className="inspector__x" title="Chiudi (X / Esc)" onClick={() => setPickMode(false)}>
          ×
        </button>
      </div>

      <div className="inspector__jumps">
        <button type="button" onClick={(e) => { e.currentTarget.blur(); jumpTo(3.4, -11.5, -0.276); }}>
          → Piazza
        </button>
        <button type="button" onClick={(e) => { e.currentTarget.blur(); jumpTo(11.12, -118.4, -1.88, 2.4); }}>
          → Dune (P2)
        </button>
        <button type="button" onClick={(e) => { e.currentTarget.blur(); jumpTo(83.08, -170.48, -2.09); }}>
          → Mare (P4)
        </button>
        <button type="button" onClick={(e) => { e.currentTarget.blur(); jumpTo(38.29, -171.37, -2.91); }}>
          → Tapas (P5)
        </button>
        <button
          type="button"
          onClick={(e) => {
            e.currentTarget.blur();
            const carmen = WORLD_PLACES.find((p) => p.id === 'carmen');
            if (carmen) jumpTo(carmen.pole[0], carmen.pole[1], carmen.heading, carmen.z);
          }}
        >
          → ALE-HOP
        </button>
        <button
          type="button"
          onClick={(e) => {
            e.currentTarget.blur();
            const roma = WORLD_PLACES.find((p) => p.id === 'roma');
            if (roma) jumpTo(roma.pole[0], roma.pole[1], roma.heading, roma.z);
          }}
        >
          → La Mangiatoia
        </button>
      </div>

      <div className="inspector__hover">
        {hover ? (
          <>
            <strong>{hover.area}</strong> · <span>{hover.material}</span>
            {hover.instanceId !== null ? ` #${hover.instanceId}` : ''}
            {hover.corralejo && (
              <span className="inspector__coords">
                {' '}
                (cx {hover.corralejo[0]}, cy {hover.corralejo[1]})
              </span>
            )}
          </>
        ) : (
          <span>Passa il cursore su un elemento 3D e clicca per segnarlo</span>
        )}
      </div>

      <div className="inspector__list">
        {pins.length === 0 ? (
          <div className="inspector__empty">
            Nessun elemento segnato. Clicca su qualsiasi cosa nella scena che vuoi togliere o cambiare: salverò
            coordinate esatte e screenshot col mirino.
          </div>
        ) : (
          pins.map((p) => (
            <div
              key={p.id}
              className={`pin-card${p.id === activeId ? ' active' : ''}`}
              onClick={() => setActiveId(p.id)}
            >
              <div className="pin-card__top">
                <span className="pin-card__num">#{p.num}</span>
                <div className="pin-card__meta">
                  <div>
                    <strong>{p.area}</strong> · {p.material}
                    {p.instanceId !== null ? ` #${p.instanceId}` : ''}
                  </div>
                  <div className="pin-card__coords">
                    {p.corralejo
                      ? `Corralejo (${p.corralejo[0]}, ${p.corralejo[1]}, z ${p.corralejo[2]})`
                      : `Polo (${p.pole[0]}, ${p.pole[1]}, z ${p.pole[2]})`}
                  </div>
                </div>
                <button
                  type="button"
                  className="pin-card__del"
                  title="Rimuovi questo segnaposto"
                  onClick={(e) => {
                    e.stopPropagation();
                    removePin(p.id);
                  }}
                >
                  ×
                </button>
              </div>

              {p.shotDataUrl && <img className="pin-card__shot" src={p.shotDataUrl} alt={`Segnaposto #${p.num}`} />}

              <div className="pin-card__actions">
                {ACTIONS.map((a) => (
                  <button
                    key={a.id}
                    type="button"
                    aria-pressed={p.action === a.id}
                    onClick={(e) => {
                      e.stopPropagation();
                      updatePin(p.id, { action: a.id });
                    }}
                  >
                    {a.label}
                  </button>
                ))}
              </div>

              <input
                type="text"
                className="pin-card__note"
                placeholder="Nota breve (es. togli questa barca / sposta la palma)..."
                value={p.note}
                onChange={(e) => updatePin(p.id, { note: e.currentTarget.value })}
                onClick={(e) => e.stopPropagation()}
              />
            </div>
          ))
        )}
      </div>

      {status && <div className="inspector__status">{status}</div>}

      <div className="inspector__foot">
        <button
          type="button"
          className="inspector__save"
          disabled={saving || pins.length === 0}
          onClick={() => void saveToDisk()}
        >
          {saving ? 'Salvataggio...' : `Salva segnalazioni (${pins.length})`}
        </button>
        {pins.length > 0 && (
          <button type="button" className="inspector__clear" onClick={clearPins}>
            Pulisci
          </button>
        )}
      </div>
    </aside>
  );
}
