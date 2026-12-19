'use client';

// A question in the middle of a note, written as a ```check block (JSON).
// The rest of the note stays hidden until the reader answers it correctly
// (the hiding is done in globals.css: .check:not(.done) ~ *).
//
//   {
//     "tag": "Predict",                 optional label. Default: "Stop and think"
//     "q": "The question",
//     "options": ["A", "B", "C"],
//     "answer": 1,                      or [0, 2] for "select two"
//     "hints": ["Why A is wrong", null, "Why C is wrong"],     optional
//     "why": "Shown when the answer is correct"
//   }
//
// A correct answer is kept in this browser (localStorage), so a second
// visit to the note is not locked.
import { useEffect, useState } from 'react';

export type CheckSpec = {
  tag?: string;
  q: string;
  options: string[];
  answer: number | number[];
  hints?: (string | null)[];
  why?: string;
};

export default function Check({ spec }: { spec: CheckSpec }) {
  const multi = Array.isArray(spec.answer);
  const want = multi ? [...(spec.answer as number[])].sort() : [spec.answer as number];
  const [picked, setPicked] = useState<number[]>([]);
  const [tried, setTried] = useState<number[] | null>(null);
  const [done, setDone] = useState(false);
  const [key, setKey] = useState('');

  useEffect(() => {
    const k = `sql-ai-dev-check:${window.location.pathname}:${spec.q}`;
    setKey(k);
    try {
      if (localStorage.getItem(k)) {
        setDone(true);
        setPicked(want);
      }
    } catch {}
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [spec.q]);

  function submit(choice: number[]) {
    const sorted = [...choice].sort();
    if (sorted.length === want.length && sorted.every((v, i) => v === want[i])) {
      setDone(true);
      setTried(null);
      try {
        localStorage.setItem(key, '1');
      } catch {}
    } else {
      setTried(sorted);
    }
  }

  function pick(i: number) {
    if (done) return;
    if (!multi) {
      setPicked([i]);
      return submit([i]);
    }
    setTried(null);
    setPicked((p) => (p.includes(i) ? p.filter((x) => x !== i) : [...p, i]));
  }

  function again() {
    setDone(false);
    setPicked([]);
    setTried(null);
    try {
      localStorage.removeItem(key);
    } catch {}
  }

  const wrongHint = tried && !multi ? spec.hints?.[tried[0]] : null;

  return (
    <div className={`check${done ? ' done' : ''}`}>
      <p className="check-tag">
        <span>{spec.tag ?? 'Stop and think'}</span>
        {multi && !done && <em>Select {want.length}</em>}
        {done && (
          <button type="button" className="check-again" onClick={again}>
            Try again
          </button>
        )}
      </p>
      <p className="check-q">{spec.q}</p>
      <div className="opts">
        {spec.options.map((o, i) => {
          const on = picked.includes(i);
          const cls = done ? (want.includes(i) ? 'right' : undefined) : tried?.includes(i) && !multi ? 'wrong' : on ? 'on' : undefined;
          return (
            <button type="button" key={i} className={cls} aria-pressed={on} disabled={done} onClick={() => pick(i)}>
              {o}
            </button>
          );
        })}
      </div>
      {multi && !done && (
        <button type="button" className="check-go" disabled={picked.length !== want.length} onClick={() => submit(picked)}>
          Check
        </button>
      )}
      {done && (
        <p className="why right">
          <b>Correct.</b> {spec.why}
        </p>
      )}
      {!done && tried && (
        <p className="why wrong">
          <b>Not quite.</b> {wrongHint ?? (multi ? 'One or more of your selections is wrong. Change them and check again.' : 'Think again, then try another answer.')}
        </p>
      )}
      {!done && <p className="check-lock">The lesson continues when you answer correctly.</p>}
    </div>
  );
}
