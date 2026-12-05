/** The card of a memory: a letter-like sheet with title, date, text and an optional photo. */
import { useEffect, useState } from 'react';
import { assetUrl, imageExists } from '../components/assets';
import { director } from '../story/director';
import { story, type Memory } from '../story/memories';
import { useGame } from '../store/game';

export function MemoryCard() {
  const id = useGame((s) => s.memory);
  const open = useGame((s) => s.cardOpen);
  const [m, setM] = useState<Memory | null>(null);
  const [photo, setPhoto] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    const mem = story.byId(id) ?? null;
    setM(mem);
    setPhoto(null);
    const src = mem?.media[0]?.src;
    if (src) void imageExists(src).then((ok) => ok && setPhoto(src));
  }, [id]);

  return (
    <div className="card-wrap" aria-hidden={!open}>
      <article className={`card${open ? ' on' : ''}`} role="dialog" aria-label={m?.title ?? 'Ricordo'} style={{ pointerEvents: open ? 'auto' : 'none' }}>
        {m && (
          <>
            {m.location && <div className="card__place">{m.location}</div>}
            <h2 className="card__title">{m.title}</h2>
            {m.date && <div className="card__date">{m.date}</div>}
            {photo && (
              <figure className="card__photo">
                <img src={assetUrl(photo)} alt={m.media[0]?.alt ?? ''} draggable={false} />
              </figure>
            )}
            <p className="card__text">{m.description}</p>
            <div className="card__foot">
              <span className="card__hint">
                <span className="key">E</span> o <span className="key">Esc</span> per chiudere
              </span>
              <button className="btn" type="button" tabIndex={open ? 0 : -1} onClick={() => director.closeCard()}>
                Chiudi
              </button>
            </div>
          </>
        )}
      </article>
    </div>
  );
}
