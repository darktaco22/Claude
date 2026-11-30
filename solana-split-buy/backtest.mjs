#!/usr/bin/env node
// Backtest simple long-only strategies on a Solana token's real price history.
//
// Honesty rules built in:
//  - Signals use only closed candles; trades fill at the NEXT candle's open (no look-ahead).
//  - Every trade pays FEE_PCT per side (swap fee + slippage).
//  - Parameters are tuned on the first TRAIN_PCT of the data, then the chosen settings are
//    scored on the remaining data they never saw ("out-of-sample"). Only that score counts.
//  - Everything is compared against simply buying and holding over the same period.
//
// Usage: node backtest.mjs <mint> [--timeframe hour|minute|day] [--aggregate 1] [--pages 3]
//                          [--fee 0.5] [--train 70] [--refresh]

import fs from 'node:fs';
import path from 'node:path';

// ---------- args ----------
const argv = process.argv.slice(2);
const flag = (name, def) => {
  const i = argv.indexOf(`--${name}`);
  return i === -1 ? def : argv[i + 1];
};
const MINT = argv.find((a) => !a.startsWith('--') && !argv[argv.indexOf(a) - 1]?.startsWith('--'))
  || process.env.OUTPUT_MINT;
if (!MINT) {
  console.error('Usage: node backtest.mjs <token mint> [--timeframe hour] [--aggregate 1] [--pages 3] [--fee 0.5]');
  process.exit(1);
}
const TIMEFRAME = flag('timeframe', 'hour'); // minute | hour | day
const AGGREGATE = Number(flag('aggregate', 1)); // e.g. hour + 4 = 4h candles
const PAGES = Number(flag('pages', 3)); // 1000 candles per page
const FEE = Number(flag('fee', 0.5)) / 100; // per side
const TRAIN = Number(flag('train', 70)) / 100;
const REFRESH = argv.includes('--refresh');

// ---------- data ----------
const GT = 'https://api.geckoterminal.com/api/v2/networks/solana';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function gt(url) {
  for (let attempt = 0; attempt < 4; attempt++) {
    const res = await fetch(url, { headers: { accept: 'application/json' } });
    if (res.status === 429) { await sleep(2500 * (attempt + 1)); continue; } // free tier ~30 req/min
    if (!res.ok) throw new Error(`GeckoTerminal ${res.status}: ${(await res.text()).slice(0, 200)}`);
    return res.json();
  }
  throw new Error('GeckoTerminal rate limit, try again in a minute');
}

async function topPool(mint) {
  const d = await gt(`${GT}/tokens/${mint}/pools?page=1`);
  const pools = d.data || [];
  if (!pools.length) throw new Error(`No pools found for ${mint}`);
  pools.sort((a, b) => Number(b.attributes.reserve_in_usd) - Number(a.attributes.reserve_in_usd));
  const p = pools[0];
  const isBase = p.relationships.base_token.data.id === `solana_${mint}`;
  return { address: p.attributes.address, name: p.attributes.name, liquidityUsd: Number(p.attributes.reserve_in_usd), side: isBase ? 'base' : 'quote' };
}

async function loadCandles(mint) {
  const dir = path.join(path.dirname(new URL(import.meta.url).pathname), 'data');
  const file = path.join(dir, `${mint}_${TIMEFRAME}${AGGREGATE}_${PAGES}.json`);
  if (!REFRESH && fs.existsSync(file) && Date.now() - fs.statSync(file).mtimeMs < 3600_000) {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  }
  const pool = await topPool(mint);
  let rows = [];
  let before = '';
  for (let p = 0; p < PAGES; p++) {
    const q = `aggregate=${AGGREGATE}&limit=1000&currency=usd&token=${pool.side}${before && `&before_timestamp=${before}`}`;
    const d = await gt(`${GT}/pools/${pool.address}/ohlcv/${TIMEFRAME}?${q}`);
    const list = d.data?.attributes?.ohlcv_list || [];
    if (!list.length) break;
    rows.push(...list);
    before = list[list.length - 1][0];
    if (list.length < 1000) break;
  }
  const seen = new Set();
  const candles = rows
    .filter((r) => !seen.has(r[0]) && seen.add(r[0]))
    .map(([t, o, h, l, c, v]) => ({ t, o, h, l, c, v }))
    .sort((a, b) => a.t - b.t);
  const out = { pool, candles };
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(file, JSON.stringify(out));
  return out;
}

