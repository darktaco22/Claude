// Shared helpers: config parsing, wallet loading, Jupiter quote/swap, sending.
import 'dotenv/config';
import fs from 'node:fs';
import { Connection, Keypair, PublicKey, VersionedTransaction, LAMPORTS_PER_SOL } from '@solana/web3.js';
import bs58 from 'bs58';

export { LAMPORTS_PER_SOL };
export const SOL_MINT = 'So11111111111111111111111111111111111111112';

export function die(msg) {
  console.error(`Error: ${msg}`);
  process.exit(1);
}
export function required(name) {
  const v = process.env[name];
  if (!v) die(`Missing ${name} (see .env.example)`);
  return v;
}
export function num(name, def) {
  const raw = process.env[name];
  if (raw === undefined || raw === '') {
    if (def === undefined) die(`Missing ${name}`);
    return def;
  }
  const v = Number(raw);
  if (!Number.isFinite(v) || v < 0) die(`${name} must be a non-negative number`);
  return v;
}
export function int(name, def) {
  const v = num(name, def);
  if (!Number.isInteger(v)) die(`${name} must be an integer`);
  return v;
}

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const ts = () => new Date().toISOString().replace('T', ' ').slice(0, 19);
export const log = (...a) => console.log(`[${ts()}]`, ...a);
export const sol = (lamports, dp = 6) => (lamports / LAMPORTS_PER_SOL).toFixed(dp);

export function baseConfig() {
  return {
    rpcUrl: process.env.RPC_URL || 'https://api.mainnet-beta.solana.com',
    jupBase: (process.env.JUP_BASE || 'https://lite-api.jup.ag/swap/v1').replace(/\/$/, ''),
    jupApiKey: process.env.JUP_API_KEY || '',
    outputMint: required('OUTPUT_MINT'),
    slippageBps: int('SLIPPAGE_BPS', 100),
    maxPriceImpactPct: num('MAX_PRICE_IMPACT_PCT', 2),
    maxPriorityLamports: int('MAX_PRIORITY_LAMPORTS', 100_000),
    minSolReserve: num('MIN_SOL_RESERVE', 0.01),
    dryRun: (process.env.DRY_RUN ?? 'true').toLowerCase() !== 'false',
  };
}

export function loadKeypair() {
  if (process.env.PRIVATE_KEY) return Keypair.fromSecretKey(bs58.decode(process.env.PRIVATE_KEY.trim()));
  const path = process.env.KEYPAIR_PATH;
  if (!path) die('Set KEYPAIR_PATH (Solana CLI JSON keypair) or PRIVATE_KEY (base58)');
  return Keypair.fromSecretKey(Uint8Array.from(JSON.parse(fs.readFileSync(path, 'utf8'))));
}

export const connect = (cfg) => new Connection(cfg.rpcUrl, 'confirmed');

export async function getMintDecimals(conn, mint) {
  const info = await conn.getParsedAccountInfo(new PublicKey(mint));
  const d = info.value?.data?.parsed?.info?.decimals;
  if (d === undefined) die(`Could not read decimals for mint ${mint}`);
  return d;
}

async function jup(cfg, path, init = {}) {
  const headers = { 'Content-Type': 'application/json', ...(cfg.jupApiKey && { 'x-api-key': cfg.jupApiKey }) };
  const res = await fetch(`${cfg.jupBase}${path}`, { ...init, headers });
  const body = await res.text();
  if (!res.ok) throw new Error(`Jupiter ${path.split('?')[0]} ${res.status}: ${body.slice(0, 300)}`);
  return JSON.parse(body);
}

// Quote spending `lamports` SOL on the output token.
export function getQuote(cfg, lamports) {
  const q = new URLSearchParams({
    inputMint: SOL_MINT,
    outputMint: cfg.outputMint,
    amount: String(lamports),
    slippageBps: String(cfg.slippageBps),
  });
  return jup(cfg, `/quote?${q}`);
}

export const impactPct = (quote) => Number(quote.priceImpactPct || 0) * 100;

// Build, sign, send and confirm the swap for a quote. Returns the signature.
export async function executeQuote(cfg, conn, kp, quote) {
  const { swapTransaction, lastValidBlockHeight } = await jup(cfg, '/swap', {
    method: 'POST',
    body: JSON.stringify({
      quoteResponse: quote,
      userPublicKey: kp.publicKey.toBase58(),
      wrapAndUnwrapSol: true,
      dynamicComputeUnitLimit: true,
      prioritizationFeeLamports: {
        priorityLevelWithMaxLamports: { maxLamports: cfg.maxPriorityLamports, priorityLevel: 'medium' },
      },
    }),
  });
  const tx = VersionedTransaction.deserialize(Buffer.from(swapTransaction, 'base64'));
  tx.sign([kp]);
  const sig = await conn.sendRawTransaction(tx.serialize(), { skipPreflight: false, maxRetries: 3 });
  log(`sent: https://solscan.io/tx/${sig}`);
  const conf = await conn.confirmTransaction(
    { signature: sig, blockhash: tx.message.recentBlockhash, lastValidBlockHeight },
    'confirmed',
  );
  if (conf.value.err) throw new Error(`tx ${sig} failed: ${JSON.stringify(conf.value.err)}`);
  log('confirmed');
  return sig;
}

// Ctrl+C once: finish the current step and stop. Twice: quit now.
export function stopFlag() {
  const flag = { stop: false };
  process.on('SIGINT', () => {
    if (flag.stop) process.exit(130);
    flag.stop = true;
    log('Stopping after the current step (Ctrl+C again to quit now)');
  });
  return flag;
}

export async function interruptibleSleep(sec, flag) {
  for (let t = 0; t < sec * 10 && !flag.stop; t++) await sleep(100);
}
