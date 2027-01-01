---
name: "chess-review"
description: "Review the user's Chess.com games with a real engine: the moves that decided each game, repeating mistakes, and what to practice next. Use for any request to review or analyze their games."
---

# Chess review - engine-checked reviews of the user's Chess.com games

Assume the user is a novice unless they say otherwise. A useful review for them is not
a move-by-move engine dump. It is: the two or three moves that decided each
game, why they were wrong in words they can act on, the mistake types that
keep repeating, and what to drill next. Everything chess-factual in the
review comes from the engine run below, not from reading the board yourself.

Keep the chat reply plain and
surface-agnostic (reads the same in claude.ai and a raw terminal): labels
and move notation carry the meaning, not bold or color.

## What they can ask for

- Nothing specific ("review my games") -> their last 5 rapid games.
- "My last game" -> `--last 1` (drop `--class` if they don't say rapid).
- A Chess.com game link -> `--url <link>`.
- A pasted PGN or a .pgn file -> save it as games.pgn and skip fetching.
- A period ("this week", "October") -> `--since YYYY-MM-DD`, and use
  `--depth 10` when that is more than about 10 games.
- Blitz/bullet/daily -> `--class blitz` etc.

Username: use their Chess.com username if it is known from the conversation
or memory. If the fetch prints USER_NOT_FOUND, tell them the name that
failed and ask for the exact spelling - do not guess variants, a near-miss
name is someone else's account.

## Step 1 - set up (once per session)

Needs Node 18+. In a scratch working folder, write the script that is
embedded at the bottom of this file to `chess_review.mjs` by extracting it
(do not retype it), then install its two dependencies next to it:

```
node -e "const fs=require('fs');const t=fs.readFileSync(process.argv[1],'utf8');const a=t.indexOf('//BEGIN'+' chess_review.mjs'),b=t.indexOf('//END'+' chess_review.mjs');fs.writeFileSync('chess_review.mjs',t.slice(a,b))" "<full path to this SKILL.md>"
npm init -y
npm install chess.js stockfish
```

If this file's path is not available on disk, copy the embedded script
out exactly. The engine is Stockfish compiled to WebAssembly, run by Node,
so nothing has to be installed system-wide; if a native `stockfish` is on
PATH the script uses that instead because it is faster.

## Step 2 - get the games

```
node chess_review.mjs fetch --user <username> --last 5 --class rapid
```

This reads Chess.com's public API (no login) and writes `games.pgn`. If it
prints NETWORK_BLOCKED_OR_FAILED, the machine you are on cannot reach
chess.com (normal in a cloud sandbox). Do not retry with other commands.
Use the first of these that is available:

1. A browser tool: open
   `https://api.chess.com/pub/player/<username>/games/archives`, then load
   the newest month URL from that list (it ends in `/YYYY/MM`). Each entry
   in its `games` array has `pgn`, `time_class`, `rules`, `end_time`, `url`.
   Take the `pgn` text of the games wanted (rules = "chess") and save them
   to `games.pgn`, one after another.
2. A shell on their own computer: `curl` the month URL to a file there, bring
   the file over, and run `fetch --from <file.json> --last 5 --class rapid`.
3. Ask them to paste the PGN (on Chess.com: open the game -> Share -> PGN)
   or attach the .pgn download.

## Step 3 - run the engine

```
node chess_review.mjs analyze games.pgn --user <username>
```

It writes `analysis.json` and prints a digest: per game the result, each
side's accuracy and error counts, and the user's biggest mistakes (KEY
lines); then totals across games. Expect a few seconds to about half a
minute per game at the default depth 12. The digest is what you write the
review from.

How to read it:

- Evals are from White's side: `+1.5` White is better by about a pawn and
  a half, `-M3` Black has a forced mate in 3, `#` is checkmate on the board.
- `drop` is how many win-chance points the move cost the player who made
  it. 20+ is a blunder, 10-20 a mistake, 5-10 an inaccuracy.
- `best was` / `engine line` is what the engine wanted and how play would
  continue. `best reply to the played move` is the punishment.
- `facts` are things the script checked on the board itself (a piece left
  hanging, a free piece not taken, a forced mate missed or allowed).
- `tags`: hung_piece, missed_free_piece, missed_mate, allowed_mate, rushed
  (a bad move played in 2 seconds or less), low_clock (under 20 seconds
  left). `spent` and `clock left` come from the game's clock data.
- `NOTE: user was clearly winning ... and did not win` marks a thrown game.
- `user: not found` on a game means the username matched neither player;
  check the spelling before reviewing.

## Step 4 - write the review

Rules that keep the review true:

- Explain a mistake only with what the digest shows: the facts line, the
  engine line, and the best reply. If those do not make the reason clear,
  say what the engine preferred and what the punishment was, and say the
  deeper reason is not obvious from this analysis. A confident invented
  explanation is the worst outcome here - they will study it.
- Use the move numbers and notation exactly as printed. Never describe a
  position from memory of the game.
- Depth 12 is plenty for hung pieces and missed mates, which is what
  decides games at their level. Do not build conclusions on inaccuracies or
  on small eval differences, and do not present the accuracy number as the
  same thing as Chess.com's Game Review score - it is an estimate.
- Be direct and critical. No praise padding. If they won because the
  opponent blundered back, say so. If a game was thrown from a winning
  position, lead with that.
- Plain words, short sentences. Explain a term the first time it appears
  ("a fork - one piece attacking two things at once").

Per game, write: one line on what decided it; then up to three key
moments, each as "what you played -> what was better -> why, in one or two
sentences"; then one lesson. Across games (only when 3 or more were
reviewed), write two or three patterns backed by the counts in the ACROSS
block, in order of how many games they cost. With fewer than 3 games do
not claim patterns - say the sample is too small.