// ---------- indicators ----------
function sma(xs, n) {
  const out = new Array(xs.length).fill(NaN);
  let s = 0;
  for (let i = 0; i < xs.length; i++) {
    s += xs[i];
    if (i >= n) s -= xs[i - n];
    if (i >= n - 1) out[i] = s / n;
  }
  return out;
}
function rsi(xs, n) {
  const out = new Array(xs.length).fill(NaN);
  let gain = 0, loss = 0;
  for (let i = 1; i < xs.length; i++) {
    const d = xs[i] - xs[i - 1];
    const g = Math.max(d, 0), l = Math.max(-d, 0);
    if (i <= n) { gain += g / n; loss += l / n; } else { gain = (gain * (n - 1) + g) / n; loss = (loss * (n - 1) + l) / n; }
    if (i >= n) out[i] = loss === 0 ? 100 : 100 - 100 / (1 + gain / loss);
  }
  return out;
}
const rollMax = (xs, n, i) => Math.max(...xs.slice(Math.max(0, i - n), i));
const rollMin = (xs, n, i) => Math.min(...xs.slice(Math.max(0, i - n), i));

// ---------- strategies ----------
// Each returns a "wanted position" array: 1 = hold the token, 0 = hold cash, decided at candle close.
const STRATEGIES = {
  'SMA crossover': {
    desc: 'hold while the fast average is above the slow average',
    grid: [[5, 20], [10, 30], [10, 50], [20, 50], [20, 100], [50, 200]].map(([f, s]) => ({ fast: f, slow: s })),
    signal(c, { fast, slow }) {
      const close = c.map((x) => x.c), a = sma(close, fast), b = sma(close, slow);
      return close.map((_, i) => (a[i] > b[i] ? 1 : 0));
    },
  },
  'RSI dip-buy': {
    desc: 'buy when RSI is oversold, sell when it recovers',
    grid: [14, 7].flatMap((n) => [[25, 50], [30, 55], [30, 65], [20, 50]].map(([lo, hi]) => ({ n, lo, hi }))),
    signal(c, { n, lo, hi }) {
      const r = rsi(c.map((x) => x.c), n);
      let pos = 0;
      return r.map((v) => {
        if (pos === 0 && v < lo) pos = 1;
        else if (pos === 1 && v > hi) pos = 0;
        return pos;
      });
    },
  },
  'Breakout': {
    desc: 'buy a new N-candle high, sell a new M-candle low',
    grid: [[20, 10], [50, 20], [24, 12], [72, 24], [100, 50]].map(([up, down]) => ({ up, down })),
    signal(c, { up, down }) {
      const hi = c.map((x) => x.h), lo = c.map((x) => x.l);
      let pos = 0;
      return c.map((x, i) => {
        if (i < up) return 0;
        if (pos === 0 && x.c > rollMax(hi, up, i)) pos = 1;
        else if (pos === 1 && x.c < rollMin(lo, down, i)) pos = 0;
        return pos;
      });
    },
  },
};

// ---------- simulator ----------
// Position decided at close of candle i is applied at the open of candle i+1.
function simulate(c, want, from, to) {
  let cash = 1, tokens = 0, peak = 1, maxDD = 0, trades = 0, wins = 0, entry = 0;
  for (let i = from; i < to; i++) {
    const prev = i > from ? want[i - 1] : 0;
    if (prev === 1 && tokens === 0) { tokens = (cash * (1 - FEE)) / c[i].o; entry = cash; cash = 0; trades++; }
    else if (prev === 0 && tokens > 0) { cash = tokens * c[i].o * (1 - FEE); if (cash > entry) wins++; tokens = 0; }
    const equity = cash + tokens * c[i].c;
    peak = Math.max(peak, equity);
    maxDD = Math.max(maxDD, 1 - equity / peak);
  }
  if (tokens > 0) { cash = tokens * c[to - 1].c * (1 - FEE); if (cash > entry) wins++; tokens = 0; }
  return { ret: cash - 1, maxDD, trades, winRate: trades ? wins / trades : 0 };
}
function holdReturn(c, from, to) {
  let peak = 0, maxDD = 0;
  for (let i = from; i < to; i++) { peak = Math.max(peak, c[i].c); maxDD = Math.max(maxDD, 1 - c[i].c / peak); }
  return { ret: (c[to - 1].c * (1 - FEE) * (1 - FEE)) / c[from].o - 1, maxDD };
}

