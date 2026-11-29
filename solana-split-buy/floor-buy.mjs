#!/usr/bin/env node
// Floor bid: watch the price and buy whenever the token can be bought at or below
// FLOOR_PRICE (SOL per token), up to BUDGET_SOL in total. The check uses the price
// you would actually pay for the chunk, including its price impact, so no buy ever
// fills above the floor. Works like a standing limit order. Dry run unless DRY_RUN=false.

import {
  baseConfig, num, die, log, sol, loadKeypair, connect, getQuote, impactPct,
  executeQuote, getMintDecimals, stopFlag, interruptibleSleep, LAMPORTS_PER_SOL,
} from './lib.mjs';

const cfg = {
  ...baseConfig(),
  floorPrice: num('FLOOR_PRICE'), // SOL per whole token
  buySol: num('BUY_SOL', 0.1), // size of each buy
  budgetSol: num('BUDGET_SOL'), // total the bot may spend, then it stops
  pollSec: num('POLL_SEC', 15),
  cooldownSec: num('COOLDOWN_SEC', 60), // wait after each buy
};

async function main() {
  if (cfg.floorPrice <= 0) die('FLOOR_PRICE must be > 0');
  if (cfg.buySol <= 0 || cfg.budgetSol <= 0) die('BUY_SOL and BUDGET_SOL must be > 0');

  const kp = loadKeypair();
  const conn = connect(cfg);
  const decimals = await getMintDecimals(conn, cfg.outputMint);
  const chunk = Math.floor(cfg.buySol * LAMPORTS_PER_SOL);
  const budget = Math.floor(cfg.budgetSol * LAMPORTS_PER_SOL);
  const balance = await conn.getBalance(kp.publicKey);

  log(`Wallet ${kp.publicKey.toBase58()} balance ${sol(balance, 4)} SOL`);
  log(`Floor ${cfg.floorPrice} SOL/token on ${cfg.outputMint}: buy ${cfg.buySol} SOL at a time, budget ${cfg.budgetSol} SOL`);
  log(cfg.dryRun ? 'DRY RUN (set DRY_RUN=false to trade)' : 'LIVE MODE');
  if (!cfg.dryRun && balance < budget + cfg.minSolReserve * LAMPORTS_PER_SOL) {
    die(`Not enough SOL for the budget: need ~${sol(budget + cfg.minSolReserve * LAMPORTS_PER_SOL, 4)} incl. reserve`);
  }

  const flag = stopFlag();
  let spent = 0, buys = 0, fails = 0;
  while (!flag.stop && spent < budget) {
    const lamports = Math.min(chunk, budget - spent);
    try {
      const quote = await getQuote(cfg, lamports);
      const tokens = Number(quote.outAmount) / 10 ** decimals;
      const price = lamports / LAMPORTS_PER_SOL / tokens; // average SOL per token for this buy
      const impact = impactPct(quote);
      fails = 0;

      if (price > cfg.floorPrice) {
        log(`price ${price.toPrecision(6)} > floor ${cfg.floorPrice}, waiting`);
        await interruptibleSleep(cfg.pollSec, flag);
        continue;
      }
      if (impact > cfg.maxPriceImpactPct) {
        log(`at floor but impact ${impact.toFixed(2)}% > ${cfg.maxPriceImpactPct}%, waiting (lower BUY_SOL?)`);
        await interruptibleSleep(cfg.pollSec, flag);
        continue;
      }

      log(`price ${price.toPrecision(6)} <= floor: buying ${sol(lamports)} SOL -> ${tokens} tokens (impact ${impact.toFixed(3)}%)`);
      if (!cfg.dryRun) await executeQuote(cfg, conn, kp, quote);
      else log('DRY RUN: not sending');
      spent += lamports;
      buys++;
      log(`spent ${sol(spent)} / ${cfg.budgetSol} SOL`);
      await interruptibleSleep(cfg.cooldownSec, flag);
    } catch (e) {
      fails++;
      log(`error: ${e.message}`);
      if (fails >= 5) { log('5 errors in a row, stopping'); break; }
      await interruptibleSleep(cfg.pollSec, flag);
    }
  }
  log(`Stopped: ${buys} buys, ${sol(spent)} SOL ${cfg.dryRun ? 'quoted' : 'spent'}${spent >= budget ? ' (budget used up)' : ''}`);
}

main().catch((e) => die(e.message));