End with "What to practice next": at most three items, each tied to a
pattern you just showed, each pointing at a place on Chess.com.
Some of these need a paid membership, so offer a free option if one is locked:

- hung_piece -> Puzzles -> Custom -> theme "Hanging Piece"; plus a blunder
  check before every move: "what can they take after this?"
- missed_free_piece -> Puzzles -> Custom -> "Hanging Piece", "Fork",
  "Discovered Attack".
- missed_mate -> Puzzles -> Custom -> "Mate in 1", then "Mate in 2".
- allowed_mate -> Puzzles -> Custom -> "Back Rank Mate", "Defense";
  Lessons -> checkmate patterns.
- most errors in the opening -> Lessons -> opening principles; Explorer on
  the opening named in the digest.
- most errors in the endgame -> Practice -> Endgames drills.
- rushed / low_clock / lost on time -> play 15 minutes + 10 seconds rapid
  instead of 10 minutes flat; rule: no move in under 5 seconds when a
  capture or check is possible.
- threw a winning position -> Puzzles -> "Defense"; when ahead, trade
  pieces and check every opponent capture first.

If they have a chess roadmap in the conversation, name the roadmap item each
practice item belongs to. Do not edit the roadmap from this skill.

## Step 5 - the report page

Write `notes.json` holding your words, then render:

```
node chess_review.mjs report analysis.json --notes notes.json --out chess-review.html
```

```
{
  "headline": "One sentence: the main finding",
  "patterns": ["pattern 1", "pattern 2"],
  "drills": ["practice item 1", "practice item 2"],
  "games": {
    "1": { "summary": "what decided game 1, and the lesson",
           "moments": { "23": "why the move at ply 23 was wrong" } }
  }
}
```

Game keys are the GAME numbers from the digest; moment keys are the `ply`
numbers on the KEY lines. The page shows a games table, the patterns and
practice lists, and for every key moment a board from their side with the
move they played in red and the engine's move in green. Plain text only in
the notes (no HTML or markdown).

Delivery: where artifacts can be published (claude.ai), publish
`chess-review.html` as an artifact. In a terminal session, leave the file
in the current folder and print its path. Either way the chat reply is
short: the headline, one line per game (result and what decided it), the
patterns, the practice list - then the page. Do not paste the digest.

## Embedded script

Do not edit when extracting; Step 1's command copies everything between
the BEGIN and END marker lines.

