/** Caricamento prima della pagina del te': una tazza che si riempie mentre si scarica e si prepara tutto. */
export function TeCarica({ progresso, via }: { progresso: number; via: boolean }) {
  const p = Math.max(0, Math.min(1, progresso));
  const pct = Math.round(p * 100);
  return (
    <div className={`te-carica${via ? ' via' : ''}`} aria-hidden={via}>
      <div className="te-tazza" aria-hidden="true">
        <div className="te-tazza__manico" />
        <div className="te-tazza__corpo">
          <div className="te-tazza__te" style={{ transform: `translateY(${(1 - p * 0.86) * 100}%)` }}>
            <div className="te-tazza__onda" />
          </div>
        </div>
      </div>
      <p className="te-carica__n" role="progressbar" aria-label="Caricamento" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct}>
        {pct}%
      </p>
      <p className="te-carica__t">Sto preparando il tè di Bimbi…</p>
    </div>
  );
}
