'use client';

// An animated GROUP BY, written in a note as a ```groupby block (JSON).
// The rows of a small table go, one by one, into a box for each group.
// Each box keeps a running value for each aggregate. At the end, each box
// becomes one row of the result.
//
//   {
//     "title": "...",
//     "sql": ["SELECT Color, COUNT(*) AS N", "FROM Product", "GROUP BY Color"],
//     "columns": ["ID", "Color", "Price"],
//     "rows": [[680, "Black", 1400], [994, null, 54]],
//     "where": { "column": "Price", "op": ">", "value": 30 },     optional
//     "groupBy": ["Color"],
//     "aggregates": [{ "fn": "COUNT", "column": "*", "as": "N" },
//                    { "fn": "SUM", "column": "Price", "as": "Total" }],
//     "having": { "as": "N", "op": ">=", "value": 2 },             optional
//     "mode": "hash"            or "sort": sort first, then one open group
//   }
//
// fn: COUNT, SUM, MIN, MAX, AVG.   op: =, <>, >, >=, <, <=.
import { useEffect, useMemo, useState } from 'react';

type Cell = string | number | null;
type Agg = { fn: 'COUNT' | 'SUM' | 'MIN' | 'MAX' | 'AVG'; column: string; as: string };
export type GroupingSpec = {
  title?: string;
  sql?: string[];
  columns: string[];
  rows: Cell[][];
  where?: { column: string; op: string; value: Cell };
  groupBy: string[];
  aggregates: Agg[];
  having?: { as: string; op: string; value: Cell };
  mode?: 'hash' | 'sort';
};

type RowState = 'todo' | 'now' | 'done' | 'out';
type Group = {
  id: string;
  keys: Cell[];
  color: number;
  members: Cell[];
  acc: { sum: number | null; n: number; min: Cell; max: Cell }[];
  closed: boolean;
  dropped?: boolean;
};
type Frame = {
  phase: 'from' | 'where' | 'sort' | 'group' | 'having' | 'select';
  title: string;
  text: string;
  order: number[];
  rows: RowState[];
  rowGroup: (number | null)[];
  groups: Group[];
  touched: string | null;
  result: Group[];
};

const COLORS = ['#1668b8', '#c0283a', '#2b7a4b', '#b97500', '#6d3fd1', '#0e7490', '#be123c', '#3f6212'];
const STEP_MS = 2200;
const show = (v: Cell) => (v === null ? 'NULL' : String(v));
const fmt = (n: number) => (Number.isInteger(n) ? String(n) : n.toFixed(2));

function test(v: Cell, op: string, x: Cell): boolean {
  if (v === null || x === null) return false; // a comparison with NULL is never true
  switch (op) {
    case '=': return v === x;
    case '<>': return v !== x;
    case '>': return v > x;
    case '>=': return v >= x;
    case '<': return v < x;
    case '<=': return v <= x;
    default: return true;
  }
}

function value(g: Group, i: number, a: Agg): string {
  const s = g.acc[i];
  if (a.fn === 'COUNT') return String(s.n);
  if (a.fn === 'SUM') return s.sum === null ? 'NULL' : fmt(s.sum);
  if (a.fn === 'AVG') return s.sum === null || s.n === 0 ? 'NULL' : fmt(s.sum / s.n);
  return show(a.fn === 'MIN' ? s.min : s.max);
}

function raw(g: Group, i: number, a: Agg): Cell {
  const s = g.acc[i];
  if (a.fn === 'COUNT') return s.n;
  if (a.fn === 'SUM') return s.sum;
  if (a.fn === 'AVG') return s.sum === null || s.n === 0 ? null : s.sum / s.n;
  return a.fn === 'MIN' ? s.min : s.max;
}

const label = (a: Agg) => `${a.fn}(${a.column})`;
const clone = (gs: Group[]) => gs.map((g) => ({ ...g, members: [...g.members], acc: g.acc.map((s) => ({ ...s })) }));