```js
//BEGIN chess_review.mjs
// chess_review.mjs -- fetch | analyze | report   (needs: npm install chess.js stockfish)
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);

const [cmd, ...rest] = process.argv.slice(2);
const pos = [], opt = {};
for (let i = 0; i < rest.length; i++) {
  if (rest[i].startsWith('--')) opt[rest[i].slice(2)] = rest[i + 1] && !rest[i + 1].startsWith('--') ? rest[++i] : true;
  else pos.push(rest[i]);
}
const VAL = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 99 };
const NAME = { p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen', k: 'king' };

// ---------------------------------------------------------------- fetch
async function getJson(url) {
  const r = await fetch(url, { headers: { 'User-Agent': 'chess-review-skill/1.0' } });
  if (!r.ok) throw new Error(`HTTP ${r.status} for ${url}`);
  return r.json();
}
async function cmdFetch() {
  const user = String(opt.user || '').toLowerCase();
  const want = opt.url ? 1 : opt.last ? +opt.last : opt.since ? 30 : 5;
  const id = opt.url ? String(opt.url).replace(/[/?#]+$/, '').split('/').pop() : null;
  const keep = g => g.rules === 'chess' && g.pgn
    && (!opt.class || g.time_class === opt.class)
    && (!opt.since || g.end_time * 1000 >= Date.parse(opt.since))
    && (!id || String(g.url).replace(/\/+$/, '').split('/').pop() === id);
  let games = [];
  if (opt.from) {
    for (const f of String(opt.from).split(',')) games.push(...JSON.parse(fs.readFileSync(f, 'utf8')).games.filter(keep));
  } else {
    if (!user) throw new Error('fetch needs --user <chess.com username> (or --from <saved archive .json>)');
    let archives;
    try { ({ archives } = await getJson(`https://api.chess.com/pub/player/${user}/games/archives`)); }
    catch (e) { console.error(`${/HTTP 404/.test(e.message) ? 'USER_NOT_FOUND' : 'NETWORK_BLOCKED_OR_FAILED'}: ${e.message}${e.cause ? ' (' + e.cause.message + ')' : ''}`); process.exit(2); }
    for (const a of archives.reverse()) {
      const m = a.match(/(\d{4})\/(\d{2})$/);
      if (opt.since && m && Date.UTC(+m[1], +m[2], 1) < Date.parse(opt.since)) break;
      games.push(...(await getJson(a)).games.filter(keep));
      if (games.length >= want) break;
    }
  }
  games = games.sort((a, b) => b.end_time - a.end_time).slice(0, want);
  const out = opt.out || 'games.pgn';
  fs.writeFileSync(out, games.map(g => g.pgn.trim()).join('\n\n') + '\n');
  console.log(`saved ${games.length} game(s) to ${out}`);
  for (const g of games) console.log(`  ${new Date(g.end_time * 1000).toISOString().slice(0, 10)}  ${g.time_class}  ${g.white.username} (${g.white.rating}) vs ${g.black.username} (${g.black.rating})  ${g.url}`);
}

// ---------------------------------------------------------------- engine
function findEngine() {
  if (opt.engine) return [String(opt.engine), []];
  if (spawnSync('stockfish', [], { input: 'quit\n', timeout: 4000 }).status === 0) return ['stockfish', []];
  const dir = path.join(path.dirname(require.resolve('stockfish/package.json')), 'bin');
  const files = fs.readdirSync(dir);
  const f = files.find(n => /lite-single\.js$/.test(n)) || files.find(n => /single\.js$/.test(n));
  if (!f) throw new Error('no single-threaded stockfish build found in ' + dir);
  return [process.execPath, [path.join(dir, f)]];
}
class Engine {
  constructor([bin, args]) {
    this.name = path.basename(args[0] || bin);
    this.p = spawn(bin, args, { stdio: ['pipe', 'pipe', 'ignore'] });
    this.buf = ''; this.lines = []; this.wait = null;
    this.p.stdout.on('data', d => {
      this.buf += d;
      const parts = this.buf.split(/\r?\n/); this.buf = parts.pop();
      for (const l of parts) {
        this.lines.push(l);
        if (this.wait && this.wait.re.test(l)) { const w = this.wait; this.wait = null; w.done(this.lines.splice(0)); }
      }
    });
  }
  send(s) { this.p.stdin.write(s + '\n'); }
  until(re) { return new Promise(done => { this.wait = { re, done }; }); }
  async init() { this.send('uci'); await this.until(/^uciok/); this.send('isready'); await this.until(/^readyok/); }
  async eval(fen, depth) {
    this.send(`position fen ${fen}`); this.send(`go depth ${depth}`);
    const lines = await this.until(/^bestmove/);
    const info = lines.filter(l => / score (cp|mate) /.test(l) && / pv /.test(l) && !/bound/.test(l)).pop() || '';
    const m = info.match(/ score (cp|mate) (-?\d+)/);
    const pv = (info.split(' pv ')[1] || '').trim().split(/\s+/).filter(Boolean);
    return { type: m ? m[1] : 'cp', val: m ? +m[2] : 0, pv, best: lines.at(-1).split(' ')[1] };
  }
  quit() { this.send('quit'); }
}