// ---------- report ----------
const pct = (x) => `${x >= 0 ? '+' : ''}${(x * 100).toFixed(1)}%`;
const fmtParams = (p) => Object.entries(p).map(([k, v]) => `${k}=${v}`).join(' ');
const pad = (s, n) => String(s).padEnd(n);

async function main() {
  const { pool, candles: c } = await loadCandles(MINT);
  if (c.length < 300) throw new Error(`Only ${c.length} candles of history; need at least 300. Try --timeframe minute or a token with more history.`);
  const split = Math.floor(c.length * TRAIN);
  const day = (t) => new Date(t * 1000).toISOString().slice(0, 16).replace('T', ' ');

  console.log(`\nToken ${MINT}`);
  console.log(`Pool  ${pool.name} (${pool.address}), liquidity ~$${Math.round(pool.liquidityUsd).toLocaleString()}`);
  console.log(`Data  ${c.length} ${AGGREGATE}${TIMEFRAME} candles, ${day(c[0].t)} -> ${day(c[c.length - 1].t)} UTC`);
  console.log(`      tuning on ${day(c[0].t)} -> ${day(c[split].t)}, testing on ${day(c[split].t)} -> end`);
  console.log(`Cost  ${(FEE * 100).toFixed(2)}% per trade side (fee + slippage)\n`);

  const holdTrain = holdReturn(c, 0, split), holdTest = holdReturn(c, split, c.length);
  console.log(pad('Strategy', 16), pad('Best settings (tuned)', 22), pad('Tuned', 9), pad('TEST', 9), pad('Test DD', 9), pad('Trades', 7), 'Win%');
  console.log('-'.repeat(84));
  console.log(pad('Buy & hold', 16), pad('-', 22), pad(pct(holdTrain.ret), 9), pad(pct(holdTest.ret), 9), pad(`-${(holdTest.maxDD * 100).toFixed(0)}%`, 9), pad(1, 7), '-');

  const results = [];
  for (const [name, s] of Object.entries(STRATEGIES)) {
    let best = null;
    for (const params of s.grid) {
      const want = s.signal(c, params);
      const tr = simulate(c, want, 0, split);
      if (!best || tr.ret > best.tr.ret) best = { params, tr, want };
    }
    const te = simulate(c, best.want, split, c.length);
    results.push({ name, ...best, te });
    console.log(pad(name, 16), pad(fmtParams(best.params), 22), pad(pct(best.tr.ret), 9), pad(pct(te.ret), 9),
      pad(`-${(te.maxDD * 100).toFixed(0)}%`, 9), pad(te.trades, 7), `${(te.winRate * 100).toFixed(0)}%`);
  }

  console.log('\nHow to read this:');
  console.log('  TEST is the only column that matters: settings were picked on the earlier data, then run on data they never saw.');
  console.log('  "Tuned" is always flattering, because the best of many settings was picked with hindsight.');
  const beat = results.filter((r) => r.te.ret > holdTest.ret && r.te.ret > 0);
  if (!beat.length) {
    console.log('\nVerdict: no strategy made money AND beat buy & hold out-of-sample on this token. Don\'t trade it with these rules.');
  } else {
    for (const r of beat) {
      const thin = r.te.trades < 10 ? ` Only ${r.te.trades} trades in the test, which is too few to trust.` : '';
      console.log(`\nVerdict: ${r.name} beat buy & hold out-of-sample (${pct(r.te.ret)} vs ${pct(holdTest.ret)}).${thin}`);
    }
    console.log('One good test period is not proof. Re-run with more history (--pages), other candle sizes and other tokens,');
    console.log('and paper trade before risking money.');
  }
  console.log('');
}

main().catch((e) => { console.error(`Error: ${e.message}`); process.exit(1); });
