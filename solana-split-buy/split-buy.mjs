#!/usr/bin/env node
// Split one purchase into several smaller buys spaced out over time (TWAP-style),
// routed through Jupiter. Buys only, from one wallet. Dry run unless DRY_RUN=false.

import 'dotenv/config';
import fs from 'node:fs';
import { Connection, Keypair, VersionedTransaction, LAMPORTS_PER_SOL } from '@solana/web3.js';
import bs58 from 'bs58';

const SOL_MINT = 'So11111111111111111111111111111111111111112';

const cfg = {
  rpcUrl: process.env.RPC_URL || 'https://api.mainnet-beta.solana.com',
  jupBase: (process.env.JUP_BASE || 'https://lite-api.jup.ag/swap/v1').replace(/\/$/, ''),
  jupApiKey: process.env.JUP_API_KEY || '',
  outputMint: required('OUTPUT_MINT'),
  totalSol: num('TOTAL_SOL'),
  numBuys: int('NUM_BUYS', 5),
  intervalSec: num('INTERVAL_SEC', 60),
  jitterPct: num('JITTER_PCT', 0), // optional +/- randomness on the wait, e.g. 20
  slippageBps: int('SLIPPAGE_BPS', 100),
  maxPriceImpactPct: num('MAX_PRICE_IMPACT_PCT', 2),
  maxPriorityLamports: int('MAX_PRIORITY_LAMPORTS', 100_000),
  minSolReserve: num('MIN_SOL_RESERVE', 0.01), // keep for tx fees / rent
  dryRun: (process.env.DRY_RUN ?? 'true').toLowerCase() !== 'false',
};

