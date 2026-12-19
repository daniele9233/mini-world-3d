/** Loading screen, title, fly-in hint. */
import { director } from '../story/director';
import { useGame } from '../store/game';
import { useZone } from '../world/zone';

export function Loading() {
  const phase = useGame((s) => s.phase);
  const p = useGame((s) => s.loadProgress);
  return (
    <div className={`loading${phase === 'loading' ? '' : ' hidden'}`} aria-hidden={phase !== 'loading'}>
      <div className="loading__inner">
        <h1 className="loading__title">Il nostro piccolo mondo</h1>
        <div className="loading__bar" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(p * 100)}>
          <div className="loading__fill" style={{ transform: `scaleX(${Math.max(0.02, p)})` }} />
        </div>
        <div className="loading__note">{p < 0.98 ? 'Sto preparando la piazza' : 'Quasi pronto'}</div>
      </div>
    </div>
  );
}

export function Title() {
  const phase = useGame((s) => s.phase);
  const on = phase === 'title';
  const arrivo = useZone((s) => (s.totale ? Math.floor((100 * s.arrivati) / s.totale) : 100));
  return (
    <section className={`title${on ? '' : ' hidden'}`} aria-hidden={!on}>
      <div className="title__kicker">Una storia da attraversare</div>
      <h1 className="title__name">
        Il nostro
        <br />
        <em>piccolo mondo</em>
      </h1>
      <div className="title__rule" />
      <button className="btn" type="button" tabIndex={on ? 0 : -1} onClick={() => director.start()}>
        Inizia
      </button>
      <div className="title__note">{arrivo < 100 ? `Il resto del mondo sta arrivando… ${arrivo}%` : "Meglio con l'audio acceso"}</div>
    </section>
  );
}

export function FlyInHint() {
  const phase = useGame((s) => s.phase);
  return <div className={`skip fade${phase === 'flyin' ? '' : ' hidden'}`}>Un tasto per saltare</div>;
}