// ---------------------------------------------------------------- analyze
const winPct = cp => 50 + 50 * (2 / (1 + Math.exp(-0.00368208 * cp)) - 1);
function posEval(ch, e) { // all values from White's point of view
  const stm = ch.turn();
  if (ch.isCheckmate()) return { w: stm === 'w' ? 0 : 100, text: '#', mateFor: stm === 'w' ? 'b' : 'w', mateIn: 0 };
  if (ch.isGameOver()) return { w: 50, text: '0.0' };
  const sign = stm === 'w' ? 1 : -1;
  if (e.type === 'mate') {
    const v = e.val * sign;
    return { w: v > 0 ? 100 : 0, text: (v > 0 ? '+M' : '-M') + Math.abs(v), mateFor: v > 0 ? 'w' : 'b', mateIn: Math.abs(v) };
  }
  const cp = e.val * sign;
  return { w: winPct(cp), text: (cp >= 0 ? '+' : '') + (cp / 100).toFixed(1) };
}
function loose(ch, color) { // non-pawn pieces of `color` that are attacked and undefended, or attacked by something cheaper
  const opp = color === 'w' ? 'b' : 'w', out = [];
  for (const row of ch.board()) for (const sq of row) {
    if (!sq || sq.color !== color || sq.type === 'p' || sq.type === 'k') continue;
    const atk = ch.attackers(sq.square, opp), def = ch.attackers(sq.square, color);
    if (atk.length && (!def.length || Math.min(...atk.map(a => VAL[ch.get(a).type])) < VAL[sq.type])) out.push({ square: sq.square, type: sq.type });
  }
  return out;
}
function pvSan(Chess, fen, pv, n = 6) {
  const ch = new Chess(fen), out = [];
  try { for (const u of pv.slice(0, n)) out.push(ch.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }).san); } catch { /* keep what we have */ }
  return out;
}
async function analyzeGame(Chess, pgn, engine, depth, user) {
  const g = new Chess(); g.loadPgn(pgn);
  const h = g.getHeaders ? g.getHeaders() : g.header();
  const moves = g.history({ verbose: true });
  if (!moves.length) return null;
  const clk = {};
  for (const c of g.getComments()) {
    const m = (c.comment || '').match(/%clk (\d+):(\d+):(\d+(?:\.\d+)?)/);
    if (m) clk[c.fen] = +m[1] * 3600 + +m[2] * 60 + +m[3];
  }
  const inc = +(String(h.TimeControl || '').split('+')[1] || 0);
  const fens = [moves[0].before, ...moves.map(m => m.after)];
  engine.send('ucinewgame');
  const E = [];
  for (const fen of fens) {
    const ch = new Chess(fen);
    const raw = ch.isGameOver() ? { pv: [], best: null } : await engine.eval(fen, depth);
    E.push({ ...posEval(ch, raw), best: raw.best, pv: raw.pv });
  }
  const side = user && String(h.White).toLowerCase() === user ? 'w' : user && String(h.Black).toLowerCase() === user ? 'b' : null;
  const last = {}, out = [];
  moves.forEach((mv, i) => {
    const c = mv.color, o = c === 'w' ? 'b' : 'w', b = E[i], a = E[i + 1];
    const mine = e => (c === 'w' ? e.w : 100 - e.w);
    const uci = mv.from + mv.to + (mv.promotion || '');
    const drop = uci === b.best ? 0 : Math.max(0, mine(b) - mine(a));
    const cls = drop >= 20 ? 'blunder' : drop >= 10 ? 'mistake' : drop >= 5 ? 'inaccuracy' : 'ok';
    const bad = drop >= 10, tags = [], facts = [];
    const before = new Chess(mv.before), after = new Chess(mv.after);
    const bestSan = b.best ? pvSan(Chess, mv.before, [b.best])[0] : null;
    const reply = a.best ? pvSan(Chess, mv.after, [a.best])[0] : null;
    if (b.mateFor === c && a.mateFor !== c) { tags.push('missed_mate'); facts.push(`had a forced mate in ${b.mateIn} starting with ${bestSan}`); }
    if (a.mateFor === o && b.mateFor !== o && a.mateIn > 0) { tags.push('allowed_mate'); facts.push(`this allows a forced mate in ${a.mateIn} starting with ${reply}`); }
    if (bad && a.best) {
      const hit = loose(after, c).find(p => p.square === a.best.slice(2, 4));
      if (hit) { tags.push('hung_piece'); facts.push(`after this move the ${NAME[hit.type]} on ${hit.square} can be taken by ${reply}`); }
    }
    if (bad && b.best && uci !== b.best) {
      const free = loose(before, o).find(p => p.square === b.best.slice(2, 4));
      if (free) { tags.push('missed_free_piece'); facts.push(`the ${NAME[free.type]} on ${free.square} could have been won with ${bestSan}`); }
    }
    const clock = clk[mv.after], spent = clock != null && last[c] != null ? Math.max(0, +(last[c] - clock + inc).toFixed(1)) : null;
    if (clock != null) last[c] = clock;
    if (bad && spent != null && spent <= 2) tags.push('rushed');
    if (bad && clock != null && clock < 20) tags.push('low_clock');
    const pieces = before.board().flat().filter(s => s && s.type !== 'p' && s.type !== 'k').length;
    out.push({
      ply: i + 1, no: Math.floor(i / 2) + 1, color: c, san: mv.san, uci, fenBefore: mv.before,
      evalBefore: b.text, evalAfter: a.text, best: bestSan, bestUci: b.best, line: pvSan(Chess, mv.before, b.pv),
      reply, drop: +drop.toFixed(1), cls, acc: +Math.min(100, Math.max(0, 103.1668 * Math.exp(-0.04354 * drop) - 3.1669)).toFixed(1),
      phase: i < 20 ? 'opening' : pieces <= 6 ? 'endgame' : 'middlegame', tags, facts, clock, spent,
    });
  });
  const stat = c => {
    const ms = out.filter(m => m.color === c);
    const n = k => ms.filter(m => m.cls === k).length;
    return { accuracy: ms.length ? +(ms.reduce((s, m) => s + m.acc, 0) / ms.length).toFixed(1) : null, blunders: n('blunder'), mistakes: n('mistake'), inaccuracies: n('inaccuracy') };
  };
  const res = h.Result === '1/2-1/2' ? 'draw' : !side ? h.Result : (h.Result === '1-0') === (side === 'w') ? 'win' : 'loss';
  const pool = out.filter(m => (!side || m.color === side) && m.drop >= 10).sort((x, y) => y.drop - x.drop).slice(0, side ? 3 : 4);
  const myPct = E.map(e => (side === 'b' ? 100 - e.w : e.w));
  const peak = Math.max(...myPct), low = Math.min(...myPct);
  return {
    white: h.White, black: h.Black, whiteElo: h.WhiteElo, blackElo: h.BlackElo, date: h.UTCDate || h.Date, link: h.Link || null,
    timeControl: h.TimeControl || null, opening: h.ECOUrl ? decodeURIComponent(h.ECOUrl.split('/').pop()).replace(/-\d+\..*$/, '').replace(/-/g, ' ') : (h.Opening || h.ECO || 'unknown'),
    termination: h.Termination || null, side, result: res, plies: out.length, w: stat('w'), b: stat('b'),
    threwWin: !!side && res !== 'win' && peak >= 80, peakMove: Math.ceil(myPct.indexOf(peak) / 2) || 1,
    cameBack: !!side && res === 'win' && low <= 20, key: pool.map(m => m.ply).sort((x, y) => x - y), moves: out,
  };
}
function digest(A) {
  const L = [`ENGINE ${A.engine} depth ${A.depth}. Evals are from White's point of view (+ = White better). "drop" = win-chance points the mover lost.`, ''];
  A.games.forEach((g, i) => {
    L.push(`GAME ${i + 1}: ${g.white} (${g.whiteElo}) vs ${g.black} (${g.blackElo}) | ${g.date} | TC ${g.timeControl} | ${g.opening}`);
    L.push(`  user: ${g.side ? (g.side === 'w' ? 'White' : 'Black') : 'not found'} | result: ${g.result} | ${g.termination || ''} | ${Math.ceil(g.plies / 2)} moves | ${g.link || ''}`);
    L.push(`  White: acc ${g.w.accuracy}, ${g.w.blunders} blunders, ${g.w.mistakes} mistakes | Black: acc ${g.b.accuracy}, ${g.b.blunders} blunders, ${g.b.mistakes} mistakes`);
    if (g.threwWin) L.push(`  NOTE: user was clearly winning around move ${g.peakMove} and did not win.`);
    if (g.cameBack) L.push(`  NOTE: user was clearly losing at one point and still won.`);
    for (const ply of g.key) {
      const m = g.moves[ply - 1];
      L.push(`  KEY ply ${ply} = move ${m.no}${m.color === 'w' ? '.' : '...'} ${m.san} (${m.color === 'w' ? 'White' : 'Black'}, ${m.cls}, ${m.phase}) eval ${m.evalBefore} -> ${m.evalAfter}, drop ${m.drop}`);
      L.push(`      best was ${m.best}; engine line: ${m.line.join(' ')}; best reply to the played move: ${m.reply || '-'}`);
      if (m.facts.length) L.push(`      facts: ${m.facts.join('; ')}`);
      if (m.tags.length || m.spent != null) L.push(`      tags: ${m.tags.join(', ') || '-'}${m.spent != null ? ` | spent ${m.spent}s, clock left ${m.clock}s` : ''}`);
    }
    L.push('');
  });
  const mine = A.games.filter(g => g.side);
  if (mine.length > 1) {
    const rec = gs => ['win', 'loss', 'draw'].map(r => gs.filter(g => g.result === r).length).join('-');
    const bad = mine.flatMap(g => g.moves.filter(m => m.color === g.side && m.drop >= 10));
    const count = (xs, f) => Object.entries(xs.reduce((o, x) => { for (const k of [].concat(f(x))) o[k] = (o[k] || 0) + 1; return o; }, {})).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', ') || '-';
    const fam = g => g.opening.split(' ').slice(0, 3).join(' ');
    L.push(`ACROSS ${mine.length} GAMES (user only)`);
    L.push(`  record W-L-D: ${rec(mine)} | as White ${rec(mine.filter(g => g.side === 'w'))} | as Black ${rec(mine.filter(g => g.side === 'b'))}`);
    L.push(`  average accuracy: ${(mine.reduce((s, g) => s + g[g.side].accuracy, 0) / mine.length).toFixed(1)} | mistakes+blunders per game: ${(bad.length / mine.length).toFixed(1)}`);
    L.push(`  mistakes+blunders by phase: ${count(bad, m => m.phase)}`);
    L.push(`  by cause tag: ${count(bad, m => m.tags)}`);
    L.push(`  openings (W-L-D): ${[...new Set(mine.map(fam))].map(f => `${f} ${rec(mine.filter(g => fam(g) === f))}`).join('; ')}`);
    L.push(`  threw a winning position: ${mine.filter(g => g.threwWin).length} | lost on time: ${mine.filter(g => g.result === 'loss' && /on time/i.test(g.termination || '')).length}`);
  }
  return L.join('\n');
}
async function cmdAnalyze() {
  const { Chess } = await import('chess.js');
  const text = fs.readFileSync(pos[0] || 'games.pgn', 'utf8').replace(/\r/g, '');
  const pgns = text.split(/\n(?=\[Event )/).map(s => s.trim()).filter(Boolean);
  const depth = +(opt.depth || 12), user = opt.user ? String(opt.user).toLowerCase() : null;
  const engine = new Engine(findEngine()); await engine.init();
  const A = { engine: engine.name, depth, user, games: [] };
  for (const [i, p] of pgns.entries()) {
    try { const g = await analyzeGame(Chess, p, engine, depth, user); if (g) A.games.push(g); }
    catch (e) { console.error(`game ${i + 1} skipped: ${e.message}`); }
    console.error(`analyzed ${i + 1}/${pgns.length}`);
  }
  engine.quit();
  fs.writeFileSync(opt.out || 'analysis.json', JSON.stringify(A));
  console.log(digest(A));
}

// ---------------------------------------------------------------- report
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const GLYPH = { k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟' };
const TEXT_STYLE = String.fromCharCode(0xFE0E); // keeps the pawn from rendering as an emoji
function boardSvg(fen, flip, arrows) {
  const S = 40, xy = sq => { const f = sq.charCodeAt(0) - 97, r = +sq[1] - 1; return [(flip ? 7 - f : f) * S, (flip ? r : 7 - r) * S]; };
  let s = `<svg viewBox="-14 0 ${8 * S + 14} ${8 * S + 14}" class="board" role="img" aria-label="board position">`;
  for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) {
    const [x, y] = xy(String.fromCharCode(97 + f) + (r + 1));
    s += `<rect x="${x}" y="${y}" width="${S}" height="${S}" class="${(f + r) % 2 ? 'lt' : 'dk'}"/>`;
  }
  fen.split(' ')[0].split('/').forEach((row, ri) => {
    let f = 0;
    for (const ch of row) {
      if (/\d/.test(ch)) { f += +ch; continue; }
      const [x, y] = xy(String.fromCharCode(97 + f) + (8 - ri));
      s += `<text x="${x + S / 2}" y="${y + S * 0.78}" class="${ch === ch.toUpperCase() ? 'wp' : 'bp'}">${GLYPH[ch.toLowerCase()]}${TEXT_STYLE}</text>`;
      f++;
    }
  });
  for (let i = 0; i < 8; i++) {
    s += `<text x="-7" y="${i * S + S / 2 + 4}" class="co">${flip ? i + 1 : 8 - i}</text><text x="${i * S + S / 2}" y="${8 * S + 11}" class="co">${String.fromCharCode(97 + (flip ? 7 - i : i))}</text>`;
  }
  for (const [uci, cls] of arrows) {
    if (!uci) continue;
    const [x1, y1] = xy(uci.slice(0, 2)), [x2, y2] = xy(uci.slice(2, 4));
    s += `<line x1="${x1 + S / 2}" y1="${y1 + S / 2}" x2="${x2 + S / 2}" y2="${y2 + S / 2}" class="ar ${cls}"/><circle cx="${x2 + S / 2}" cy="${y2 + S / 2}" r="7" class="dot ${cls}"/>`;
  }
  return s + '</svg>';
}
function cmdReport() {
  const A = JSON.parse(fs.readFileSync(pos[0] || 'analysis.json', 'utf8'));
  const N = opt.notes ? JSON.parse(fs.readFileSync(opt.notes, 'utf8')) : {};
  const list = (t, xs) => (xs && xs.length ? `<section><h2>${t}</h2><ul>${xs.map(x => `<li>${esc(x)}</li>`).join('')}</ul></section>` : '');
  let body = `<header><p class="eyebrow">Chess review${A.user ? ' - ' + esc(A.user) : ''}</p><h1>${esc(N.headline || `${A.games.length} game(s) reviewed`)}</h1></header>`;
  body += `<section><h2>Games</h2><div class="scroll"><table><tr><th>#</th><th>Opponent</th><th>You</th><th>Result</th><th>Accuracy</th><th>Blunders</th><th>Mistakes</th><th>Opening</th></tr>`;
  A.games.forEach((g, i) => {
    const s = g.side || 'w', me = g[s];
    body += `<tr><td>${i + 1}</td><td>${esc(s === 'w' ? g.black : g.white)} (${esc(s === 'w' ? g.blackElo : g.whiteElo)})</td><td>${!g.side ? '-' : s === 'w' ? 'White' : 'Black'}</td><td class="r-${esc(g.result)}">${esc(g.result)}</td><td>${me.accuracy}</td><td>${me.blunders}</td><td>${me.mistakes}</td><td>${esc(g.opening)}</td></tr>`;
  });
  body += `</table></div></section>${list('Patterns', N.patterns)}${list('What to practice next', N.drills)}`;
  A.games.forEach((g, i) => {
    const n = (N.games || {})[String(i + 1)] || {};
    body += `<section class="game"><h2>Game ${i + 1}: ${esc(g.white)} vs ${esc(g.black)}</h2><p class="meta">${esc(g.date)} | ${esc(g.opening)} | ${esc(g.termination || g.result)}${g.link ? ` | <a href="${esc(g.link)}">open on Chess.com</a>` : ''}</p>`;
    if (n.summary) body += `<p>${esc(n.summary)}</p>`;
    for (const ply of g.key) {
      const m = g.moves[ply - 1], who = m.color === 'w' ? 'White' : 'Black';
      body += `<div class="moment">${boardSvg(m.fenBefore, (g.side || 'w') === 'b', [[m.uci, 'bad'], [m.bestUci, 'good']])}<div>`
        + `<h3>Move ${m.no} - ${who} to play - ${m.cls}</h3>`
        + `<p><span class="bad-t">Played ${esc(m.san)}</span> | <span class="good-t">Best ${esc(m.best)}</span></p>`
        + `<p class="meta">Engine score ${esc(m.evalBefore)} to ${esc(m.evalAfter)} (White's view) | engine line: ${esc(m.line.join(' '))}</p>`
        + (m.facts.length ? `<p class="meta">${esc(m.facts.join('; '))}</p>` : '')
        + ((n.moments || {})[String(ply)] ? `<p>${esc(n.moments[String(ply)])}</p>` : '') + `</div></div>`;
    }
    if (!g.key.length) body += `<p class="meta">No mistakes or blunders found for this side at this engine depth.</p>`;
    body += `</section>`;
  });
  body += `<footer>Analysed with ${esc(A.engine)} at depth ${A.depth}. Accuracy here is an estimate and will not match Chess.com Game Review exactly. Red = move played, green = engine's best move.</footer>`;
  const css = `:root{--bg:#f6f4ef;--card:#fff;--ink:#1d1c1a;--mut:#6b675f;--line:#dedad0;--lt:#ecdcb9;--dk:#a9805a;--good:#2e7d4f;--bad:#c2412d}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#161513;--card:#201f1c;--ink:#ece9e2;--mut:#a09b90;--line:#35322d;--lt:#c9b892;--dk:#7d5f43;--good:#5fbf85;--bad:#ef7a66}}
:root[data-theme="dark"]{--bg:#161513;--card:#201f1c;--ink:#ece9e2;--mut:#a09b90;--line:#35322d;--lt:#c9b892;--dk:#7d5f43;--good:#5fbf85;--bad:#ef7a66}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}main{max-width:860px;margin:0 auto;padding:28px 16px 56px}
h1{font-size:1.7rem;line-height:1.2;margin:4px 0 20px;text-wrap:balance}h2{font-size:1.15rem;margin:0 0 10px}h3{font-size:1rem;margin:0 0 4px;text-transform:capitalize}p{margin:0 0 8px}
.eyebrow,.meta,footer{color:var(--mut);font-size:.875rem}section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin:0 0 16px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.9rem;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:6px 10px 6px 0;border-bottom:1px solid var(--line);white-space:nowrap}
.r-win,.good-t{color:var(--good);font-weight:600}.r-loss,.bad-t{color:var(--bad);font-weight:600}ul{margin:0;padding-left:20px}a{color:inherit}
.moment{display:grid;grid-template-columns:minmax(0,280px) 1fr;gap:18px;padding:16px 0;border-top:1px solid var(--line)}@media (max-width:620px){.moment{grid-template-columns:1fr}}
.board{width:100%;height:auto;display:block}.lt{fill:var(--lt)}.dk{fill:var(--dk)}.wp,.bp{font-size:31px;text-anchor:middle;stroke-width:.9px;paint-order:stroke}.wp{fill:#fff;stroke:#111}.bp{fill:#111;stroke:#fff}
.co{font-size:9px;fill:var(--mut);text-anchor:middle}.ar{stroke-width:5;stroke-linecap:round;opacity:.8}.ar.good,.dot.good{stroke:var(--good);fill:var(--good)}.ar.bad,.dot.bad{stroke:var(--bad);fill:var(--bad)}.dot{opacity:.9;stroke:none}`;
  const out = opt.out || 'chess-review.html';
  fs.writeFileSync(out, `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chess Review</title><style>${css}</style></head><body><main>${body}</main></body></html>`);
  console.log(`wrote ${out}`);
}

const run = { fetch: cmdFetch, analyze: cmdAnalyze, report: cmdReport }[cmd];
if (!run) { console.error('usage: node chess_review.mjs fetch|analyze|report [options]'); process.exit(1); }
Promise.resolve(run()).catch(e => { console.error('ERROR: ' + e.message); process.exit(1); });
//END chess_review.mjs
```