function build(spec: GroupingSpec): Frame[] {
  const { columns, rows, groupBy, aggregates, where, having } = spec;
  const col = (name: string) => columns.indexOf(name);
  const keyCols = groupBy.map(col);
  const n = rows.length;
  const frames: Frame[] = [];
  let order = rows.map((_, i) => i);
  const state: RowState[] = rows.map(() => 'todo');
  const rowGroup: (number | null)[] = rows.map(() => null);
  let groups: Group[] = [];
  let result: Group[] = [];
  const snap = (phase: Frame['phase'], title: string, text: string, touched: string | null = null) =>
    frames.push({ phase, title, text, order: [...order], rows: [...state], rowGroup: [...rowGroup], groups: clone(groups), touched, result: clone(result) });

  snap('from', `FROM: ${n} rows, no groups yet.`, 'The engine has the rows of the table. Nothing is grouped.');

  if (where) {
    const wc = col(where.column);
    let out = 0;
    rows.forEach((r, i) => {
      if (!test(r[wc], where.op, where.value)) { state[i] = 'out'; out++; }
    });
    snap('where', `WHERE runs first: ${out} of ${n} rows are removed.`,
      `Only rows where ${where.column} ${where.op} ${show(where.value)} is true stay. The removed rows never reach a group.`);
  }

  const keyOf = (r: Cell[]) => keyCols.map((c) => r[c]);
  const idOf = (k: Cell[]) => JSON.stringify(k);
  const name = (k: Cell[]) => k.map(show).join(' + ');

  if (spec.mode === 'sort') {
    const rank = (v: Cell) => (v === null ? '' : typeof v === 'number' ? String(v).padStart(12, '0') : `~${v}`);
    order = [...order].sort((a, b) => {
      const ka = keyOf(rows[a]).map(rank).join('|');
      const kb = keyOf(rows[b]).map(rank).join('|');
      return ka < kb ? -1 : ka > kb ? 1 : a - b;
    });
    snap('sort', `Sort the rows by ${groupBy.join(', ')}.`,
      'Now rows with the same value are next to each other. NULL sorts first. With an index on the column, this step is free: the order is already there.');
  }

  const live = order.filter((i) => state[i] !== 'out');
  live.forEach((i, pos) => {
    const r = rows[i];
    const k = keyOf(r);
    const id = idOf(k);
    let g = groups.find((x) => x.id === id && !x.closed);
    let closedName = '';
    if (spec.mode === 'sort' && !g) {
      const open = groups.find((x) => !x.closed);
      if (open) { open.closed = true; result.push(open); closedName = name(open.keys); }
    }
    const isNew = !g;
    if (!g) {
      g = { id, keys: k, color: groups.length % COLORS.length, members: [], closed: false,
        acc: aggregates.map(() => ({ sum: null, n: 0, min: null, max: null })) };
      groups.push(g);
    }
    const changes: string[] = [];
    aggregates.forEach((a, ai) => {
      const s = g!.acc[ai];
      const before = value(g!, ai, a);
      if (a.column === '*') s.n++;
      else {
        const v = r[col(a.column)];
        if (v !== null) {
          s.n++;
          if (typeof v === 'number') s.sum = (s.sum ?? 0) + v;
          if (s.min === null || v < s.min) s.min = v;
          if (s.max === null || v > s.max) s.max = v;
        }
      }
      const after = value(g!, ai, a);
      const skipped = a.column !== '*' && r[col(a.column)] === null;
      changes.push(skipped ? `${label(a)} skips the NULL` : isNew ? `${label(a)} = ${after}` : `${label(a)}: ${before} → ${after}`);
    });
    g.members.push(r[0]);
    state.forEach((s, j) => { if (s === 'now') state[j] = 'done'; });
    state[i] = 'now';
    rowGroup[i] = g.color;
    const what = groupBy.map((c, ci) => `${c} = ${show(k[ci])}`).join(', ');
    const lead = closedName
      ? `The value changed, so the group ${closedName} is finished and goes to the result. `
      : '';
    snap('group',
      `Row ${pos + 1} of ${live.length}: ${what}.`,
      `${lead}${isNew ? 'No box has this value. A new group starts' : `The box ${name(k)} exists. The row goes into it`}. ${changes.join('. ')}.`,
      g.id);
  });

  state.forEach((s, j) => { if (s === 'now') state[j] = 'done'; });
  groups.forEach((g) => { if (!g.closed) { g.closed = true; result.push(g); } });
  if (having) {
    const ai = aggregates.findIndex((a) => a.as === having.as);
    const a = aggregates[ai];
    const all = result;
    result = [];
    snap('group', `No more rows. ${groups.length} groups, and their values are final.`,
      'The boxes are complete. Now the engine can test a value of a full group. It could not do that before this moment.');
    let gone = 0;
    groups.forEach((g) => { if (!test(raw(g, ai, a), having.op, having.value)) { g.dropped = true; gone++; } });
    snap('having', `HAVING: ${gone} of ${groups.length} groups are removed.`,
      `The test ${label(a)} ${having.op} ${show(having.value)} runs one time for each box, on its final value. A box that fails is removed as a whole, with all its rows.`);
    result = all.filter((g) => !g.dropped);
  }
  result = [...result];
  groups = [...groups];
  snap('select', having
      ? `SELECT: ${result.length} groups are left, so ${result.length} rows in the result.`
      : `No more rows. ${result.length} groups, so ${result.length} rows in the result.`,
    spec.mode === 'sort'
      ? 'The last group is finished. Each group gave one row, in sorted order.'
      : 'Only now are the running values final. Each box becomes one row. The order of the boxes is not a sorted order.');
  return frames;
}

