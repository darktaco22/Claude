#!/usr/bin/env node
// Split one purchase into several smaller buys spaced out over time (TWAP-style),
// routed through Jupiter. Buys only, from one wallet. Dry run unless DRY_RUN=false.

import {
  baseConfig, num, int, die, log, sol, loadKeypair, connect, getQuote, impactPct,
  executeQuote, stopFlag, interruptibleSleep, LAMPORTS_PER_SOL,
} from './lib.mjs';

const cfg = {
  ...baseConfig(),
  totalSol: num('TOTAL_SOL'),
  numBuys: int('NUM_BUYS', 5),
  intervalSec: num('INTERVAL_SEC', 60),
  jitterPct: num('JITTER_PCT', 0), // optional +/- randomness on the wait, e.g. 20
};

async function buyOnce(conn, kp, lamports, i) {
  const quote = await getQuote(cfg, lamports);
  const impact = impactPct(quote);
  log(`#${i} quote: ${sol(lamports)} SOL -> ${quote.outAmount} raw units, impact ${impact.toFixed(3)}%`);
  if (impact > cfg.maxPriceImpactPct) {
    log(`#${i} skipped: price impact ${impact.toFixed(2)}% > MAX_PRICE_IMPACT_PCT ${cfg.maxPriceImpactPct}%`);
    return false;
  }
  if (cfg.dryRun) {
    log(`#${i} DRY RUN: not sending`);
    return true;
  }
  await executeQuote(cfg, conn, kp, quote);
  return true;
}

async function main() {
  if (cfg.numBuys < 1) die('NUM_BUYS must be at least 1');
  if (cfg.totalSol <= 0) die('TOTAL_SOL must be > 0');

  const kp = loadKeypair();
  const conn = connect(cfg);
  const totalLamports = Math.floor(cfg.totalSol * LAMPORTS_PER_SOL);
  const perBuy = Math.floor(totalLamports / cfg.numBuys);
  const remainder = totalLamports - perBuy * cfg.numBuys;

  const balance = await conn.getBalance(kp.publicKey);
  const need = totalLamports + cfg.minSolReserve * LAMPORTS_PER_SOL;

  log(`Wallet ${kp.publicKey.toBase58()} balance ${sol(balance, 4)} SOL`);
  log(`Plan: ${cfg.totalSol} SOL into ${cfg.outputMint} as ${cfg.numBuys} buys of ~${sol(perBuy)} SOL, every ${cfg.intervalSec}s`);
  log(`Slippage ${cfg.slippageBps} bps, max impact ${cfg.maxPriceImpactPct}%, priority fee cap ${cfg.maxPriorityLamports} lamports/tx`);
  log(cfg.dryRun ? 'DRY RUN (set DRY_RUN=false to trade)' : 'LIVE MODE');
  if (!cfg.dryRun && balance < need) die(`Not enough SOL: need ~${sol(need, 4)} incl. reserve`);

  const flag = stopFlag();
  let spent = 0, done = 0, fails = 0;
  for (let i = 1; i <= cfg.numBuys && !flag.stop; i++) {
    const lamports = perBuy + (i === cfg.numBuys ? remainder : 0);
    try {
      if (await buyOnce(conn, kp, lamports, i)) { done++; spent += lamports; }
      fails = 0;
    } catch (e) {
      fails++;
      log(`#${i} error: ${e.message}`);
      if (fails >= 3) { log('3 failures in a row, stopping'); break; }
    }
    if (i < cfg.numBuys && !flag.stop) {
      const jitter = 1 + ((Math.random() * 2 - 1) * cfg.jitterPct) / 100;
      const wait = Math.max(0, cfg.intervalSec * jitter);
      log(`waiting ${wait.toFixed(0)}s`);
      await interruptibleSleep(wait, flag);
    }
  }
  log(`Done: ${done}/${cfg.numBuys} buys, ${sol(spent)} SOL ${cfg.dryRun ? 'quoted' : 'spent'}`);
}

main().catch((e) => die(e.message));