function required(name) {
  const v = process.env[name];
  if (!v) die(`Missing ${name} (see .env.example)`);
  return v;
}
function num(name, def) {
  const raw = process.env[name];
  if (raw === undefined || raw === '') {
    if (def === undefined) die(`Missing ${name}`);
    return def;
  }
  const v = Number(raw);
  if (!Number.isFinite(v) || v < 0) die(`${name} must be a non-negative number`);
  return v;
}
function int(name, def) {
  const v = num(name, def);
  if (!Number.isInteger(v)) die(`${name} must be an integer`);
  return v;
}
function die(msg) {
  console.error(`Error: ${msg}`);
  process.exit(1);
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const ts = () => new Date().toISOString().replace('T', ' ').slice(0, 19);
const log = (...a) => console.log(`[${ts()}]`, ...a);

function loadKeypair() {
  if (process.env.PRIVATE_KEY) return Keypair.fromSecretKey(bs58.decode(process.env.PRIVATE_KEY.trim()));
  const path = process.env.KEYPAIR_PATH;
  if (!path) die('Set KEYPAIR_PATH (Solana CLI JSON keypair) or PRIVATE_KEY (base58)');
  return Keypair.fromSecretKey(Uint8Array.from(JSON.parse(fs.readFileSync(path, 'utf8'))));
}

async function jup(path, init = {}) {
  const headers = { 'Content-Type': 'application/json', ...(cfg.jupApiKey && { 'x-api-key': cfg.jupApiKey }) };
  const res = await fetch(`${cfg.jupBase}${path}`, { ...init, headers });
  const body = await res.text();
  if (!res.ok) throw new Error(`Jupiter ${path.split('?')[0]} ${res.status}: ${body.slice(0, 300)}`);
  return JSON.parse(body);
}

async function getQuote(lamports) {
  const q = new URLSearchParams({
    inputMint: SOL_MINT,
    outputMint: cfg.outputMint,
    amount: String(lamports),
    slippageBps: String(cfg.slippageBps),
  });
  return jup(`/quote?${q}`);
}

async function buildSwap(quoteResponse, user) {
  return jup('/swap', {
    method: 'POST',
    body: JSON.stringify({
      quoteResponse,
      userPublicKey: user.toBase58(),
      wrapAndUnwrapSol: true,
      dynamicComputeUnitLimit: true,
      dynamicSlippage: false,
      prioritizationFeeLamports: {
        priorityLevelWithMaxLamports: { maxLamports: cfg.maxPriorityLamports, priorityLevel: 'medium' },
      },
    }),
  });
}

async function executeBuy(conn, kp, lamports, i) {
  const quote = await getQuote(lamports);
  const impact = Number(quote.priceImpactPct || 0) * 100;
  log(`#${i} quote: ${lamports / LAMPORTS_PER_SOL} SOL -> ${quote.outAmount} raw units, impact ${impact.toFixed(3)}%`);

  if (impact > cfg.maxPriceImpactPct) {
    log(`#${i} skipped: price impact ${impact.toFixed(2)}% > MAX_PRICE_IMPACT_PCT ${cfg.maxPriceImpactPct}%`);
    return { ok: false, skipped: true };
  }
  if (cfg.dryRun) {
    log(`#${i} DRY RUN: not sending`);
    return { ok: true, dry: true };
  }

  const { swapTransaction, lastValidBlockHeight } = await buildSwap(quote, kp.publicKey);
  const tx = VersionedTransaction.deserialize(Buffer.from(swapTransaction, 'base64'));
  tx.sign([kp]);
  const sig = await conn.sendRawTransaction(tx.serialize(), { skipPreflight: false, maxRetries: 3 });
  log(`#${i} sent: https://solscan.io/tx/${sig}`);

  const conf = await conn.confirmTransaction(
    { signature: sig, blockhash: tx.message.recentBlockhash, lastValidBlockHeight },
    'confirmed',
  );
  if (conf.value.err) throw new Error(`tx ${sig} failed: ${JSON.stringify(conf.value.err)}`);
  log(`#${i} confirmed`);
  return { ok: true, sig };
}

async function main() {
  if (cfg.numBuys < 1) die('NUM_BUYS must be at least 1');
  if (cfg.totalSol <= 0) die('TOTAL_SOL must be > 0');

  const kp = loadKeypair();
  const conn = new Connection(cfg.rpcUrl, 'confirmed');
  const totalLamports = Math.floor(cfg.totalSol * LAMPORTS_PER_SOL);
  const perBuy = Math.floor(totalLamports / cfg.numBuys);
  const remainder = totalLamports - perBuy * cfg.numBuys;

  const balance = await conn.getBalance(kp.publicKey);
  const need = totalLamports + cfg.minSolReserve * LAMPORTS_PER_SOL;

  log(`Wallet ${kp.publicKey.toBase58()} balance ${(balance / LAMPORTS_PER_SOL).toFixed(4)} SOL`);
  log(`Plan: ${cfg.totalSol} SOL into ${cfg.outputMint} as ${cfg.numBuys} buys of ~${(perBuy / LAMPORTS_PER_SOL).toFixed(6)} SOL, every ${cfg.intervalSec}s`);
  log(`Slippage ${cfg.slippageBps} bps, max impact ${cfg.maxPriceImpactPct}%, priority fee cap ${cfg.maxPriorityLamports} lamports/tx`);
  log(cfg.dryRun ? 'DRY RUN (set DRY_RUN=false to trade)' : 'LIVE MODE');
  if (!cfg.dryRun && balance < need) die(`Not enough SOL: need ~${(need / LAMPORTS_PER_SOL).toFixed(4)} incl. reserve`);

  let stop = false;
  process.on('SIGINT', () => {
    if (stop) process.exit(130);
    stop = true;
    log('Stopping after the current buy (Ctrl+C again to quit now)');
  });

  let spent = 0, done = 0, fails = 0;
  for (let i = 1; i <= cfg.numBuys && !stop; i++) {
    const lamports = perBuy + (i === cfg.numBuys ? remainder : 0);
    try {
      const r = await executeBuy(conn, kp, lamports, i);
      if (r.ok) { done++; spent += lamports; fails = 0; }
    } catch (e) {
      fails++;
      log(`#${i} error: ${e.message}`);
      if (fails >= 3) { log('3 failures in a row, stopping'); break; }
    }
    if (i < cfg.numBuys && !stop) {
      const jitter = 1 + ((Math.random() * 2 - 1) * cfg.jitterPct) / 100;
      const wait = Math.max(0, cfg.intervalSec * jitter);
      log(`waiting ${wait.toFixed(0)}s`);
      for (let t = 0; t < wait * 10 && !stop; t++) await sleep(100);
    }
  }
  log(`Done: ${done}/${cfg.numBuys} buys, ${(spent / LAMPORTS_PER_SOL).toFixed(6)} SOL ${cfg.dryRun ? 'quoted' : 'spent'}`);
}

main().catch((e) => die(e.message));