export default function Grouping({ spec }: { spec: GroupingSpec }) {
  const frames = useMemo(() => build(spec), [spec]);
  const [i, setI] = useState(0);
  const [playing, setPlaying] = useState(false);
  const atEnd = i >= frames.length - 1;

  useEffect(() => {
    if (!playing) return;
    if (atEnd) { setPlaying(false); return; }
    const t = setTimeout(() => setI((x) => x + 1), STEP_MS);
    return () => clearTimeout(t);
  }, [playing, i, atEnd]);

  const f = frames[i];
  const phases: { id: Frame['phase']; label: string }[] = [
    { id: 'from', label: 'FROM' },
    ...(spec.where ? [{ id: 'where' as const, label: 'WHERE' }] : []),
    ...(spec.mode === 'sort' ? [{ id: 'sort' as const, label: 'Sort' }] : []),
    { id: 'group', label: 'GROUP BY + aggregate' },
    ...(spec.having ? [{ id: 'having' as const, label: 'HAVING' }] : []),
    { id: 'select', label: 'SELECT' },
  ];
  const keyIdx = spec.groupBy.map((c) => spec.columns.indexOf(c));

  function play() {
    if (playing) return setPlaying(false);
    if (atEnd) setI(0);
    setPlaying(true);
  }
  function go(x: number) {
    setPlaying(false);
    setI(Math.max(0, Math.min(frames.length - 1, x)));
  }

  return (
    <div className="dg gb">
      <div className="fl-head">
        <b>{spec.title}</b>
        <span className="gb-phases">
          {phases.map((p) => (
            <span key={p.id} className={p.id === f.phase ? 'on' : undefined}>{p.label}</span>
          ))}
        </span>
      </div>
      {spec.sql && (
        <pre className="gb-sql">{spec.sql.join('\n')}</pre>
      )}

      <div className="gb-stage">
        <div className="gb-panel">
          <h5>The rows</h5>
          <table className="gb-rows">
            <thead>
              <tr>{spec.columns.map((c, ci) => <th key={c} className={keyIdx.includes(ci) ? 'key' : undefined}>{c}</th>)}</tr>
            </thead>
            <tbody>
              {f.order.map((ri) => {
                const g = f.rowGroup[ri];
                return (
                  <tr key={ri} className={f.rows[ri]} style={g !== null ? { ['--g' as string]: COLORS[g] } : undefined}>
                    {spec.rows[ri].map((v, ci) => (
                      <td key={ci} className={`${keyIdx.includes(ci) ? 'key' : ''}${v === null ? ' null' : ''}`}>{show(v)}</td>
                    ))}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="gb-panel">
          <h5>{spec.mode === 'sort' ? 'One open group at a time' : 'The boxes: one for each group'}</h5>
          {f.groups.length === 0 && <p className="gb-empty">No groups yet.</p>}
          <div className="gb-boxes">
            {f.groups.map((g) => (
              <div
                key={g.id + (g.closed ? 'c' : 'o')}
                className={`gb-box${g.id === f.touched && !g.closed ? ' on' : ''}${g.closed && !spec.having && f.phase !== 'select' ? ' closed' : ''}${g.dropped ? ' dropped' : ''}`}
                style={{ ['--g' as string]: COLORS[g.color] }}
              >
                <b className={g.keys.some((k) => k === null) ? 'null' : undefined}>{g.keys.map(show).join(' + ')}</b>
                <span className="gb-members">
                  {g.members.map((m, mi) => <i key={mi}>{show(m)}</i>)}
                </span>
                <span className="gb-accs">
                  {spec.aggregates.map((a, ai) => (
                    <span key={a.as}>
                      {label(a)} <strong key={value(g, ai, a)}>{value(g, ai, a)}</strong>
                    </span>
                  ))}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="gb-panel">
          <h5>The result</h5>
          {f.result.length === 0 ? (
            <p className="gb-empty">{spec.mode === 'sort' ? 'A group arrives here when it is finished.' : 'Empty until the last row is read.'}</p>
          ) : (
            <table className="gb-rows gb-result">
              <thead>
                <tr>
                  {spec.groupBy.map((c) => <th key={c} className="key">{c}</th>)}
                  {spec.aggregates.map((a) => <th key={a.as}>{a.as}</th>)}
                </tr>
              </thead>
              <tbody>
                {f.result.map((g) => (
                  <tr key={g.id} className="done" style={{ ['--g' as string]: COLORS[g.color] }}>
                    {g.keys.map((k, ki) => <td key={ki} className={`key${k === null ? ' null' : ''}`}>{show(k)}</td>)}
                    {spec.aggregates.map((a, ai) => <td key={a.as}>{value(g, ai, a)}</td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      <div className="gb-say" key={i}>
        <b>{f.title}</b> {f.text}
      </div>

      <div className="fl-ui">
        <div className="fl-bar">
          <button type="button" className={playing ? 'fl-play playing' : 'fl-play'} onClick={play}>
            {playing ? '❚❚ Pause' : atEnd ? '↻ Play again' : i === 0 ? '▶ Play' : '▶ Continue'}
          </button>
          <button type="button" className="fl-btn" aria-label="Previous step" onClick={() => go(i - 1)} disabled={i === 0}>‹</button>
          <span className="fl-count">{i + 1} / {frames.length}</span>
          <button type="button" className="fl-btn" aria-label="Next step" onClick={() => go(i + 1)} disabled={atEnd}>›</button>
        </div>
      </div>
    </div>
  );
}
