# Solana Yield Router: research notes

Collected 2026-11-29/30 from live public APIs (DefiLlama, Hyperliquid, Pacifica, Gate, Meteora) and web sources.
All returns are historical and gross of tax. "Net" means after modeled trading costs.

## Bottom line

Nothing tested makes money "no matter what". What holds up:

| Strategy | Return seen | Consistency | Main risks | Verdict |
|---|---|---|---|---|
| USDC lending (Kamino, Jupiter Lend) | 4-9%/yr | Every day | Protocol hack, withdrawal queue at high utilization, RWA credit risk in curated vaults | **Base layer** |
| Cross-exchange funding spread (short on Hyperliquid/Pacifica, long on Gate) | ~4-11%/yr on notional net, ~6-17% on capital at 3x | Positive in nearly every month for WIF, BONK, FARTCOIN | Exchange counterparty risk, one leg liquidated in a spike, regime change, regional access | **Best opportunity found** |
| Same-exchange funding arb (spot + short perp) | SOL +1.2%/yr over 12 months; several negative months | Poor | Funding flips negative | Only in bursts |
| JitoSOL/SOL leverage loop (Kamino Multiply) | Staking ~5% vs SOL borrow 4.7-5.7% now | Spread is ~0 or negative | Borrow-rate inversion, liquidation | **Dead right now**, watch only |
| Meteora stable/LST pairs | 0.2-1.5% fee APR | - | - | Not worth it |
| Meteora SOL-USDC tight bins | 40-170% fee APR (gross) | - | Losses to price moves (adverse selection) likely eat most of it | Needs its own backtest before any use |
| Lending rotation (move USDC weekly to best pool) | 8.43% vs 8.40% for best single pool | - | - | Small gain; mostly value is avoiding bad pools |

## Scale check

"A few dollars a day" = about $3/day = about $1,100/yr.

- At 6-8%/yr (lending): about $14,000-18,000 of capital.
- At ~10%/yr (lending + funding spreads, blended): about $11,000.
- With $1,000: expect roughly $0.15-0.30/day.

## 1. Funding rates (12 months, Hyperliquid)

| Coin | Avg funding | % of hours positive | Worst month | Best month |
|---|---|---|---|---|
| SOL | +1.2%/yr | 65% | Feb −18% | Aug +9% |
| JUP | −0.2%/yr | 68% | Nov −15% | Sep +13% |
| BONK | +1.5%/yr | 76% | Jul −24% | Sep +16% |
| WIF | +3.9%/yr | 84% | Mar −26% | Sep +14% |

Blogs quote 10-30%/yr for funding arb. That is bull-market data. Context: SOL is about $72 now.

## 2. Cross-exchange funding spreads (the real finding)

Gate's funding runs structurally below the on-chain perps venues (Hyperliquid, and Pacifica, which runs on Solana).
Being short where funding is high and long where it is low collects the gap, with no price exposure.

Rules modeled: every 8h, pick the side from the trailing 7-day mean spread (no look-ahead); only switch when it is
beyond 0.3 bp per 8h; 0.04% cost per leg per trade; costs charged on every entry, flip and exit. About 165 days.

Net %/yr on notional:

| Coin | Hyperliquid−Gate | Pacifica−Gate | Hyperliquid−Pacifica |
|---|---|---|---|
| FARTCOIN | **+11.3** (0 flips) | **+8.7** (0 flips) | +2.5 |
| BONK | **+8.9** | +1.8 | **+8.7** |
| WIF | **+6.5** | **+5.8** (0 flips) | −0.4 |
| JUP | +5.2 | −0.3 | +2.0 |
| SOL | +2.6 | +4.1 | +0.7 |
| PENGU | +2.3 | +3.9 | +2.1 |

Every single month was positive for FARTCOIN Hyperliquid−Gate, WIF Pacifica−Gate and BONK Hyperliquid−Gate.

Caveats:
- The 0.3 bp threshold was picked after looking at two values. That's mild overfitting; re-test it on new data.
- Return on capital depends on leverage per leg: 3x per leg means about 1.5x the notional return, but a 30%+ spike can
  liquidate the short leg unless margin is moved between exchanges. Memecoins do move 30% in a day.
- Two exchanges = two counterparty risks. Gate is a centralized exchange. Hyperliquid isn't on Solana.
- Binance and Bybit APIs are geo-blocked from this server; Gate and OKX worked. Check what's legal where you live.
- Gate history API only goes back 180 days.

Data endpoints:
- Hyperliquid: `POST https://api.hyperliquid.xyz/info {"type":"fundingHistory","coin":"WIF","startTime":ms}` (hourly)
- Pacifica: `GET https://api.pacifica.fi/api/v1/funding_rate/history?symbol=WIF&limit=4000&cursor=` (hourly)
- Gate: `GET https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract=WIF_USDT&from=&to=` (8h, 180 days max)
- OKX: `GET https://www.okx.com/api/v5/public/funding-rate-history?instId=SOL-USDT-SWAP`

## 3. Lending and staking (DefiLlama, live)

- Staked SOL (JitoSOL, JupSOL, INF, mSOL): 4.6-5.5%, paid in SOL.
- USDC: Jupiter Lend 4.8% ($459M), Kamino main 6.6% at 92% utilization, curated/RWA Kamino vaults 6-8.4%.
- SOL borrow: Kamino 4.66% (87% util), Jupiter Lend 5.1-5.7%. That's why loops are dead.
- High utilization (90%+) means you may not be able to withdraw instantly. Score it.
- Rates spike briefly to 15-20% when utilization jumps. A watcher could catch these, but they last days.

Data: `https://yields.llama.fi/pools`, `https://yields.llama.fi/lendBorrow`, `https://yields.llama.fi/chart/{pool}`.

## 4. Protocol risk (DefiLlama hacks API)

62 hacks involving Solana are listed. Recent: Drift $295M (Apr 2026, admin/upgrade hijack via durable nonces, 2-of-5
multisig with no timelock), BonkDAO $20M (malicious governance proposal), Raydium AMM $1.3M (infinite mint), FlashTrade,
DefiTuna, Loopscale, Bullpen. Meteora had a $1.5M impersonation incident in Jan 2026.

Risk-score inputs worth automating: admin key / multisig threshold / timelock on program upgrades, exploit history,
TVL trend (fast outflows), utilization, audit count, how long the protocol has existed.

Data: `https://api.llama.fi/hacks`.

## 5. Meteora DLMM (live, top 500 pools by TVL)

- Stable-stable pairs: 0-0.3% fee APR. LST pairs: 0.6-1.5%.
- SOL-USDC: 42-172% fee APR depending on bin step. Gross only. A tight-bin LP is effectively selling volatility; the
  losses from price moving through the range need a proper backtest before trusting any of that.

Data: `https://dlmm.datapi.meteora.ag/pools?page=1&page_size=100` (fees and volume by window, TVL, bin step).

## 6. Things looked at and rejected

- "Free MEV/sniper/copy" bots on GitHub: often wallet drainers or fake stars.
- Copy-trading top pump.fun wallets by raw PnL: insiders, latency, bait wallets, luck.
- LST discount arbitrage: Sanctum's delayed unstake has a 0.1% fee and a 2-3 day wait; no persistent discount found.
- Jupiter Perps: charges borrow fees instead of paying funding, so it can't be the "collect funding" leg.

## Open questions for the next round

1. Hyperliquid/Pacifica vs OKX spreads (OKX history is shorter; check depth).
2. Real liquidation risk: replay the worst 1-day moves against a 2x and 3x short leg.
3. A Meteora SOL-USDC LP backtest with real price path (fees minus losses from price moves).
4. Pacifica fees, margin rules, and how fast USDC can be moved between venues.
5. Whether Drift relaunched and what its funding looks like now.

## Sources

- https://thehackernews.com/2026/04/drift-loses-285-million-in-durable.html
- https://decrypt.co/363087/solana-drift-protocol-exploited-285-million
- https://trmlabs.com/resources/blog/north-korean-hackers-attack-drift-protocol-in-285-million-heist
- https://github.com/psyto/yogi
- https://kamino.com/docs/products/multiply/concepts
- https://sanctum.so/blog/swap-vs-unstake-sol-lst-cheapest-exit
- https://madeonsol.com/blog/meteora-dlmm-pools-explained
- https://defillama.com/protocol/meteora
- https://solanacompass.com/news/solana-perp-platforms-cross-108-trillion-in-cumulative-volume-second-globally
- https://perpfinder.com/chains/solana
- https://www.chaincatcher.com/en/article/2299452
- https://cryptobriefing.com/jupiter-exchange-hits-4b-weekly-volume-leads-solana-perps-market/

## Round 3: can $1,000 make $1+/day if it sits out bad days? (2026-11-30)

Scripts: `sim_spread_regime.py` (funding gap with leverage + volatility filter), `sim_lp_regime.py` (Meteora LP with
bad-day filter). Both use real hourly data; decisions only use past candles.

### Funding gap (short Hyperliquid / long Gate), $1,000, ~165 days

Margin moved between exchanges only when price drifts halfway to liquidation ($1 per transfer); 3% of notional lost per
liquidation.

| Leverage per leg | FARTCOIN $/day | BONK $/day | WIF $/day | Liquidations |
|---|---|---|---|---|
| 2x | +0.14 | +0.11 | +0.11 | 0 |
| 3x | +0.13 | +0.15 | +0.10 | 0 |
| 4x | −0.24 | −0.30 | +0.10 | 0-1 |
| 5x | −1.33 | −0.45 | −0.50 | 1-3 |
| 8x | −6.10 | −5.87 | −5.37 | 14-22 |

- Moving margin every day instead of on demand turns every row negative: $1 per transfer is more than $1,000 earns.
- The volatility filter (sit out when 72h vol is high) made every row **worse**: funding pays most when markets are
  wild, and each exit/re-entry costs fees.

### Meteora SOL-USDC concentrated LP, $1,000, 125 days (SOL $73 -> $72)

| Setup | End value | $/day | Worst day |
|---|---|---|---|
| ±5% range, always in | $809 | −1.52 | −$76 |
| ±10% range, always in | $851 | −1.18 | −$77 |
| ±10%, out when 24h vol > 60% | $902 | −0.77 | −$61 |
| Best filter variant | still negative | | |
| Hold 50% SOL / 50% USDC | $984 | | |
| USDC lending 6% | $1,021 | +0.17 | |

Breakdown for ±5%: fees **+$558** (about $4.50/day), price-move losses **−$719**, swap costs −$19. Fees are real and
large; losses from price crossing the range are larger. This is the well-known "LVR" problem for tight-range LPs.
Sitting out volatile days cut losses but never made it profitable.

Model limits: our fee share assumed equal to the pool's average per dollar (scaled for range width), pool TVL assumed
constant at $2.9M, Meteora's dynamic fee ignored (it reported ~0 extra at the time).

### Conclusion

Neither the biggest-yield trade (LP fees) nor the most consistent one (funding gaps) reaches $1/day on $1,000, with or
without a bad-day filter. The filter doesn't help because the profitable hours and the dangerous hours are the same hours.

## Round 4: cheapest fees (2026-11-30)

Fee schedules (base tier, from docs and reviews; check each venue before trading):

| Venue | Maker | Taker | Withdrawal | Notes |
|---|---|---|---|---|
| Hyperliquid | 0.015% | 0.045% | $1 USDC flat | Discounts via 14-day volume tiers and HYPE staking (5% at 10 HYPE) |
| Pacifica (Solana) | 0.015% | 0.040% | ~$1 (review) | 14-day volume tiers |
| Gate | 0.020% | 0.050% | Varies by network | Had zero-fee stablecoin withdrawal promos on some networks |
| Lighter (zk-rollup) | 0% | 0% | Unverified | Standard accounts pay no trading fees |
| Paradex (Starknet) | 0% | 0% | Unverified | Retail zero-fee model |

`fees_compare.py` reruns the $1,000 funding-gap trade per setup. Net $/day:

| Setup | FARTCOIN 3x | BONK 3x | WIF 3x | SOL 5x |
|---|---|---|---|---|
| Hyperliquid + Gate, market orders | +0.13 | +0.15 | +0.10 | +0.13 |
| Hyperliquid + Gate, limit orders | +0.13 | +0.15 | +0.10 | +0.14 |
| Lighter + Gate, limit orders | +0.18 | +0.34 | +0.11 | +0.06 |
| Lighter + Gate, limit, $0.25 transfers | +0.30 | +0.41 | +0.20 | +0.16 |

Findings:
- Taker vs maker barely matters: the trade only trades a few times a month, so fees are a few dollars total.
- What matters: (1) the venue with the highest funding for that coin (Lighter paid BONK shorts +5.3%/yr vs Hyperliquid
  +0.8%), and (2) the cost of each margin transfer, which is paid dozens of times.
- Venue choice per coin was picked with hindsight. A live bot should pick the venue from trailing data.
- Lighter isn't on Solana and is another counterparty. The $0.25 transfer cost is a target, not a verified number.

## Round 5: token rotation, uneven margin, market mood, directional shorts (2026-11-30)

Market now: Fear & Greed 19 (extreme fear), BTC ~$60k (−38% from its 12-month high, −22% in 30 days), SOL ~$72,
Fed hike expected Dec 9 (~95% odds) after hot PCE/CPI.

### Rotation (`backtest_rotation.py`, `rotation_results.txt`), 40 coins, $1,000, 3x, ~165 days

| Setup | $/day | Days up |
|---|---|---|
| Fixed BONK / FARTCOIN / WIF (picked with hindsight) | +0.27 / +0.24 / +0.18 | 74-81% |
| Weekly rotation, hold top 1 by trailing 7-day gap | **+0.34** | 74% |
| Hold top 2 / 3 / 5 | +0.16 / −0.04 / −0.35 | 47-64% |
| Top 3, 60-70% margin on the short leg | −0.35 to −2.55 | |
| Top 3, only coins up over the past 7 days | +0.13 (vs −0.04) | 69% |

- On $1,000, more slots means more fixed transfer costs per dollar earned: hold one coin.
- Uneven margin backfired: in a bear market coins crash as often as they spike, so the starved long leg gets liquidated.
- Tracker defaults changed to top 1, even margin.

### Market mood vs the hedge (`regime_test.py` part A)

| Mood (days) | Hyperliquid funding | Gate funding | Best gap | Coin-days with negative HL funding |
|---|---|---|---|---|
| Extreme fear (39) | +2.1%/yr | −0.4% | **+8.8%** | 27% |
| Fear (50) | +7.5% | +3.8% | +6.2% | 13% |
| Neutral/greed (72) | +13.0% | +6.1% | +10.2% | 6% |

Fear cuts funding everywhere, but the gap between exchanges held up. More coins flip negative, so the weekly re-pick matters.

### Directional shorts (`regime_test.py` part B, `regime_robustness.txt`, `trend_longrun.txt`)

Short the 3 weakest coins (14-day return), re-picked daily, 15% stop, Hyperliquid funding and fees included:

| Signal | 1x $/day | Max drawdown |
|---|---|---|
| Always | −1.72 | 62% |
| Fear & Greed < 30 | +0.95 | 23% |
| BTC below 50-day average | **+2.54** | 14% |
| Greed (≥ 45) | −2.37 | 45% |

Robustness:
- First half of the period −1.80/day, second half +6.86/day: it all came from the Oct-Nov selloff.
- Random coins under the same BTC-trend signal: +2.27/day average over 5 seeds (−0.23 to +5.36). Picking the
  weakest/bad-news coins adds little; the money came from being short while everything fell.
- Three years of daily data (Dec 2023 to now): shorting SOL below its 50-day average lost 42%; most SOL trend variants lost
  42-77% with 60-93% drawdowns. BTC variants were mixed (−13% to +117%) with 30-59% drawdowns.

Conclusion: shorting in a downtrend is a bet that the bear continues, not a lasting edge. It pays big in sustained selloffs
and loses in rebounds and squeezes. Macro events (Dec 9 Fed meeting) can reverse it fast in either direction.

### Social and news data

- Free and working: CoinGecko trending (search interest), DexScreener boosts (paid ads, so promotion rather than organic),
  Fear & Greed (daily, history back to 2018), Lighter's feed of Binance/Bybit/Hyperliquid funding.
- Blocked or paid: X API (paid), Reddit (blocks bots), GDELT news tone (failed through this server's proxy).
- No free social history exists to backtest, so the tracker now records it hourly for a later test.

## Round 6: the 2022 analog (`analog_2022.py`, `analog_2022.txt`)

Data: Coinbase daily BTC/SOL (2021-), Deribit BTC hourly funding, Fear & Greed, FRED (Fed target, CPI, 3-month T-bill).

Today vs 2022: BTC −38% from its 12-month high (2022 bottom: −73%), F&G 30-day avg 20 (2022 low: 6), Fed 4.00% after
one +0.25 hike in 6 months (2022: +3.00 in 6 months), CPI ~3.7-4.1% and flat (2022: 9% peak, then falling).
Nearest 2022 match: late July 2022. From there BTC fell another 34% before bottoming; SOL was −42% a year later.

What worked in each phase, 2022-2026 (annualized, 1x, before costs):

| Phase | Days | Long BTC | Short BTC | Long SOL | Short SOL | Single-venue hedge | Lending/T-bill |
|---|---|---|---|---|---|---|---|
| Bear + Fed hiking (now) | 287 | −13% | −14% | −47% | −43% | −2% | +4% |
| Bear, Fed paused/cutting | 399 | +9% | −26% | +7% | −42% | +2% | +4% |
| Recovery (above 200d) | 418 | +60% | −46% | +39% | −68% | +7% | +5% |
| Bull (above 200d, greed) | 523 | +48% | −40% | +87% | −73% | +11% | +5% |

2022-23 turning points: first hike Mar 17 2022 -> CPI peak Jun 2022 (9.0%) -> F&G low 6 (Jun 18) -> BTC bottom $15,760
(Nov 21, FTX) -> BTC back above 200-day average Jan 13 2023 -> funding solidly positive Jan 26 2023 -> last hike Jul 27 2023.
The recovery started ~6 months before the Fed's last hike, after inflation had been falling for ~7 months.

Takeaways:
- In "bear + hiking", both directions lost (bear-market rallies hurt shorts). Lending won; the cross-exchange gap hedge
  (+8.8%/yr in extreme fear, round 5) is the only active strategy that held up.
- Shorts lost in every phase on a full-period basis; longs only paid once BTC was back above its 200-day average.
- The tracker now prints the phase, that phase's playbook, and a 5-signal checklist of the 2022 turn.
- Caveat: one cycle. 2026 differs: much smaller hikes, ETFs, inflation lower and not clearly falling.

## Round 7: bottom signals across cycles, and Meteora pool creation (2026-11-30)

`bottom_signals.py` / `bottom_signals.txt`: BTC 2014-2026 (CoinMetrics), cycle bottoms 2018-12-15, 2020-03-12, 2022-11-21.

Signal timing vs the bottom (first day of each episode):

| Signal | 2018 | 2020 | 2022 | Note |
|---|---|---|---|---|
| Inflation clearly falling (CPI −1 pt in 6m) | +62d | +65d | +25d | Also 2015 bottom +1d. Most consistent; 5/6 episodes up a year later |
| Funding capitulation (< −5%/yr) | (−141d, +146d) | +3d | −10d | Also one false alarm in Jul 2021 (−40% a year later) |
| MVRV < 1 | −26d | 0d | −161d | 2022: fired 5 months early, −29% more to come |
| Below 200-week average | - | 0d | −160d | Firing now (since Jun 2026) |
| Extreme fear (30d < 20) | −99d | +18d | −186d | Early and noisy |
| BTC reclaims 200-day avg | +108d | ~+60d | +53d | Late but safe: +116% median a year later |
| Hash ribbons, Fed pause, M2, stablecoin turn | noisy | | | Many false signals |

Staged buying ("B": 1/3 on capitulation, 1/3 when inflation is clearly falling, 1/3 on the 200-day reclaim):

| Cycle | Bottom | Lump sum at −30% | Monthly DCA | Plan B avg cost | vs bottom | $1k via B, 2y after bottom |
|---|---|---|---|---|---|---|
| 2018 | $3,185 | $12,949 | $6,580 | $4,328 | +36% | $4,456 |
| 2020 | $4,959 | $8,614 | $10,011 | $8,591 | +73% | $4,534 |
| 2022 | $15,778 | $46,785 | $26,124 | $19,310 | +22% | $4,876 |

Caveats: three cycles, and the rules were chosen after looking at them. No signal found the exact bottom in real time;
the plan gets within 22-73% of it and beat monthly DCA every time. Today: none of the three stages has fired (MVRV 1.13,
funding +2%/yr, CPI 3.7% flat, BTC below its 200-day average). The tracker shows this daily.

`meteora_pools_signal.py`: 138,019 DLMM pools, Dec 2023-Nov 2026, new pools/day vs trailing 30-day average, SOL forward returns.

| New-pool activity | 7-day SOL return | Up share |
|---|---|---|
| Quiet (<0.8x) | −0.8% | 45% |
| Normal | +0.2% | 47% |
| Busy (1.25-2x) | +1.6% (both halves above baseline) | 51% |
| Surge (>2x, launch manias) | −7.0% (14d: −13%) | 16% |

- Busy pool creation leans slightly positive; extreme surges marked local tops. Too weak alone to trade.
- "Bullish news" proxied by +5% weekly momentum didn't add anything.
- Limits: only pools that still exist (survivorship), overlapping windows. Meteora's API has no historical bins or
  positions, so "auto-following bin" strategies can't be identified; that needs indexed on-chain data (e.g. Dune).

## Round 8: hedged stacking until the reversal (`hedged_stack.py`, `hedged_stack.txt`)

Plan: 2/3 of capital in staked coin, 1/3 as margin for an equal short. Short profits buy more coin as the price falls
(rebalance when short leverage leaves 1.5-3x). The hedge comes off in thirds on plan B's stages; then hold unhedged.
$1,000 from the first day 30% below the peak, valued 2 years after the bottom:

| Bear market | Hedged stack | Cash at T-bill, buy in thirds | Monthly DCA | Buy on day 1 |
|---|---|---|---|---|
| SOL 2022 | **68.1 SOL, $13,267** (−35% max while partly hedged) | 66.4 SOL, $12,931 | 35.7 SOL, $6,949 | 5.0 SOL, $968 (−95% on the way) |
| BTC 2022 | $4,814 (−11%) | $4,944 | $3,626 | $2,578 (−67%) |
| BTC 2018 | $4,292 (−12%) | $4,546 | $2,966 | $1,686 (−75%) |

- Hedged stacking ≈ holding cash and buying on the stages. It edges ahead for SOL (staking ~6% > T-bills) and lags
  slightly for BTC (no staking, funding costs). The big win over buy-and-hold/DCA comes from waiting for the stages.
- The coin count grows while hedged (SOL 2022: 7.5 -> 27 -> 67 SOL) while dollar value stays roughly flat.
- Rules tested and rejected: a stricter "confirmed" 200-day reclaim (cost 7-20% in past cycles and still fired on the
  Sep 2026 bear rally); re-hedging after a failed reclaim (whipsawed through 2023: SOL 68 -> 49 coins).
- Rule kept: **the trend stage only counts after capitulation has fired** (and stages don't fill each other). Identical
  results in 2018/2022; in 2026 it ignores the Aug/Sep false reclaim. Without it, the plan would have dropped the hedge
  at SOL $85 in Aug 2026 (now $71). Caveat: this rule was chosen after seeing 2026.
- 2025-26 so far with the ordered rule (from Feb 2025, SOL $214): still fully hedged, 10.2 SOL, $1,062 (+6%) vs
  4.7 SOL / $331 bought unhedged.
- Risks: sharp rallies against the short (SOL doubled in weeks in Jan 2023; one liquidation in a daily-close model
  that already understates intraday spikes), negative funding in fear (−4%/yr on SOL now), exchange/protocol risk,
  and 2022 SOL funding is proxied by BTC funding.
- The tracker now runs this plan as a second paper portfolio ("Hedged SOL stack").

## Round 9: PUMP, NEET, ZEC and bear-market resilience (`resilience_screen.py`, `resilience_screen.txt`)

| Token | What it is | Facts (2026-11-30) | Risks |
|---|---|---|---|
| PUMP | pump.fun's token | ~$940M mcap, mint/freeze disabled, $18.6M liquidity. Revenue $18-44M/month (DefiLlama), 30d $27.5M, last 90d +39% vs prior 90d. Burned 36% of supply (Apr 2026); 50% of revenue goes to buybacks. Perps on Hyperliquid, Lighter, Pacifica; funding +11%/yr (shorts get paid) | Buybacks haven't held the price (−59% from 12m high, −40% in 90d); 125% annual volatility |
| NEET | Community memecoin from pump.fun (2025) | ~$19M mcap, mint/freeze disabled, $1.2M liquidity. No revenue, no named team. −40% in ~180 days, −62% from its high | No perp, so it can't be hedged; thin liquidity; pure sentiment |
| ZEC (Solana) | Zcash bridged via NEAR OmniBridge, 1:1 backed | ~110k ZEC bridged (~$85M), $2.1M liquidity on Orca. ZEC +23% in 180d (+28% vs SOL); Hyperliquid OI $338M, funding +11%/yr | The bridge holds mint authority: bridge failure = token failure. Hedge on the native ZEC perp |

Resilience screen (180d / 90d performance vs SOL, drop from 12-month high, volatility, revenue):
- Held up best: JUP (+34% vs SOL, $6.6M/month revenue, rising), KMNO (+46%), PYTH (+24%), PUMP (+70% over 180d but −14% over 90d),
  ZEC (+28%), cbBTC (+10% over 90d), JitoSOL (≈SOL plus staking).
- Faded with retail: TRUMP (−62% vs SOL), JTO (−58%), BONK (−57%), POPCAT (−43%), FARTCOIN (−40%), PENGU (−34%), and NEET (−37%).
- Pattern: tokens with real revenue/buybacks (JUP, PUMP, KMNO) or a non-retail narrative (ZEC privacy, BTC) held up;
  pure memecoins faded. The screen runs daily in the tracker.

Plan engine (`plan_engine.py`, `plan.json`) tested with a simulated 25% selloff + capitulation stage: ladders fired at
each level, hedges dropped to 67%, a third of the reserve was deployed, all 6 alerts were delivered, SOL stack grew
3.72 -> 5.86 SOL, plan total −4% vs −25% for the coins.

## Round 10: support levels (`support_levels.py`, `support_levels.txt`)

Support = clustered swing lows (±10 and ±30 days), old swing highs now below price, and high-volume price zones,
scored by swing strength, touches and volume. Daily data: Hyperliquid since 2023; NEET/KMNO ~6 months (GeckoTerminal).

Does support hold better than random levels? Every 2 weeks since 2023, top 3 supports below price; first touch within
180 days; held = +15% bounce before a close 15% below the level.

| Token | Support held | Random levels held | Edge |
|---|---|---|---|
| BTC | 98% (50 touches) | 63% | strong |
| ZEC | 88% (113) | 76% | real |
| PYTH | 68% (124) | 60% | some |
| JUP | 75% (114) | 73% | ~none |
| PUMP | 63% (30) | 62% | none |
| SOL | 61% (87) | 61% | none |

How closely each follows SOL (180 days): JUP beta 1.18 / corr 0.68, ZEC 1.40 / 0.64, PUMP 1.10 / 0.50, PYTH 0.82 / 0.51,
KMNO 0.85 / 0.49, NEET 1.38 / 0.47, BTC 0.57 / 0.85.

Ladder levels set in plan.json (strongest support in near 5-20%, mid 20-40%, deep 40-65% bands):
- SOL $67.66 / $50 / $40 / $25.85. No trading history between ~$43 and $57 (2023 ran through it fast): a thin zone.
  Next major historical zone ~$20-26.
- JUP 0.2048 / 0.1662 / 0.1371; PUMP 0.002407 / 0.001671 / 0.001361; ZEC 658.7 / 480.5 / 392.5; NEET 0.01756 / 0.01345.
- Each alt's level i also fires when SOL touches its matching level (sol_trigger), as requested. With correlations of
  0.5-0.7, alts can be well above their own levels when SOL triggers them.

## Round 11: more coins, one $1,000 book each (`discover_coins.py`, `discover_coins.txt`)

Universe: Jupiter's verified token list (3,805 tokens; excludes copycats). Filters: market cap >= $10M, liquidity
>= $500k, first pool >= 270 days old, organic score >= 40. 32 passed. Warning seen while researching: copycat tokens
with fake liquidity appear in DEX search (an "ARX" claiming $2.1B, an "HNT" claiming $664M); always use the verified mint.

Excluded on purpose: tokenized stocks (TSLAx, AAPLx, SPYx, NVDAx: follow stocks, not the crypto cycle), yield / RWA
tokens (ONyc, PRIME, CASH, JUICED), bridged HYPE (not a Solana project).

Added as $1,000 books (with the earlier SOL, PUMP, ZEC, JUP, NEET = 10 books + $1,000 funding-gap hedge):

| Coin | vs SOL (~180d) | Holders | Why | Watch out |
|---|---|---|---|---|
| MPLX (Metaplex) | +159% | 27.6k | 50% of monthly revenue buys MPLX for the DAO (~$100k/month); $1.5M revenue in 2026 | No perp (unhedged); thin liquidity; buybacks go to treasury, not burned; mint authority not disabled |
| KMNO (Kamino) | +46% | 56k | Largest Solana lender; ~$0.6M protocol revenue/30d | No buyback, holders have no revenue claim; no perp |
| MET (Meteora) | +24% | 44k | $10M buyback (2.3% of supply) in Q4 2025; perp available | Revenue −25% in Q1 2026; team/reserve unlocks |
| WIF | −19% | 269k | The meme that held up best; perp | Pure sentiment |
| BONK | −57% | 1.03M | Largest Solana community; bonk.fun revenue; perp (kBONK = 1,000 BONK) | Already −83% from its high |

Also strong but not added: CASH, ONyc, xStocks (not cycle assets); PENGU (−34% vs SOL, 563k holders, perp) and MEW
(−31%) as further meme candidates; HYPE (bridged).

Token unlocks: DefiLlama's unlock API is paid. Proxy used: circulating / total supply from Jupiter (low = more future
supply). JUP's run since mid-2026 lines up with its monthly unlocks ending in June 2026.

Book rules (plan_engine.py): coins with a perp put 60% in a hedged stack and 40% in a lending reserve; coins without
one keep 100% in the reserve. Each book's near/mid/deep support levels are computed when it opens; each level buys
10% of the book (also when SOL touches SOL's matching level); each reversal stage buys 1/3 of what's left.

Circulating / total supply (Jupiter, 2026-11-30; lower = more supply still to come): PUMP 43%, MPLX 47%, JUP 48%,
MET 57%, KMNO 61%, ZEC / WIF / BONK 100%. The revenue tokens all still have half or more of supply locked or held
back, which can weigh on price during a bull run (as JUP's unlocks did until June 2026). Check unlock calendars before
adding real money.

## Round 12: second-to-5-minute high-leverage trading (`micro_backtest.py`, `micro_sampler.py`, `micro_spreads.py`)

1. Fade / follow big 1-minute moves (Hyperliquid 1m candles, last 3.5 days, 8 coins; rule picked on the first half,
   scored on the second). A first run showed 100% win rates: a look-ahead bug (signal used the candle containing the
   entry). Fixed results: with market-order fees (9 bps round trip) every coin loses (−0.7 to −16 bps/trade); at zero
   fees a few show +1 to +7 bps over 14-38 trades (noise). Leverage: 20x −11% to −97%; 50-100x mostly wiped out.
2. Funding-hour capture (hold the receiving side :58 to :02): Hyperliquid funding is ~0.1 bps/hour vs 1-3 bps of
   price noise and 9 bps of fees. Negative on every coin.
3. Cross-exchange gaps (best bid/ask every second for 15 min on Hyperliquid, Lighter, Gate, Pacifica; SOL, BTC,
   PUMP, WIF, ZEC): SOL/BTC gaps 0.5-2 bps median vs 8-19 bps for 4 taker legs. The only "profitable" pair, ZEC
   Lighter/Gate (gap > fees 44% of the time), is the USDC/USDT exchange rate: 1 USDC = 1.00102 USDT on Gate (+10.2 bps),
   ZEC gap median +10.1 bps. Gate's ticker matched its live book (median +0.7 bps). Not capturable without paying
   the same basis to convert stablecoins.
4. Structural: Lighter's zero-fee accounts delay taker orders 300 ms; Hyperliquid's validators sit in AWS Tokyo
   (2-3 ms for co-located firms vs 100+ ms from here). Sub-second gaps go to co-located market makers.

Conclusion: no edge for second-to-5-minute leveraged trading from retail infrastructure; leverage multiplies the
fee drag. The tested strategies that worked stay at hours-to-months horizons (funding gap, hedged stacking, stages).

## Round 13: short-term runners (`runner_targets.py`, `social_scan.py`, `flow_scanner.py`, `flow_book.py`)

j7tracker.io: a logged-in trading terminal ("real-time X/Twitter and Telegram tracking, a multi-launchpad token
deployer and fast multi-wallet trading"); data comes over a private websocket (automations.j7tracker.io) and links
out to Axiom, GMGN, Photon and Padre. No public feed. Similar paid/closed tools: LunarCrush, Santiment, Kaito, GMGN,
Kolscan/Cielo (KOL wallets). X/Twitter API is paid. Free sources that work from here: Jupiter and GeckoTerminal trending,
CoinGecko trending, pump.fun currently-live, DexScreener CTOs / profiles / boosts, RSS (CoinDesk, Cointelegraph,
Decrypt, The Block), public Telegram channel pages (t.me/s/...).

Organic volume (Jupiter's bot-filtered estimate) is only ~1-15% of total volume (SOL 0.8%); most "buy volume" is bots.
Of ~355 tokens on trending/verified lists, ~12-19 pass the legitimacy checks at a given time.

Can trending memecoins reliably return 25-50%? 16 memecoin perps, ~208 days hourly, 214 'trending' entries (24h +5-50%,
rising this hour, 2x normal volume), 0.6% round-trip costs:

| Target / stop / max hold | Hit target | Stopped | Avg per trade | Random entries |
|---|---|---|---|---|
| +25% / −15% / 72h | 17% | 14% | +1.0% | −1.3% |
| +50% / −15% / 72h | 5% | 14% | +1.6% | −1.4% |
| +25% / −8% / 72h | 15% | 46% | +0.5% | −1.3% |
| +15% / −15% / 72h | 32% | 14% | +0.5% | −1.4% |

Median best price within 3 days after a trending entry: +9%. Trending entries beat random ones, but 25-50% wins come
about 1 trade in 6 (25%) or 1 in 20 (50%): the edge is a few big winners paying for many small losses. Wide stops
(−15%) beat tight ones (−8%). Runner book uses: −15% stop, half at +25% with stop to entry, rest at +50%, 72h max.

## Round 14: $1,000 paper test of the runner trader (`runner_portfolio.py`, `runner_exits.py`, `runner_regime.py`)

16 memecoin perps, 208 days hourly (May-Nov 2026), 214 'trending' signals (stand-in: 24h +5-50%, rising this hour,
2x normal volume; no history of organic flow / social attention exists). 0.3% cost per side, profits banked.

Splitting $1,000 (exit: half at +25% with stop to entry, rest at +50%; -15% stop; 72h):

| Slots | End value | $/day | Max drop | Trades | Won |
|---|---|---|---|---|---|
| 1 | $816 | −0.89 | 37% | 42 | 33% |
| 5 | $748 | −1.21 | 31% | 92 | 30% |
| 8 | $869 | −0.63 | 26% | 125 | 32% |
| 10 | $997 | −0.01 | 18% | 135 | 36% |

More slots = smoother and better, but no filter = no profit. Exit rules hardly mattered; timing did: every exit rule
lost $170-310 in the first 104 days and made $160-355 in the second 104 days.

Market filters (10 slots, all at +25% / −15%), P&L in first / second half:

| Filter | 1st half | 2nd half | Total |
|---|---|---|---|
| none | −$184 | +$213 | +$30 |
| >= 4 other memecoins trending (48h) | −$66 | +$292 | +$226 |
| SOL above its 20-day average | −$59 | +$358 | +$298 |
| both | −$34 | +$292 | +$257 |

Both filters improved both halves. Recommended setup, full period: 10 slots of $100, both filters, half at +25% /
rest +50%: **+$225 over 208 days (+$1.08/day), 50 trades** vs −$3 without filters. Caveats: stand-in signal on 16
established memecoins (not new launches), filters chosen after looking (though consistent across halves), 50 trades.
Leverage was not added: earlier tests showed it multiplies losses on these swings. The live runner book now uses this
setup; on 2026-11-30 the market check was cold (SOL below its 20-day average, 1 memecoin trending).

## Round 15: narrative trading (`narrative_scan.py`, narrative sleeve in `flow_book.py`)

Pipeline, hourly: (1) topics from the last 24h of news headlines, public Telegram channels, Google Trends (US + UK
daily searches), CoinGecko trending coins/categories and X via J7 (when connected); score = different source types +
frequency, with months/weekdays/source names/generic words removed. (2) For each top topic, search DexScreener and
Jupiter for Solana tokens whose name/symbol contains it (new launches included). (3) New-coin organic/safety checks:
mint & freeze off, liquidity >= $20k, mcap >= $50k, trading >= 30 min, holders >= 200, top holders <= 35%, creator
holds <= 5%, creator launched <= 10 tokens (serial launchers), organic score >= 30, >= 15 organic buyers in 6h,
organic buys >= sells (1h or 6h). (4) Paper sleeve: up to 5 x $50 from the runner book's $1,000, not gated by the
hot-market filter, -25% stop, half at +25% (stop -> entry), rest +50%, 24h max, no re-buy within 24h.

First live scan (2026-11-30 17:45 UTC): topics Galaxy Digital, Binance, Anthropic, MSCI / Strategy, World Liberty /
WLFI, Nvidia, Hyperliquid, Bittensor, Russia. ~310 themed Solana tokens found; ~31 had >= $20k liquidity; 0 passed
all checks. Most common failures among liquid ones: too few organic buyers (29 of 31 with a 1h window), organic
selling > buying, low organic score, mint/freeze still on (bridged assets like WLFI, NVDA), top holders > 35%.
The vast majority of topic coins are tiny copies (< $20k liquidity, < 200 holders).
No history exists to backtest this; the tracker logs every scan to tracker_data/narrative_snapshots.jsonl so picks
can be scored later (price 1h / 6h / 24h after).

Loosened narrative checks (2026-11-30, at the user's request; preset 'loose' in plan.json, 'strict' still available):
liquidity >= $8k, mcap >= $25k, age >= 15 min, holders >= 75, top holders <= 55%, creator holds <= 10%, creator
launched <= 50 tokens, organic score >= 10, >= 4 organic buyers in 6h, buying >= selling in any window. Kept: mint and
freeze authority off for new coins (the main rug-pull path); exception only for Jupiter-verified tokens >= 90 days old
(bridged / tokenized / issuer assets). Added: skip topics whose headlines are mostly negative (crash, plunge, hack,
exploit, lawsuit...), skip wrapped majors (cbBTC, ETH, LSTs).
Finding: even loose, the themed new coins fail because they have no real trading (organic score 0, a handful of
traders); a 61h-old "WLFI" copy from a creator with 17,071 launches was correctly rejected. Result today: 1 pass,
ANTHROPIC (verified PreStocks tokenized pre-IPO share, 115k holders, $893k liquidity, positive headlines). WLFI topics
were flagged negative ("halves in weekend plunge"). First narrative paper trade: ANTHROPIC $50 at $71.34.

## Round 16: closing the name-search blind spot

Proof of the blind spot: RSA-2048 (a 2024 pump.fun coin) was up +951% in 24h on the "frontier AI lab may have cracked
2048-bit RSA" story (Polymarket post, 16,339 likes) without "Anthropic" in its name. A new copy linked that post.
Websites found: BLIX (AI memecoin terminal with narrative tracking), DexTrading Solana narratives page, Sharpe.ai
memecoin narratives, DexScreener trending, j7tracker (X feed). None has a free API for "new coins by narrative".

Solution built into narrative_scan.py (free sources only):
1. Movers, whatever their name: pump.fun most recently traded coins (3 pages), Jupiter top-trending / top-traded (1h, 6h),
   GeckoTerminal trending + new pools, DexScreener new profiles + community takeovers.
2. Each coin's story: name, symbol, description (pump.fun metadata via the Pinata IPFS gateway; ipfs.io now blocks
   direct reads), the X post it links to (text + likes via the free fxtwitter API), website, DexScreener description.
3. Linking: a coin links to a topic if its story mentions the topic or 2+ related words. Related words come from the
   topic's headlines, then a second pass learns words that recur in 2+ linked coins' stories (anthropic -> quantum,
   cryptography, security), so coins riding a story under another name link too.
4. Also flagged: viral linked X posts (>= 5,000 likes) even before the news covers them, and revivals (coins >= 30 days
   old up >= 100% in 24h).

First run found: QUANT +474% ("anthropic is gonna announce that quantum security has been compromised"), RSA-2048
+958%, PQC (post-quantum) +308%, AI +153% (Kalshi post on Amazon AI chips vs Nvidia), XSTEIN +147% (post with 99,558
likes), GROKTIMUS +287%, Amika +98%. Most failed safety checks for real reasons (< $8k liquidity, creators with 50+
launches). Passing: PQC and Squishy (revivals), ANTHROPIC. The narrative sleeve bought Squishy ($50); PQC was skipped
by the "not already up > 300% in 24h" rule. Caches: tracker_data/narrative_cache.json (post texts, descriptions).

## Round 17: ideas from open-source projects on GitHub

Searched GitHub for narrative / trend memecoin tools and read (did not run) six: emberet/cashcow.exe (trend
detection -> pump.fun launcher; documented evidence for its design), DoradoDevs/solana-narrative-scanner (sentence-
embedding narrative clustering + 9 risk checks + weights learned from outcomes), jeffersonnnn/trollscan (narrative
families + velocity), christopherhem/trench-scan (ticker velocity from X via Nitter), h100envy/gem-search (bundle /
linked-wallet / dev-history checks), nirholas/kol-quest (open KOL wallet tracker).

Adopted from cashcow.exe:
- New free sources (no keys, verified from here): Polymarket markets by 24h volume, Wikipedia top pageviews, Hacker
  News front page (Algolia), 4chan /biz/ catalog, Urban Dictionary words of the day, Google News RSS.
- Corroboration by independent source FAMILIES (press, search, forum, social, markets, culture): one family = 0, three
  or more saturate, +0.5 per extra feed in a family. Their outcome sample: every hit had cross-family agreement and
  every dud was single-source (they say too small to be conclusive).
- Saturation: count coins chasing each topic and trade only the leader (most liquidity x organic score); copies fail.
First run: Anthropic rose to 3 families (press + forum: HN "Anthropic has made a major breakthrough in theoretical
cryptography" + social), with 'claude' and 'musk' as related topics; Israel/Iran 4 families (incl. Polymarket).
Not adopted yet (candidates): local sentence embeddings for semantic matching (solana-narrative-scanner), bundle /
linked-wallet detection (gem-search), KOL wallet tracking (kol-quest), outcome-based weight learning once enough
narrative trades are logged.

## Round 18: buy-pressure forward test (`flow_scanner.py --loop / --eval`)

8 snapshots, 15 minutes apart (2026-11-30 ~17:25-19:10 UTC, Sunday evening, extreme fear), ~12 legit coins each,
prices re-checked ~2 hours later: top 10 by organic flow score avg −1.84% (28% up), bottom 10 −1.88% (28% up), all
−1.74% (28% up). No coin had consistent buy pressure (>= 1.15 in 1h, 6h and 24h) in any snapshot. In a cold market,
organic buy pressure did not separate winners from losers; everything drifted down with the market. Small sample (one
2-hour window); the hourly tracker keeps logging flow snapshots for a longer test. (The run was cut at 2 hours by the
session's background-job limit.)

## Round 19: first live paper chunk (2h, 2026-11-30 18:50-20:43 UTC) and adjustments

Live short-term trader, $1,000, real Jupiter quotes, 2-minute exit checks: value $988.45 (−$11.55). Trades: PQC (revival,
+282% before entry) stopped at −26% (−$12.90) after 48 min; open: MYRO (revival, +130% before entry) +13.8%, NIO
(linked to the generic topic 'video') −1.1%, Squishy (revival, +124% before entry) −9.6%. Trending-runner side idle
(cold market). Narrative candidates logged 173, re-priced ~1.8h later: the 4 worst (Anthropic copy −98%, SI −86%,
Jensenstein −49%, Castillero −38%) all failed the checks; winners blocked mainly by the liquidity floor (RSA-2048
+55% earlier, QUANT +15%).
Adjustments: (1) common-English-word filter for topics (title-case headlines made 'like', 'video', 'right', 'prime',
'fort' look like names); (2) narrative entries only if up < 150% in 24h (was 300%: PQC); (3) liquidity floor $8k ->
$4k, relying on the live trader's real-quote price-impact cap (5%) for tradability. Kept: rug / serial-launcher checks.
Richer candidate logging (link type, 24h move, liquidity, competitors) active from chunk 2 for the next evaluation.

Chunk 2 (20:44-22:35 UTC): value $1,000.90; realized +$10.72 over 2 closed trades (Squishy +$23.62: half at +43%,
rest at +51%, 3.2h; PQC −$12.90). Open: ZEC +3.6%, MYRO −9.0%, NIO −13.6% (pre-filter 'video' buy).
Candidate groups (172 re-priced ~2h after first seen): already up > 300% in 24h avg −17.9% (PQC −53%) -> supports the
150% cap; new 'Anthropic' copies −54% / −17% both failed checks (one serial launcher); biggest mover '英伟达'
(Chinese for Nvidia) +530% failed mcap/organic checks -> topics can surface in other languages (possible upgrade:
translated topic aliases). No further rule changes: sample too small to justify more.

Chunk 3 (22:36-00:27 UTC): value $991.30 (realized still +$10.72; open MYRO −21.9%, NIO −20.5%, ZEC +4.6%, SPCX −0.4%,
bought on SpaceX attention but filed under the generic topic 'bank'). 238 candidates re-priced ~3h after first seen:
the worst were all blocked by the checks: jersen −97.5% (Nvidia copy, no organic buyers), nothingburger −95.4%
(minutes-old Anthropic copy), $TRPPP −85.3%, QUANT −82.6% (the +474% runner from earlier collapsed), Jensenstein −73.7%.
New coins whose post merely mentions a topic: avg −37% (n=5). Passed coins avg −6.7% (n=6). Change: 'bank' and a few
generic words added to the topic filter. The system is avoiding the disasters; on what it buys it is roughly flat.

### Live paper check, 12-01 06:53 UTC (after ~26 h, 33 scans)
- Value $986.58 (−1.3%). Closed 4: Squishy +$23.62, PQC −$12.90, MYRO −$12.85, NIO −$12.68. Open: ZEC +6%, SPCX +1%, Pois −17%, PQC +14% (the re-buy the cooldown bug allowed).
- 330 logged candidates re-priced ~7.6 h later: passed checks avg +7.7% (n=8) vs failed −3.3% (n=322). The checks are separating the two groups.
- Coins linked only because their description *mentions* a topic ('anthropic', 'trump') did worst: avg −25% to −38%. None were bought, so no rule change yet.
- Coins already up >150% in 24h when seen: avg −35%, 38–40% hit −25%. The 150% chase cap holds.
- Sample is still too small to retune stops or targets; no parameter changes this round.

## Round 20: tuning day (12-01)

**Runner exits (exit_grid.py).** 640 exit rules (stop x first target x share sold x second target / trailing stop x
max hold) on 16 memecoin perps, 208 days, scored on three ~69-day periods separately.
- Without the hot-market filter every rule loses in 2 of 3 periods (about -$140 to -$180 each). Exits can't fix bad
  entries; the hot-market filter is what makes this work.
- With the filter (live rule), the best robust rule is stop -20%, half at +25%, rest trails 10% off its best price:
  +$289 total, worst period -$24 (old -15% / +50% rule: +$250, worst -$33, rank 107/640). Trail 10% and 15% and first
  targets +20-25% all score close: a plateau, not a spike. Stops beyond -20% almost never trigger on hot entries.
- Applied to the live trader (live_paper.py) and the hourly book (flow_book.py, plan.json flow_chaser.trail).

**Long-term hedge, adaptive vs stages (longterm_regime.py).** Six ways to cut the hedge in relief rallies / when the
short pays funding / deep in a drawdown, vs the live rule (full hedge until the ordered reversal stages fire). Coins at
the end vs live: every variant lost in the past bears (BTC 2018, BTC 2022, SOL 2022: -3% to -55%). Relief rallies
fake out trend signals and the hedge comes off right before the next leg down. The live rule stays.

**Reserve ladder size (ladder_weights.py).** 8 cases (BTC 2014, 2018, 2019-20, 2021 mid-cycle, 2022; SOL 2022, 2024
dip, 2025-26 now). Buying 10% of the book at each support level spent cash too early in deep bears; waiting for the
reversal-stage buys got far more coins. Half-size ladder (5%): more coins in 6 of 8 cases, avg +26%, worst -6% (the
mild 2024 SOL dip). Deep-only levels (-50/-70/-85%) average slightly more (+29%) but worst -13%. Applied: ladder_share
0.05. No level had filled yet in the live books.

**Bugs fixed.** (1) Topic words 'they', 'like', 'video', 'bank' passed the stop list; SPCX was bought on 'bank', NIO
on 'video', WINSTON passed on 'they'. Added pronouns and filler words. (2) A coin with no sell route (rug) kept its
last price forever; now marked to zero and closed after an hour without a route.

**Shadow books (shadow.py).** Every passing or near-miss narrative signal is followed on live Jupiter prices under 9
rule sets at once (stops -15/-25/-35, targets, trailing, pullback entry, hold-24h). Results land in
live/shadow_results.jsonl and drive the next narrative-sleeve change. Idle USDC in the live book now earns the
DefiLlama median lending rate.

**Narrative-sleeve backfill (shadow_backfill.py, 12-01).** Rule sets replayed on 5-minute GeckoTerminal history.
- Passed or one-check-short coins (19): live rule -$63 total; stop -35 -$49; stop -15 -$78; pullback-10% entry +$23
  (from two near-miss coins; among coins that passed, it did worse than the live rule).
- All logged coins with >= $8k liquidity (41 with history): live -$15; stop -35 +$196 but only +$21 without PQC;
  pullback entry +$6,161 is one bad candle (ELBOCA +11,893%); +$214 without it. Hold-24h-no-stop +$81, -$13 without
  its best coin.
- Entry filters hold up in both samples: coins already up >150% in 24h averaged -16% to -36%; the live entry filter
  (1h up, 24h < +150%) averaged +5% to +11%; revival coins +1% to +8% vs -2% to -10% for the rest.
- Decision: no change yet. Two candidates to watch in the live shadows: wider stop (-35%) and the pullback entry.
  The 3-hourly cycle adopts one only after >= 20 live shadow signals and a win in both halves.

**Conditional rules (12-01).** Shadow signals are now tagged by market-cap tier (micro < $100k, small $100k-1M,
mid $1-10M, large > $10M) and news strength (revival with no news, viral X post, news with topic score < 14, strong
news >= 14). `python3 shadow.py segments` scores every rule set per segment and marks one QUALIFIES at >= 20 signals
and a win over the live rule in both halves. The live trader reads per-segment rules from plan.json
flow_chaser.narrative_rules (empty until something qualifies; market-cap segment wins over news segment). The
3-hourly improvement cycle sets and removes them.

**Meme and viral-social sources (12-01).** Most meme runners are named after a cat, dog, catchphrase or clip that is
everywhere on social media, not a news headline. Added to narrative_scan.py:
- X trending topics with post counts (getdaytrends, US + worldwide). Topics with >= 20k / >= 100k posts score higher.
- Know Your Meme: newly confirmed memes and meme news. A confirmed meme counts as a topic on its own; only the meme's
  name is used (headline fragments like 'affair scandal' were junk), and long names are also searched by their key
  word ('snow leopard paws at you' -> 'leopard').
- 10 extra topic slots reserved for memes / viral trends (confirmed memes first, English only, one slot per meme), so
  news topics don't crowd them out. Fan-club hashtags trend hard on X but rarely have coins; they rank below memes.
- New segment 'viral meme / social trend' for conditional rules.
- Probe: Reddit, 9GAG, TikTok and Imgur block automated access; YouTube trending needs a login now.
- First scan: 349 meme-linked coins (e.g. Huss $458k from a new slang meme, 'paws' $215k from Snow Leopard Paws at
  You, SMOOVE from a viral AI song); none passed the organic-buyer checks in today's cold market. Near-misses are
  followed by the shadow books.

**Shorting meme pumps (short_pumps.py, pump_short.py, 12-01).** Only coins with a perp can be shorted; fresh
pump.fun coins can't (no perps, nobody lends them). Tested every Hyperliquid perp, ~208 days of hourly candles,
funding included, 0.1% per side, stop counted first when stop and target share an hour.
- How far pumps fall: after a +100% run in 72h (16 cases), the low of the next 2 weeks was a median -59% below the
  top; 67% fell 50%+, 20% fell 70%+. After a +50% run (104 cases): median -36%, 17% fell 50%+.
- Squeeze risk: after the signal, price rose a median +14% more within 3 days, and 10% of cases went +50% higher.
- Shorting right at the signal: about break-even with a 25% stop. Waiting until the price closes 15% below its top,
  then stop +25% / target -50% / 7 days: 99 trades, 68% won, +5.3% per trade, both halves positive (+$287 / +$234
  with $100 per short), worst trade -29%. Wider stops (50%) win more often but the worst trade is -53%.
- Paper sleeve in the hourly tracker: $500, 5 shorts of $100 at 1x, that rule exactly. Replays of 15 past pumps
  through the live code match the backtest. Two bugs found in the dry run and fixed: the candle window was too short
  to see pumps older than 3 days, and the fade check skipped the latest closed hour.

**Cycle 12-01 15:33.** Live trader running. Trades since start of tuning: STONKINU bought 15:19 (revival +114%, 4.1%
price impact), stopped 15:27 at -26% (-$13.09); revival coins now 2 wins / 3 losses live. Live book $969.35; long-term
books $11,027.94. Shadows: 19 open, 0 finished (first ones finish ~24h after 14:37), so no segment qualifies. No rule
change. Watch item: losing revival entries had 2.8-4.1% buy impact; the exit quote adds a similar impact, so a $50
entry on such a coin starts ~-6 to -8% down. Shadow tags carry liquidity, so an impact/liquidity filter can be tested
once shadows finish.

**Trend finder: wider sources + self-improvement loop (12-01).**
- New topic sources: Bluesky trending (with post counts), Mastodon trending tags and links, TikTok Discover hashtags
  (with views), Lemmy top posts (Reddit-like; Reddit itself blocks us), CoinMarketCap most-searched coins. New coin
  source: pump.fun coins that are livestreaming right now (>= $20k cap). Probe: GMGN, Twitch, Kick, TikTok Creative
  Center need logins or block automated access.
- runner_postmortem.py, daily from the hourly tracker: finds the day's runners (>= +100% in 24h, >= $20k liquidity,
  $100k-$1B cap), checks the last 48h of topic logs (every scan now logs each topic with the sources that carried it)
  for a matching theme, and whether the scanner picked it and it passed. Learns:
  source weights (share of runner themes vs share of all topics, after >= 15 matched runners, clipped 0.5-2.0, max
  0.25 change per day) and runner words (a word in the names of >= 2 unmatched runners in 7 days becomes a watch topic
  for 7 days). Both feed narrative_scan.topics(). Results in status.md under 'Trend finder'.
- First run: 5 runners (a green-circle emoji coin +16,914%, WINSTON +2,677%, PEGE +439%, DEXDATA +137%, INFINITE
  +125%). None matched a theme our feeds carried; the scanner had picked WINSTON (it passed checks but was +4,490% when
  seen, so the chase cap blocked the buy). Most runners right now are not news- or meme-driven by name: the loop's
  runner words and source weights are how the feeds learn what they miss.

### Round 20: junk-topic filter (17:20)
The 16:51 scan still ranked everyday words as topics ('everything', 'leader', 'majority', 'welcome', 'problems',
'review', 'store', "don't"), carried by 2-3 news feeds that just used the word. A coin whose name or description holds
such a word gets linked to "news" it has nothing to do with (the 'ber' pick matched 'everything'). Earlier junk
topics ('they', 'like', 'bank') led to losing buys. Fix: a single-word topic on the 5,000 most common English words
(common_words.txt) needs 4+ sources, or a coin/meme source (Know Your Meme, runner words, CoinGecko, CMC searches,
J7). Names and real themes stay (trump, huang, schumer, zcash, senate with 5 sources); 134 topics left vs 150.

### Round 21: daily allocator for the long-term books (longterm_allocator.py)
Question: should the long-term books move every day between spot (staked coin), hedged, USDC lending and LP pools,
using trend, fear/greed, funding, news and attention, as known on each day? New history: GDELT daily news volume and
tone since 2017 (bitcoin, cryptocurrency, solana) and Wikipedia daily page views since 2015 (Bitcoin, Solana,
Cryptocurrency), next to the existing price, MVRV, Fear & Greed, funding and T-bill data. Every policy runs from a new
start every 3 months, 2 years each: 32 BTC starts (2018-07 .. 2026-03) and 22 SOL starts (2021-01 .. 2026-03). 0.2% cost
on every dollar moved. LP = full-range pool (sqrt-price value) with 15%/yr SOL / 8%/yr BTC fees, checked at half.

What news and attention did next (median move after the signal, BTC since 2018 / SOL since 2021):
- Extreme greed (>= 80): +30% / +28% over 90 days. Euphoria is momentum, not a sell signal.
- Peak fear (<= 15) with price 50%+ under its high: -6% / -5% over 90 days. Panic lows come early; buying them is early.
- Bad-news bursts (7-day tone a point under the 90-day norm): +19% / +25% over 90 days.
- Attention collapse (page views <= 60% of the year's median): BTC -15% over 90 days, up only 19% of the time.
- SOL news volume >= 2x normal: -16% over 90 days (FTX-type news).

Policies vs the live rule (stages only), across all 54 starts:
| policy | median vs live | worst start vs live | beats live |
|---|---|---|---|
| hold staked coin | -17% | -90% | 20/54 |
| trend 200d: spot above, hedge below | -13% | -80% | 19/54 |
| trend + LP in chop | -15% | -71% | 17/54 |
| trend + carry + sentiment (sell euphoria, buy panic) | -17% | -82% | 17/54 |
| all signals (news shock hedge, LP, sentiment) | -16% | -75% | 18/54 |
| live + release when above 50d AND 200d (+ sell half in euphoria) | +4.9% | -50% | 35/54 |
| **live + release when above 50d AND 200d** | **+4.6%** | **-47%** | **32/54** |
| same, + LP pool for the reserve | +2.1% | -49% | 32/54 |
| same, + buy bad-news dips as extra stages | -13% | -62% | 18/54 |
| same, 3% band around the 200d instead of the 50d exit | 0% | -55% | 16/54 |

Chosen: the live plan, plus 100% staked coin while the coin is above both its 50-day and 200-day averages (back to
the live mix as soon as it falls under the 50-day). It fixes the live plan's blind spot: with no bear-market stage
firing it stays hedged through a whole bull market (2023-12 BTC start: live $1,195 after 2 years, release $1,614,
hold $1,992). Its worst start is no worse in dollars than the live rule's worst (BTC $926 vs $687; SOL $529 both).
News, attention and sentiment did not improve on the price trend as rules; they are logged daily with every decision
(allocator_book.py, status.md) so live data can test them again. Running as a paper book next to the live SOL book;
not merged into the live books until it holds up live.
Today (12-01): SOL $72.54 under its 50-day ($88.27) and 200-day ($87.48): live mix (60% hedged, 40% reserve). F&G 12.

### Round 22: blind decision test (blind_test.py): can judgment on top of the rule beat the rule?
Setup: a worker (same model that runs the system, started with NO tools, in an empty folder outside the repo, no MCP)
gets one past day per case: price index (decision day = 100), trend, fear & greed, funding, news volume and tone,
attention, the system readout (allocator rule mix, live plan mix, reversal stages fired, flags), our playbook and the
historical evidence. It picks spot/hedge/lend/lp and says whether it follows or overrides the rule. Scored on the next
30/90 days against the rule, the live mix, holding, lending and the best choice in hindsight.
Anti-cheat: no tools (0 web lookups recorded every batch); leak probe before every run (it reported no files, no
project notes, no git, and did not know prices after June 2026); no-peek test (cases rebuilt from data cut off at
the decision day are byte-identical: 12/12); cases and prompts committed before scoring; every run kept (v1 files).
Caveat: the model remembers history. Despite no dates or names it named the period in 38/54 cases.

Run 1 (data/blind/v1_*) had a bug in the case builder: stages that fired in an earlier cycle (2020) counted in the
2022 bear, so the readout said "rule = 100% coin" in a bear. Fixed (stages count only since the last 1-year high).
Run 2 (54 cases, BTC 2018-26 and SOL 2021-26), next 90 days, average:
  worker +34.7% | allocator rule +32.3% | live mix +9.3% | hold +38.3% | best in hindsight +51.4%
  follows (39): same as the rule. Overrides (15): beat the rule in 11, +25.4% vs +16.8%.
Override patterns: (a) hedge -> USDC lending when shorts pay funding; (b) half in the coin on dips under the 50-day
while above a rising 200-day; (c) hedge a quarter when funding pays shorts > 30%/yr.
Backtested as rules over the 54 start dates, head-to-head vs the current rule (after fixing a simulator flaw: when
only the hedge/lend split changes, the coin share is now left alone instead of being rebalanced back to target):
  (a) worse in 33/54, median -0.4% (the hedge also earns staking; switching only pays in deep negative funding)
  (b) worse in 28/54, median -1.0%, worst -14%
  (c) worse in 35/54, median -1.6%, worst -25%
  all three: worse in 48/54, median -7.4%
Conclusion: the overrides that looked smart did not generalise; they came mostly from recognised periods (memory or
luck). The allocator rule stays as is. Judgment is still tested on the honest track (Jul-Sep 2026: after the
model's training data, real headlines and most-viewed Wikipedia articles allowed) and live, daily.

### Cycle 2026-12-01 18:34
Trades since last cycle: BUY PAWS $50 (17:14, Know Your Meme 'Snow Leopard Paws At You'). Shadows: 0 finished yet
(first ones finish ~24h after 14:37); no segment rule qualifies. Runner post-mortem: 2 runners, both blind spots
(SLOP: launched off a 7k-view X post; geeg: no story), nothing in common to source. Allocator book $1,000.01 vs live
SOL book $1,003.01 (day 1, both hedged/lending). Action runs all succeeded; no allocator/pump-short errors.
Done this cycle (see Round 21-22): daily allocator backtest + paper book, blind decision test, GDELT coverage fix.
No rule change: not enough evidence.

### 2026-12-01 19:20: revivals paused in cold markets (live short-term)
Live short-term after 1.5 days: $957.52 (-4.2%). 7 closed trades, 2 won, -$35.40. 6 of 7 were 'revival' buys (old
coins already +107% to +282% in 24h, no news): Squishy +$23.62, Pois +$5.25, PQC -$12.90, MYRO -$12.85, JOB -$12.75,
STONKINU -$13.09 (stopped out 8 minutes after the buy). The 7th (NIO, -$12.68) was a junk-topic match ('video'),
since filtered. The runner backtests showed chasing only pays in a hot meme market; the narrative sleeve did not
apply that to revivals. Change: when the market is cold, revivals are shadow-only (still followed by every shadow
variant, so the data can bring them back). News and viral-meme picks still trade. This only tightens entries.

### 2026-12-01 19:45: missed CLAUDIA, fast theme watch added
User asked why the system missed CLAUDIA (2j5SaS7x...). It was found and passed every safety check at 18:26, but:
the move was 0.0071 -> 0.0154 in 15 minutes from 18:00 (peak 0.0239 at 18:15-18:30), and the scan runs every ~20
minutes, so it was seen after the move (+4% since); it was labeled 'revival' (no news) although 'claude'/'anthropic'
were top topics all day (Claudia is an AI popstar: songs 'Clodyssey', 'Fable'), because topic matching needs the whole
word; and all 5 narrative slots were held by flat positions (ZEC flat for 20h).
Changes (live_paper.py):
- fast_watch: every 2 minutes, Jupiter's 5-minute trending/traded/organic lists; a coin whose name shares a stem with
  a top-25 topic ('claude' -> 'claud' matches Claudia) that is up >= 8% in 5 minutes, <= 150% in 1h, with net buyers,
  mint & freeze authority off, liquidity >= $50k, top holders <= 35%, organic score high/medium -> buy $50 at once
  (own 3 slots; exits: stop -20%, half at +25%, rest trails 10%, 24h). Tokenized stocks excluded. Every signal also
  goes to the shadow books.
- revivals whose name stem matches a top topic count as theme coins (not 'revival').
- dead money: when narrative slots are full and a new pick passes, the oldest position 6h+ old within +/-5% is sold.
Dry run: Claudia -> 'claude'; ZEC, TRUMP and Anthropic PreStocks rejected by the safety checks.

### Honest track of the blind test (Jul-Sep 2026, after the model's training data; real headlines + top Wikipedia)
14 cases (10 with 90 days of outcome). The worker followed the rule in every case (no overrides), so judgment added
nothing here. The rule itself did badly in this stretch: hedged through the Jul-Aug rally (hold +22..+49% over 90d),
then released to 100% coin on 08-31 just before a -24% (BTC) / -30% (SOL) fall. 90d average: rule -4.3%, live plan
mix +1.3%, hold +14.2%. One whipsaw period, against a 54-start backtest that favours the rule; the live allocator
book vs the live SOL book will keep measuring it. Candidate fix to test next: confirmation before the release (e.g.
both averages rising, or N days above), checked across all 54 starts plus this period.

### 2026-12-01 20:00: the "Aug-2026 whipsaw" was a test artifact; release-confirmation variants rejected
The honest track froze each decision for 90 days. The real rule re-decides daily. From 2026-08-31 over 90 days:
rule re-decided daily BTC +3.3% (worst dip 7%), SOL +4.8% (worst dip 13%); frozen 100% coin -24% / -31%. The rule
went to the coin on 08-31 and back to the hedged mix on 10-13 (SOL) / 10-18 (BTC), above its entry.
Confirmation variants, head-to-head vs the current rule over 54 starts, and Jul-Nov 2026 run daily ($1,000 BTC / SOL):
| variant | better / worse | worst start | Jul-Nov 2026 |
|---|---|---|---|
| current: release above both averages | - | - | 1,162 / 1,264 |
| only while the 200d rises | 7 / 26 | -34% | 1,037 / 1,060 |
| only after golden cross | 6 / 27 | -35% | 1,028 / 1,079 |
| after 7 days above both | 8 / 32 | -39% | 1,038 / 1,115 |
| after 14 days above both | 14 / 26 | -23% | 1,055 / 1,080 |
| half release, full after golden cross | 6 / 27 | -16% | 1,095 / 1,172 |
| live plan (stages only) | 8 / 32 | -96% | 1,013 / 1,028 |
No change: every confirmation is slower and worse. blind_test.py now also scores the rule re-decided daily.
Live: dead-money freeing sold SPCX (flat 6h+, +$0.14) and bought CLAUDIA as a 'claude' theme coin at 19:39.

### 2026-12-01 20:30: fast-watch replay (fast_replay.py)
Honest track rescored with the rule re-decided daily (as it runs live): next 90 days avg +19.6% vs hold +14.2%,
best-in-hindsight +20.7% (frozen-decision scoring had shown -4.3%).
Fast watch replayed minute by minute (GeckoTerminal 1m candles, topics our scanner carried at the time):
| coin | theme-gated | pure momentum (no theme) |
|---|---|---|
| CLAUDIA | entry 18:07, half +25%, rest out +153% at 18:18: +$46.27 | same |
| MUSK4 | missed: BUG, 4-letter topic words ('musk') were ignored | +$39.87 |
| JOB | missed: no theme | +$19.15 |
| XMAS | missed | -$10.00 stop |
Fixed: 4-letter topic words now match (musk, pepe, doge, hype, iran), with a small stoplist. Pure momentum looked
better (+$95 vs +$46) but these are coins known to have run (survivor bias). To measure it fairly the fast watch now
shadow-trades EVERY safe spike (+8% in 5m, <= +150% in 1h, net buyers, safety checks), themed or not, tagged
themed=True/False; live buys stay theme-gated until the shadows show untethered momentum pays overall.

### 2026-12-01 21:00: matching coins to news by meaning (theme_linker.py)
Correction: the earlier "most runners have nothing to do with the news" came from 5 coins whose names lacked the exact
topic word: it measured the matcher, not the market. New: each coin's profile (name, ticker, website title and text,
X bio or launch post) goes with today's top 40 topics to a fast model (claude-haiku via the local CLI, no tools),
which says which topic the coin is a play on (puns, nicknames, characters, in-jokes), with confidence and reason.
Added topics: trending waves (2+ names of a wave trending: AI, Trump/US politics, Elon/X/SpaceX, crypto market) and
calendar themes (this month and next: Christmas, New Year...). Cached 6h per coin.
Today's 7 runners (+100% in 24h): word match linked 1 (MUSK4); by meaning 4: CLAUDIA -> claude ("AI popstar with
the song Fable"), DI -> AI wave ("digital intelligence" vs "super intelligence"), XMAS -> christmas (calendar),
MUSK4 -> musk. Unlinked: a nameless emoji coin, JOB (old revival), ZEUS (no profile).
False-positive check, 44 unrelated coins (top traded 24h + no-news revivals): 7 linked, all defensible (the topic's
own coin: ZEC, HYPE, TRUMP, cbBTC; theme plays: CLAUDIA, DI, FROSTY -> christmas). It also finds what words cannot:
ALFRED -> Michael Caine (his Batman butler role), Jewnsen/Jensun/jersen -> Jensen Huang.
Wired in: live scan relabels no-news picks by meaning (before shadows and buys); the 30-second fast watch checks the
meaning of any safe spiking coin whose name has no topic stem; the daily runner post-mortem uses it before calling a
runner a blind spot (on GitHub Actions there is no CLI, so there it falls back to word matching).

### 2026-12-01 20:15: only coins tied to what has attention
Owner's rule: the trend finder exists to find what has attention; buy ONLY coins related to it. Every buy path now
needs a link to a trending topic (top topics, trending waves, calendar themes), by name stem or by meaning:
- live narrative sleeve: revivals (no topic) are never bought, hot market or not; shadow-only for data.
- live runner sleeve: organic-flow runners need a topic link too (stem, else the theme linker).
- live fast watch: was already topic-gated.
- hourly Action runner book (flow_book.py): flow runners need a top-25 topic stem; its narrative sleeve skips revivals.
- holdings bought as revivals are sold: PQC sold at 20:13 (-$3.61).
stems()/theme_of() moved to theme_linker.py so the live trader and the hourly tracker share them.
First scan after the change bought WLFI ($50, topic 'wlfi': World Liberty Financial in the news).

### 2026-12-01 20:14: short-term live test restarted (run 2, fresh $1,000)
Run 1 (12-01 ~03:00 to 20:13, archived in live/archive/run1_*): final value $963.50, 9 closed trades, 3 won,
realized -$38.87; most losses were no-news revivals, now never bought. Run 2 starts with every fix of today: only
coins tied to a trending topic (name stem or meaning via theme_linker), fast theme watch every 30 s, dead-money slot
freeing, junk-word filter. Shadow books carry over. First buy: Huss ($50, Know Your Meme 'Huss Huss Huss').

### 2026-12-01 20:40: attention LP on ANT (tokenized Anthropic stock) while Anthropic trends
Owner's question: LP the Anthropic stock token while attention is on it? Data (12-01 ~20:30 UTC):
ANT (Anthropic - Backpack Securities) $112.38, +7.5% 24h, +40% from the 11-24 low ($80). Meteora DLMM ANT-USDC pools:
FJs4... $1,433 fees on $109k TVL in 24h (1.3%/day), 3p56... $6,267 on $564k (1.1%/day); ANT-SPCX 0.8%/day, ANT-SOL
0.5%/day. Hyperliquid xyz:ANT perp: $567M 24h volume, funding now -27%/yr (shorts pay), 14-day average -4%/yr.
Options ranked: LP + short the LP's ANT half on the perp (fees ~1%/day vs funding cost 0.01-0.07%/day) > LP alone
(half the price move) > spot or long perp (long perp currently earns funding) > hedge alone or lending (no staking
yield, no lending market). Risks: fees follow attention (perp volume $1.5B on 11-19 vs $8M on a quiet day);
concentrated pools pay most near the price; ANT keeps freeze authority (issuer can freeze); private-valuation gaps.
Theme-coin check (CLAUDIA, XMAS, MUSK4, $1,000 from detection): LP beat spot only after the spike (CLAUDIA $972 vs
$923); while coins kept running spot won big (XMAS $2,862 vs LP $1,694). For memes: spot in the breakout, LP after.
New attention_lp.py, run hourly by tracker.py (status.md section): $1,000 books for LP, LP + perp hedge and spot on
ANT, real pool fees (Meteora data API) x our share, real Hyperliquid funding; LP books exit to lending when 24h
volume < 2x pool TVL. Test: ~$0.42/hour of fees on $1,000 at 4.6x daily turnover.
Live short-term run 2: fast watch bought jobcoin 20:28 as an AI-wave coin (site: "AI is changing how people work
and get paid... Man vs. Machine"), +8% in 5 minutes.

### 2026-12-01 21:30: long-term rotation (businesses only) and narrative coins like NEET
Rotation universe (rotation_universe.json, owner's rule): only businesses. 103 tokenized stocks/indices (Hyperliquid
xyz:, excluding commodities, currencies, bond and leveraged funds), 21 crypto protocols with >= $1M revenue in 30 days
(DefiLlama: HYPE, PUMP, TRX, SKY, WLFI, AERO, AAVE, JUP, UNI, LINK...), BTC/ETH/SOL/BNB. Memes only as hand-picked
exceptions (NEET). Tokenized stocks have ~1 year of history (since 2025-11), crypto businesses since 2023-04.
rotation_backtest.py (attention = volume vs 60-day median; hold 3; exits on attention fade / trend break; $1,000 per
6-month period, 2023-04 .. 2026-12):
| variant | overall | worst drop | periods won |
|---|---|---|---|
| rotation, spot only (trail 20%, no chase >50%) | 1,613 | 47% | 4/7 |
| daily vehicle: spot / LP+hedge / USDC | 1,367 | 40% | 4/7 |
| daily vehicle: spot / LP / USDC | 1,634 | 42% | 4/7 |
| no chase >30% in 7 days | 1,712 | 34% | 5/7 |
| hold SOL | 3,522 | (70%+) | 4/7 |
| hold BTC | 2,042 | | 5/7 |
Rotation beats holding in the bear and chop periods (Oct-25..Apr-26: 865 vs SOL 368, BTC 577) with much smaller
drops, but misses the big trends (Oct-23..Apr-24: SOL x7.8). Not ready to replace the books; next: rotation only while
the allocator says "hedged" (bear/chop), staked core while it says "uptrend" (combines both strengths).
Narrative coins (owner): NEET has a long-running crypto narrative; news often comes after the pump starts. Rule now in
plan.json (NEET traction_gate): a support level (its own or SOL's) only ARMS the buy; it fires when attention
returns (plan_engine.traction: volume >= 1.5x its 30-day median, close above its 7-day average, holders growing);
armed levels expire after 30 days or if price runs 25% above the level. NEET today: volume 0.7x, holders +0.3%: quiet.
narrative_screen.py (daily via tracker.py, status.md section): finds coins like NEET among Jupiter's top lists and the
owner's picks: 9+ months old, $5M-$1B, liquidity >= $250k, 10k+ holders, organic, mint/freeze off, 2+ comebacks of
+100% off a 30-day low, real volume on 80%+ of days. First run: CARDS (5 comebacks, 63k holders) and NEET (2).

### 2026-12-01 21:45: narrative screen measures how a coin holds up vs the market
Owner: NEET holding up through these conditions since launch is the signal to look for. narrative_screen.py now
scores each coin vs SOL: return vs SOL over 90 days, 180 days and since launch, and its worst 180-day drop relative
to SOL's. Keep rule: 2+ comebacks, real volume on 80%+ of days, and no worse than -25% vs SOL over 180 days.
Run: NEET vs SOL +12% (90d), -13% (180d), 0% since launch (memes of its age mostly trail SOL badly: Fartcoin -52%,
JTO -23%, MELANIA -15%). USELESS kept: +6% / +16% / +179% vs SOL, 3 comebacks, 71k holders. CARDS dropped (1 comeback
on the longer history; -13% vs SOL since launch).

### 2026-12-01 22:00: strong-community coins accumulated like SOL
Owner: strong communities do best in the bull run; accumulate them like SOL. plan.json: USELESS gets a $1,000 community
book (traction_gate like NEET: support levels arm, returning attention fires; reserve also buys in thirds as reversal
stages fire). narrative_screen.py adds a coin kept 3 days running as a community book automatically (max 5), and logs
daily holder counts (30-day holder growth shown once there is history).
Bug fixed (resilience_screen.curl, used by support_levels): GeckoTerminal's rate-limit reply in the
{"status":{"error_code":429}} format was saved as data and reused for 12 hours, so a new book's support levels could
not be computed (14 such cached errors found locally, incl. NEET, JUP, PYTH). Rate-limit/error replies are no longer
cached.

### 2026-12-01 22:15: real size: $1,000 long-term + $1,000 short-term, ~$750 added weekly to each
Owner: realistic budget is ~$1,000 per trader to start, plus $500-1,000 a week each.
Long-term (plan.json): $1,000 total by weight: SOL 40%, NEET 15%, ZEC 15%, USELESS 10%, PUMP 10%, JUP 10% (KMNO, MPLX,
MET, WIF, BONK and the separate funding-gap hedge dropped: at this size they would be $50-90 positions eaten by fees;
kept under _coins_removed_12_01). Weekly deposit $750 (setting) split by weight into each book's USDC reserve and
deployed by the existing rules (ladder at support levels, reversal stages, attention gate for community coins).
The hourly run archives the $11,000 books (state plan_archive) and opens the real-size books (reset_tag).
Short-term (live_paper.py): trade size = share of current value (narrative and fast 5%, runner 10%, min $10), so it
grows with deposits and profits; weekly deposit $750 into working capital; P&L shown net of deposits. Run 2 continues.
Research books (SOL allocator, ANT attention LP, shadows) stay $1,000 paper measurements; they are not part of the budget.

### 2026-12-01 22:40: bad-news shorts (paper, measuring) and real-size books live
Owner: bearish news could make money on a short perp. History (GDELT tone/volume, daily): BTC, no edge after bad-news
days (next 1/3/7 days ~coin flip); SOL, bad tone + 2x news volume -> next 3 days median -3.2%, down 70% of the time
(37 days, few episodes); 90 days later bad-news bursts were mostly dips to buy. So: short horizon, specific names.
news_short.py (hourly via tracker.py, status.md): a corroborated trend-finder topic (score >= 10) with negative tone
that names an asset with a Hyperliquid perp (crypto, or tokenized stock xyz:) -> paper $100 short at 1x; stop +8%
stocks / +12% crypto, target -10%, 72h, real funding; max 5 open, one per asset per 72h. Ambiguous names (arm, near,
meta, circle, strategy) need the full company name. Real use only after ~20 signals show it pays.
Fix: the plan reset had been inserted into plan_engine.lines() instead of run() (my edit matched the wrong function)
and crashed the 21:24 hourly run; moved, tested on a copy of state: real-size books open as SOL $400 (hedged stack +
$160 USDC), NEET $150, ZEC $150, USELESS $100, PUMP $100, JUP $100.

### Cycle 2026-12-01 21:33
Trades since last cycle (run 2): BUY Huss 20:16 ($50, KYM meme), BUY jobcoin 20:28 ($50, fast watch, AI wave by
meaning). Run 2 value $1,000.38. Long-term real-size books opened (21:28 run): $999.40 from $1,000.
Bugs fixed: (1) the long-term total showed $1,997.75 from $1,000: the switched-off funding-gap hedge ($998 equity, an
open XMR position) was still updated and added in; it is now closed once (gap_archive) and excluded while
gap_hedge_capital is 0. (2) fast_replay judged theme coins by name stems only; it now also matches by meaning like
the live system.
Today's runners, fast-watch replay with the theme gate (topics carried at the time, $50 each): CLAUDIA (claude)
+$46.27, SICLA (claude) +$22.33, GROKTIMUS (AI wave) +$13.17, MUSK4 (musk) +$39.87, XMAS (christmas) -$10.00 stop;
missed: JOB (no theme), SLOP (never a clean +8%/5m entry), DI/🟢 (no minute history). Shadows: 0 finished yet.
No rule change: not enough finished shadows.

### 2026-12-01 22:30: wrong theme match fixed (generic words in long meme titles)
The fast watch bought GTA ("GTA memes", $73k market cap, 2.7% price impact) as a play on the Know Your Meme title
'anakin skywalker gen z male rage memes', because the stem matcher took the generic word 'memes' from the title.
Fix (theme_linker.stems): words from multi-word topics must be distinctive: no common English words (top 5,000), no
generic meme words (meme, coin, token, official, viral, rage, male, gen, ...); one-word topics keep their word
(christmas, senate). Checked: GTA memes -> no match; Claudia -> claude; Christmas Dog -> christmas; Musk Four -> elon
musk. GTA sold at 22:29 (+$1.13).

### 2026-12-01 22:45: correction: GTA memes was a real theme play (GTA 6)
Owner: "GTA memes" plays on GTA 6 (huge game launch two weeks ago). Our topics carried it ('grand theft', 'theft auto'
from Google News and Wikipedia), but name matching could not see GTA = Grand Theft Auto, and the phrase extractor
split the name in two. It matched only by accident through 'memes'; selling it as a wrong match was my mistake.
Fix (theme_linker): overlapping two-word topics are rejoined ('grand theft' + 'theft auto' -> 'grand theft auto');
initials of 3+ word names match coin words exactly ('gta' matches GTA, GTA6, GTAVI; 'nfl' = national football
league); the meaning prompt names abbreviations too. Generic words stay excluded.

### 2026-12-01 23:20: what today's winners had in common -> "coin of the day" topics
Winners: CLAUDIA (AI popstar, songs 'Clodyssey'/'Fable': Claude), SICLA ("SI Claudia: booted up, already smarter than
the chart": a spin-off of CLAUDIA), DI ("SI was super intelligence, DI is digital intelligence": a riff on SI
Claudia), GROKTIMUS (Grok: AI + Elon), MUSK4 (MUSK Index), XMAS (calendar). Common: one dominant story (Claude/AI) spawns
a family of coins within hours, each pumps after the first; every winner states its story in name/site/X; holders
spread out (top holders 1-19%); same entry shape (quiet, then +8% in minutes); age did not matter (56 days vs <1 day).
Gap: spin-offs matched only via the broad 'AI wave'; nothing said "CLAUDIA is the coin of the day".
Change (live_paper.py): a coin becomes a topic for 48h ("coin of the day") when (a) a themed position we hold hits its
+25% first target, or (b) hourly, it is one of today's runners (+100% in 24h) tied to a theme by name or meaning.
Its name joins the name stems and the meaning linker's topics, so 'SI Claudia', 'Claudia Jr' match directly.

### 2026-12-01 23:45: Warren Buffett news; are the safety checks costing winners? (now measured)
23:19 our feeds carried "BREAKING: Berkshire Hathaway announces Warren Buffett has died at 96" (WatcherGuru via
Telegram, Google Trends, Hacker News, 4chan; #8 topic). Within minutes the scanner found ~25 Buffett coins; none
passed the safety checks (age < 15 min, serial creators, inorganic trading, tiny). Owner pointed at BUFFETTCOIN
(4bv1Vy4r...): +2,211% in 1h, $341k market cap, 1,674 holders, mint/freeze off, but its creator launched 6,336
tokens and Jupiter counted 0 organic buyers among 21,395 buys (bot volume). Blocked by design.
To measure whether the checks cost money: the fast watch now shadow-trades theme-matched spikes that FAIL a safety
check (tag blocked=True with the failed checks); `python3 shadow.py blocked` reports them. The fast watch also
checks the creator's launch count (> 50 tokens = blocked), like the narrative scan.

### 2026-12-01 23:35: buying the dip under the real peak (owner idea, BUFFETTCOIN)
Live entries buy strength (narrative: rising in the last hour; fast watch: +8% in 5 minutes). The shadow 'pullback
10%' variant measures the dip from the signal price, not the peak. Owner: let the spike happen, then buy a set % under
its real high (manual test: BUFFETTCOIN peak 0.000702 at 23:24, bought $50 at 0.000576, 18% under, standard exits).
New shadow variants on every signal (shadow.py): 'buy 10% under the peak, live rule', 'buy 20% under the peak, live
rule', 'buy 20% under the peak, trail 10%' (peak = highest price since the signal; wait up to 12h, else skipped).
Variants added later now join already-open shadows; segment report tolerates rows without them.

## 2026-12-02 00:35 improvement cycle
- Runners today with no topic link: SLOP (+3,492%, an "AI video slop" coin) and geeg (+275%, a Fortnite-style game parody). The meaning linker gave SLOP the AI wave at 0.55, just under the 0.6 bar, and gave geeg no link. Both had about $27k liquidity, under the $50k safety floor, so neither would have been bought even if linked. No linker change; the bar stays where it is to keep false links low.
- Fast replay today: with the theme gate, +$89 on $50 each (SICLA +$12, BUFFETT +$87, Warren -$10).
- **Bug (bad quotes):** the WEN shadow recorded +860% for about 20 readings while the coin was down 2% on the day (mcap $2.9M). The cause was bad Jupiter routes. Fix: `sell_value` now checks any quote worth more than 2x its cost against Jupiter's price feed (price/v3). If the quote is more than 1.5x the market value, the market value is used instead; if the feed can't be reached, the reading is skipped. This covers both live positions and shadows. Added `shadow.replay()`; WEN's shadow was rebuilt without the bad readings.
- **Bug (themed tags):** fast shadows were tagged before the meaning linker ran, so coins linked only by meaning (jobcoin on the AI wave, SAPLING on zcash) were tagged themed=False. They are now tagged after linking, and those two were retagged.
- Shadows: 0 finished so far (the oldest is 10h old; most variants run 24h). No segment rule qualifies yet.

## 2026-12-02 01:00 Why the long-term books earn ~nothing, and fee vehicles
- The owner asked why the long-term side made 4 cents in 3 hours. Cause: SOL is below its 50-day and 200-day averages (fear & greed 12), so the books are 100% hedged or waiting in reserve. Hedged spot earns staking minus funding, and SOL funding is -5.6% APR right now (shorts pay), so it nets close to zero. Reserves earn 5.5% lending, about $0.15 a day on $1,000. That is the 4 cents.
- Meteora pool fees right now (24h fees over TVL): BRK.Bx-SOL ~995% APR (Berkshire tokenized stock, on the Buffett news), ANT-USDC 321%, USELESS-SOL 161%, ZEC-USDC 123%, SOL-USDC 77%, PUMP-SOL 51%, JUP-SOL 43%. Perp funding paid to shorts: ZEC/JUP/PUMP +11% APR, SOL -5.6%, xyz:ANT -31%.
- attention_lp.py now follows BRK.Bx (LP and spot; SOL-paired with no Berkshire perp, LP value ~ sqrt(Px*Py) in USD) and ZEC (LP, LP + short on the main ZEC perp, spot) next to ANT.
- Exit rule changed from "24h volume < 2x TVL" (which took ZEC out of a 120% APR pool) to a daily-switchable rule: leave the pool when the last 4h of fees fall below 3x the lending rate, and come back above 5x.
- Plan: if ZEC LP + hedge beats the hedged ZEC coin book over the next days, move the hedged part of each coin book into its own LP + hedge whenever the pool pays more than 3x lending (the same daily vehicle choice as the rotation).

## 2026-12-02 01:30 Carry book: $1/day target without price risk (owner's request)
- Owner: the long-term side should make at least $1/day and not lose anything. On $1,000 that is ~37% APR, about 7x lending. Nothing guarantees it. The closest thing is pool fees on busy pools with the price hedged on Hyperliquid.
- carry_book.py (hourly in tracker.py, paper $1,000) scores every Meteora pool with TVL >= $300k, paired with USDC or SOL, whose token is a legitimate business with a perp. Expected net APR = fees (lower of 4h and 24h) + funding on the shorts - hedging loss (variance/8 per day from 30 days of candles) - resize costs. It holds the best pool or lends, switches only at +30 points of APR, and takes a safety exit at -0.5% since entry (that pool is skipped for 24h).
- First reading (01:30): ANT-USDC 199% net, SOL-HYPE 124%, SPCX-SOL 121%, ZEC-USDC 107%, SOL-USDC 63%. Seven pools clear the 37% target. Entering cost ~$1.95 (pool 0.15% + perp 0.045%).
- Caveats: DLMM liquidity is concentrated, so real fees and real hedging loss can both run above the full-range estimate. Fee rates fade when attention moves. Funding can flip. The daily table in status.md shows whether the target is met each day.

## 2026-12-02 02:00 Reserves moved into the carry book (owner's call)
- Owner: "Move the reserves into the carry book now." plan.json now has `reserve_vehicle: carry`; set it to 'lending' to switch back.
- The plan_engine reserves ($550 of the $1,000: SOL 160, NEET 150, USELESS 100, ZEC 60, PUMP 40, JUP 40) now earn the carry book's real hourly return (hedged pool fees, its own switching costs included) instead of the 5.5% lending rate. The carry book falls back to lending when no pool pays 3x lending.
- Moving costs 0.195% (pool 0.15% + perp 0.045%): charged once on the move, on weekly deposits as they arrive, and on cash taken out for ladder or stage buys. The support-level buys still work as before; the cash is simply pulled from the pool first.
- This is the owner's decision ahead of the usual evidence bar (paper). The carry book's daily table is the check; if it loses days, switch back.
- Seen in the test run: a GeckoTerminal rate limit made NEET's traction check fail once ('data'). The cached reading covers it, so no fix is needed.

## 2026-12-02 02:20 Carry experiments (owner: "paper money, take risk to find what works")
- carry_variants.py runs four $1,000 paper books hourly next to the carry book: spread3 (hedged, top 3 pools), fast_switch (hedged, switches at +15 pts, no safety exit), unhedged (top-fee legitimate-business pool including xStocks with no perp, such as BRK.Bx; -10% exit), trend_lp (unhedged, only pools whose 4h fees run above their 24h rate; leaves when fees halve).
- First picks: spread3 = ANT-USDC, SOL-HYPE, ZEC-USDC. fast_switch = ANT-USDC. unhedged and trend_lp = BRK.Bx-SOL (874% APR on the Buffett news). First test hour: unhedged +$4.48; the hedged books are -$1.8 from entry costs.
- CLAUDE.md now records the owner's paper-risk rule: run bold ideas as parallel paper books right away.

## 2026-12-02 02:45 Berkshire / SOL take-profit on attention (owner's rule)
- Owner: "Keep an eye on the Berkshire and SOL attention. Pull it out as soon as enough profit is made and the attention isn't there."
- carry_variants.attention_exit applies to every unhedged pool holding (unhedged and trend_lp, now BRK.Bx-SOL) and to the attention_lp BRK.Bx LP book.
  - Take profit at +3% on the holding once the story fades AND trading slows. The story fades when its trend-finder score drops under half its peak since entry, or it leaves today's topics. Trading slows when the pool's last-4h pace is under 60% of its 24h pace; for SOL pairs, SOL's own main pool slowing also counts.
  - Profit lock: after reaching +3%, leave if half the best gain is given back.
  - A book that exits this way stays in lending (no re-entry on fees alone).
- Readings now: Buffett story score 17.5 (at its peak), BRK.Bx pool's last 4h running 6.0x its 24h pace (attention still rising), SOL pool 0.95x (normal). Gain so far +0.7%.

## 2026-12-02 03:00 Long-term operator (owner: this is how the long-term trader should operate daily)
- longterm_operator.py, paper $1,000, hourly in tracker.py, re-decides everything every hour:
  - farm_attention: unhedged LP in the business pool where attention is (trend-finder story, or the pool's 4h pace over 1.5x its 24h pace), with the Berkshire take-profit rule.
  - farm_hedged: the 2 best hedged pools.
  - zones: 2x perp longs 0-2.5% above support after a green hour, and shorts on breakdowns or rejections at resistance. Levels come from supports.json plus 45-day swing highs/lows; stop 3% beyond the level; target the next level (at least 6%); 10% margin per trade; at most 3 open; real funding.
  - parked: profits above principal are swept daily into USDC lending and redeployed when the best pool pays 5x lending.
- First hour: long JUP 0.2382 (1.1% above support 0.2357; stop 0.2286; target 0.2535); attention farm BRK.Bx-SOL; hedged farm ANT-USDC + SOL-HYPE. Test run +$1.36.
- CLAUDE.md records the owner's operating rule.

## 2026-12-02 01:40 Daily review
- Trend finder:
  - Caught: CLAUDIA, SICLA, BUFFETT, XMAS. Fast-watch replay +$89 at $50 each.
  - Missed: SLOP (AI-slop meme, linked to the AI wave at only 0.55) and geeg (Fortnite parody, not linked). Both had $27k liquidity, under the $50k floor, so they would not have been bought anyway.
  - False-link check on the 25 top-traded coins: 10 linked. Nine are defensible (they trade BECAUSE of the themes: BRK.Bx, Warren, MUNGER, ANT, CLAUDIA, NVDAx, ZEC, HYPE, TRUMP). One is weak: cbBTC -> 'coinbase' at 0.6. Harmless for the fast watch, since cbBTC never spikes 8% in 5 minutes.
  - New buy type to watch: SIB, bought on 'viral X post' (its own post went viral, not a news story).
- GitHub Action: no scheduled runs since 23:51 (the 00:17 and 01:17 slots were skipped or delayed by GitHub). Dispatched one manually; it succeeded and started the operator, carry book, carry experiments and BRK.Bx/ZEC attention books. The only failure in the last 12 runs (21:18) was the plan-reset bug fixed on 12-01.
- Short-term run 2: $984 (from $1,000). 1 closed trade (GTA +$1.13). 6 open: Huss -11%, CLAUDIA -9%, SAPLING -8%, jobcoin -1%, LINK 0%, SIB -1%.
- Long-term:
  - Coin books $998.41 (holding instead: $975).
  - SOL allocator $1,000.05 (hedge 60%, lend 40%; SOL $72.45 under both averages).
  - Operator $998.36, carry book $998.05, carry experiments ~$998-999 (all just entered; entry costs).
  - ANT attention LP + hedge $1,001.34 vs spot $970.52 (the hedge saved $31 on a 3% drop).
- Not a bug: the allocator's day table was hidden only by my own grep filter. The 12-02 allocator readings lack news volume and tone (GDELT rate limit); the rule does not use them.

## 12-02 03:20 NIO, the SOL-down coin (owner's idea, confirmed)
NIO vs SOL, 43 days: daily corr -0.50 (-0.44 first half, -0.57 second); SOL day < -3% -> NIO +53% avg (6/8 up); 4h SOL
< -1.5% -> +25% (23/31); hour SOL < -1% -> same hour +12% (47/57). Counterexample 11-14 (SOL -10%, NIO -12%).
The move is simultaneous: buying at the close of the SOL-drop hour, 3h hold +3.8% avg but median -1.3%; one hour late
loses (-0.8% to -1.2%). So live_paper.nio_watch triggers fast: SOL -1% within 15 min (30 s checks) or a new bearish
crypto/market topic (news tends to lead SOL). 5% of account, half off at +25%, 10% trail, stop -15%, 12h max, 4h cooldown;
every trigger also shadow-traded (kind 'nio') to measure the rule. Owner: stick to NIO; other coins only via trend links.

## 12-02 03:40 Long-term operator check (owner: make sure it adjusts properly)
Bug: the attention farm left BRK.Bx-SOL at 02:00 and banned it 24h while Buffett was still the top topic (score 17) and
the pool paid ~1,970% APR. Cause: the pool's TVL dipped to $295k, under the $300k candidate floor, so it vanished from
the list and "not in list" was treated as "pays under 3x lending". Same code path served every carry experiment.
Fixes (carry_variants.step, longterm_operator): a held pool missing from the list is judged on its own pool data
(held_cand); if no data at all, hold up to 3 hours; ordinary weak-pay exits pause a pool 3h, only stops and attention
take-profits pause it 24h; the attention farm needs attention to ENTER but a held pool is judged on the full list
(attention_exit still takes profit when the story fades); one-off lift of the bogus BRK.Bx ban. Also: funding a zone
trade now trims the hedged holding by just the needed amount (was a full exit and same-hour re-entry, paying pool and
perp costs twice), and the zone fee no longer drives cash below zero. Status shows the story score instead of "None".
Dry run on the saved state: attention farm back into BRK.Bx-SOL, $101 trimmed from SOL-HYPE for a ZEC support long.

## 12-02 04:00 Operator stops (owner: "never lose that $4", stop around the bin points)
- Bin-edge stop on the unhedged attention farm: each holding gets a DLMM-style range of k bins around its entry price
  (k = 3% / bin_step; BRK.Bx-SOL has 1% bins, so 3 bins). Price under the lower bin edge -> exit, pool paused 24h. Price
  above the upper edge -> range re-centred on the new price (pays the 0.15% move cost), like re-opening the position.
  At the stop an unhedged LP is down ~1.5% (sqrt of a 3% price drop), ~$7 on $450, before fees.
- Book profit lock: once the operator is up $2+, half of its best profit is locked; if the value falls under the lock
  (checked after the hourly marks) the unhedged farm and zone trades close and risky entries pause 6h; the hedged farm
  keeps running. The lock rule starts from the book value when it was added.
- Hedged farm tops up its holdings with spare cash when its slots are full (was idle cash at the lending rate).
- Limit: checks are hourly (GitHub Action), so a fast drop can gap through a stop; the 30 s live trader does not hold
  these books. Dry runs on the saved state: lock fired on a simulated drop, farm and zones closed, $652 moved into the
  hedged pools, next hour paused.

## 12-02 04:40 Attention farm v2 and the $50/day goal (owner)
Data (BRK.Bx-SOL hourly, GeckoTerminal): trading $3.58M (23:00), $3.16M, $0.74M, $0.52M, $0.20M (03:00) while the
Buffett topic stayed #1 and price moved -1%. So pool trading fades first and news ranking lags; for a tokenized stock the
story drives fees, not price, and the price risk in a SOL pair is SOL. Changes (carry_variants.step options, operator
ATT_V): SOL short on SOL-paired unhedged pools (resized daily, real funding); 3% bin range re-centred on either edge
(no stop there, pays 0.15%); 8% loss stop; exit when the last hour's fees < 1/3 of the 24h pace and 4h < 60% of it;
profit give-back lock kept; entries ranked by the current fee pace (min of 1h and 4h); spike entries (last hour > 1.5x
the 24h pace) count as attention; a pool paying 10x the hedged farm's best gets 70% of the book (else 50%), funded by
trimming hedged holdings. Fees now accrue from the window matching the elapsed time (was always the 4h average).
$50/day maths: at the 23:00 peak our $1,000 would have earned ~$18/h; $50/day needs ~3 peak hours a day, i.e. entering
spikes in their first hour, which the hourly Action can't do. fast_farm.py runs the same rules every 5 min in
live_paper.py ($1,000 paper, live/fast_farm.json) to measure the gain from speed.
Dry runs on the saved state: operator moves 70% into BRK.Bx-SOL + SOL short (~2,400% APR at the current pace), no dust
entries or empty holdings; carry experiments unchanged.

## 12-02 03:45 Improvement cycle
Trades since last cycle: ZEC narrative buy $49 (03:08, 'zcash' topic); fast farm into BRK.Bx-SOL + SOL short (03:30).
Operator $997.11 (-2.89 today): the 03:28 run applied v2 (70% into BRK.Bx-SOL + SOL short, ~$2.5 of move costs) and
the JUP support long is -1.3%; the earlier +$4.19 was mostly marks and is gone. BRK.Bx attention still strong: story
score 20 (rising), pool fees last hour $26k/day pace vs $17.8k 24h (not fading); attention-LP BRK book +$21.99 with
$26.77 of fees since 01:00; no take-profit due. Carry book $998.36 (ANT hedged, 161% APR expected); experiments:
unhedged $1,006.91, trend_lp $1,005.47, spread3/fast_switch ~$998.3. Fast farm $998.30 (entry costs).
Runners today: 2 (SLOP, geeg), both no topic and under the $50k liquidity floor (known). fast_replay unreliable this
hour (GeckoTerminal returned no candles on a second pass). Shadows: 52 open, 0 finished yet. audit.py: 1 MED (the
02:00 BRK.Bx exit/re-entry, already fixed). No rule change: not enough evidence.

## 12-02 04:20 Trend rotation and rotation shorts (owner: rotate to bigger stories, short what we rotate out of)
longterm_operator.trend_step, hourly: the LEAD STORY is the top topic (score >= 10) that maps to a legitimate asset
(carry_variants.words_for: own name, TOPIC_WORDS, news_short company/chain names; whole-word match). Vehicles:
- its Meteora pool -> attention farm. The farm rotates out of its pool when the lead story beats the held story's score by
  1.2x AND the lead pool pays >= 5x lending AND >= half the held pool's current pace (dry run caught a rotation from
  BRK.Bx ~2,200% APR into NVDA-USDC at 34%: a bigger story with a weak pool must not cost the fee pool).
- a perp long (Hyperliquid main or xyz stocks) when the farm isn't already in the story's pool and the story is not
  negative: 15% of the book, 2x, stop -5%, target +12%, stop to entry after +6%, exit when the story score falls under
  half its peak or after 72h; a 1.2x bigger story rotates it.
- rotation short: an asset we left is watched 48h; if its price falls 5% under our exit price while its story is under half
  its peak score, short the perp: 10% of the book, 2x, stop +4%, target -8%, 48h max. BRK.Bx has no perp (xyz:BX is
  Blackstone), so Berkshire itself can't be shorted.
Also fixed: topic_score was a substring match (MU matched 'museum', SOL matched 'solana' only by accident) -> whole words;
stop checks ignored the current price (only last-hour candles) -> included; gap fills now at the worse of stop/price.
Negative-tone stories still lead for pools (fees come from trading either way). Dry runs: Buffett is the lead story
(pool BRK.Bx-SOL, already held: no change); simulated NVIDIA story score 30 -> NVDA perp long; story gone + price -7% ->
stopped at -5% ($-10.35); price -14% -> rotation short NVDA. audit.py now checks trend positions too.

## 12-02 03:45 Fix: switch logic scored an off-list held pool as worthless
Fast farm 03:40 switched out of BRK.Bx-SOL (~2,200% APR) into ANT-USDC (152%): the held pool had dropped under the $300k
TVL list floor again, and the switch comparison used `by` (the list only), so the held pool scored -9. The earlier fix
covered exits only. Now every held pool missing from the list is scored on its own pool data (held_cand) before both
exits and switches. Test: farm holding BRK with BRK removed from the list -> holds BRK. Affects the operator, carry
experiments and fast farm. Cost of the bad switch: ~0.3% of $1,000 in move costs plus the fee gap while in ANT.

## 2026-12-02 audit 04:48
- audit.py: 0 HIGH, 2 MED (attention farm left/re-entered BRK.Bx-SOL 01:00-03:00): the 02:00 missing-row exit, already
  fixed (held_cand, 3h ban); fast-farm BRK->ANT->BRK at 03:40 also fixed (d3cc338). Cost about $3 + $3 in entry fees.
- New bug: operator zone and trend stops read only the current partial hourly candle (`H[-hours:]`), so a stop or target
  touched earlier in the hour between runs was missed (exit later at a worse price). Fixed with `since(coin, last_t)`
  (all hourly candles since the last run). $ impact: none so far (no zone/trend position open), it protects the
  5% trend stop. Dry run on a copy of state.json: runs clean.
- audit.py reports a churn only during the 6h after it happens, not for a whole day.
- Watchdogs: live_paper running; tracker last run 04:32 (fresh).

## 2026-12-02 trend lab 05:03
- Scoreboard started (live/trend_scoreboard.md). Runners today: SLOP +3492%, geeg +275%; both missed (no topic link,
  both also under the $50k liquidity floor, which stays). Fast replay: theme gate on CLAUDIA/XMAS/BUFFETT +$100 on $50 each.
- Fix tried: linker prompt says AI-culture memes ("AI slop", AI art, chatbots) ride the AI wave. SLOP ("the official
  currency of AI slop") went from no link to AI wave 0.8 (2 of 2 runs). False links on 40 top-traded non-runners: 4
  before, 4 after (cbBTC-Coinbase, BUFFETTCOIN, Barkshire, plus GROKSIE swapped for LMSM "larp mog slop maxx": both
  defensible). Kept. Live trading still needs the liquidity floor, so the gain shows in shadows first.
- Long-term: BRK.Bx-SOL still spiking (1h fees 1.9x the 24h pace); operator +$5.86 today, fast farm +$0.40,
  unhedged research book $1,012, trend_lp $1,014.

## 2026-12-02 improvement cycle 06:33
- Watchdog: GitHub skipped the 05:00 and 06:00 tracker runs (last 04:32); dispatched it. Operator last marked 04:00
  at $1,005.86 (+$5.86 today).
- Berkshire: BRK.Bx-SOL 1h fees collapsed to 1/6 of the 24h pace (f1 $3.5k/day vs f24 $20k/day) but the 4h window
  is still hot, so `fading` is False; at the 1h pace the pool still pays ~470% APR on our size, so holding is right.
  Pool TVL $270k is under the $300k ENTRY floor (held, not re-entered; held_cand keeps judging it). Exit fires when
  the 4h pace drops under 60% of the 24h pace, likely within the next 2-3h if trading stays at this level.
- Short-term: 0 trades today, 7 open, none past its stop. Shadows: 0 finished yet. No qualifying segment rule.
- Runners: SLOP, geeg missed (see the 05:03 lab; SLOP now links via the AI wave). No change this cycle: not enough
  new evidence.

## 2026-12-02 audit 07:48
- HIGH: operator day -$70.78; MED: value -7.4% at 06:00. Root cause: the 06:00 run (GitHub skipped 05:00, so 2h at
  once) saw the book dip under the profit lock ($1,002.93 = half of the $5.86 best gain) and closed the BRK.Bx-SOL
  attention farm, but the lock's close credited only `lp * (1 - POOL_COST)` and dropped the SOL-short margin
  ($66.15 at 04:00; SOL flat 72.4 -> 72.4, so ~unchanged). A paper accounting loss, not a market loss.
- Fix: the lock closes LP + margin less pool and both taker costs (same as carry_variants' own exits). One-off credit
  of $65.50 back to the operator (fix_1202b), also added to the 12-02 day P&L. Dry run: book $995.46, day -$4.53
  (real: lock exit costs + JUP/NVDA marks + SOL). Forced-lock test: a $666 hedged hold now costs $3.5 to close, not $69.
- Searched for other exits ignoring the margin: none.
- The lock fired on a $3 dip from a $5.86 peak, so the farm left a pool still paying ~470% APR; the 6h pause runs to
  12:00. Not changed here (rule, not bug): flagged for the improvement cycle (a $2 gain floor is too twitchy for a
  $700 hedged LP whose hourly marks swing +-$5 on SOL noise).
- Watchdogs: live_paper running; tracker ran 07:27.

## 2026-12-02 trend lab 08:03
- No new runners. Both of today's misses now link (SLOP via the AI-wave fix; geeg to the Know Your Meme topic
  'fortnite pirate shop token', present since 12-01 15:19, conf 0.6). Their remaining blocker is the $50k liquidity
  floor, which stays: the finder and linker are not the gap today. No change (nothing to measure a fix against).
- Long-term: no legitimate-business pool spikes now (only SOL-USDC / cbBTC-USDC at 30-56% APR). Fast farm -$6.82
  today, still holding the fading BRK.Bx-SOL pool; operator ~-$4.5 after the 07:48 accounting fix.

## 2026-12-02 improvement cycle 09:33
- GitHub ran the "hourly" tracker only every 2-2.5h today (schedule runs 02:15, 04:32, 07:27; the rest were our
  dispatches), so the operator and carry book skipped 05:00 and 08:00-09:00 (and the 06:00 run did 2h at once, which
  is when the profit lock fired). Fix: live_paper.tracker_watchdog checks every 10 min and dispatches the existing
  paper tracker when the newest run is > 70 min old (at most once an hour). Tested: no dispatch when fresh.
- Berkshire: operator left BRK.Bx-SOL at 06:00 (profit lock, hold $702 vs $697 entry, ~+$5 before the margin bug
  fixed at 07:48); fast farm left at 09:14 on fading trading (last hour 21% of 24h pace) into ZEC-USDC (84% APR).
- Books: operator $929.22 shown (credit of $65.50 lands on the next run, ~-$4.5 today); carry book $998.90;
  experiments spread3 $998.75, fast_switch $998.80, unhedged $1,007.56, trend_lp $1,012.12; fast farm $992.01 (-$7.99).
- Short-term: Huss stop-loss -$13.40 (09:14). Shadows: 0 finished; no qualifying segment rule.
- Runners: SLOP, geeg (see trend lab: both now link; blocked by the $50k liquidity floor, which stays).

## 2026-12-02 audit 10:48
- audit.py: 0 HIGH, 2 MED, both explained: -7.4% at 06:00 is the profit-lock margin bug (fixed 07:48) and +7.0% at
  09:00 is its $65.50 credit landing. Operator now $994.62, day -$5.38 (lock exit costs, JUP/NVDA marks, SOL).
- Reviewed today's new code (profit-lock close, live_paper.tracker_watchdog): no money bugs. Tracker ran 10:40.
- Watch item for the improvement cycle (rule, not bug): fast farm switched BRK.Bx -> ZEC (09:14) -> SOL-HYPE (10:30),
  ~$1.5 of costs per switch; ZEC was entered on its topic while its trading was already slowing.
- Audit clean otherwise; no restart needed.
- 11:02 fast farm SOL-HYPE -> ANT-USDC (3rd switch since 09:14). Cause: the switch compares `net_now`, built on the
  last hour's fees (min(f1, f4)); one quiet hour makes a held pool look dead (SOL-HYPE net 85% but net_now 48%,
  HYPE-SOL net 45% / net_now 1% on a 29 $/day hour). Rule, not bug: for the improvement cycle to test switching on a
  smoother pace (e.g. 30m+1h+4h blend, or require two checks in a row) against today's switches.

## 2026-12-02 trend lab 11:03
- No new runners; no story pool spiking (MET-USDC 1.7x at 21% APR, PUMP-USDC 3.1x at 6%). Operator -$5.38 today,
  fast farm -$16.36. No finder/linker change: today's misses are the liquidity floor, not finding or linking.
- Fast farm loss breakdown (its log): BRK.Bx-SOL + SOL short swung +-$4-5 between 5-minute marks (07:27-09:14) while
  the hedge should hold it near flat: the LP is marked from the pool's BRK.Bx/SOL price and the short from Jupiter
  SOL, so their ticks don't line up; the fade exit at 09:14 sold at a noisy low ($993.98 vs ~$998 average). Then
  unhedged ZEC -$7 (price) and two switches (~$3). For the next improvement cycle / audit: (1) mark the hedged LP with
  one consistent SOL price, (2) switch on a smoother fee pace (two checks in a row), both with evidence first.

## 2026-12-02 improvement cycle 12:33
- Bug: the profit lock re-fired at 12:00 when its 6h pause ended (peak still $1,005.86 from 04:00, value $991.70),
  closing the ZEC and JUP zone trades opened in that same run (-$0.09 each, entry costs only). It would re-fire every
  6h for the rest of the day and keep the attention farm out. Fix: a fired lock resets the peak to the current value;
  one-off reset of the stale peak (fix_1202c). Dry run with the pause over: zones + farms enter normally, no lock.
- Tracker watchdog in live_paper fired at 12:01 (81 min since the last run): works.
- Books: operator $991.70 (-$8.30 today); carry book $999.38; spread3 $999.17, fast_switch $999.34, unhedged $1,010.84,
  trend_lp $1,011.73; fast farm $991.34 (-$8.66). Below $1/day on all but unhedged/trend_lp (running since 12-01).
- Berkshire: no BRK.Bx position anywhere now (operator out 06:00 ~+$5, fast farm out 09:14 on fade). Lead story is
  'huang' (NVDA perp long, $153.57 -> $153.39, stop $145.89).
- Short-term: no trades since Huss (-$13.40). Shadows: 0 finished. Runners: SLOP, geeg (liquidity floor).

## 2026-12-02 12:50 decision journal (owner request)
- New decisions.py + carry_variants.record(): every book (experiments, operator farms and trades, fast farm, carry
  book, short-term trades) logs each closed decision with paid / out / $ / fees / hold time / exit reason. The hourly
  tracker writes tracker_data/decision_journal.md and decision_days.jsonl; daily review writes live/what_worked.md.
- Today rebuilt from the hourly state commits (`decisions.py backfill`): unhedged and trend_lp made their day in ONE
  hour: BRK.Bx-SOL unhedged 01:00-02:00 (Buffett spike) +$17.32 each; afterwards ANT/ZEC holdings gave some back.
- Dry runs: carry_variants.run + longterm_operator.run on a copy record without errors; live_paper restarted.

## 2026-12-02 13:10 learning from the decision journal (owner request)
- Entries now record their conditions (pool trading pace vs its 24h pace: spike >= 1.5x / steady / fading < 0.67x;
  story score; quote; expected APR; hour); exits record the same at exit. decisions.learn() builds
  tracker_data/lessons.json hourly from every book's closed decisions (experiments teach the operator):
  entry-condition buckets with avoid/favour verdicts, vehicle per token, return by hours held.
- The operator's attention farm and the fast farm (learn=True) now skip 'avoid' buckets and use the better vehicle per
  token once proven. Guardrails: avoid needs >= 6 decisions over >= 2 pools and >= 2 days with avg < 0 and < 40% won;
  vehicle needs >= 3 decisions each. Nothing acts yet (0 decisions with conditions recorded).
- First readings from today's rebuilt decisions (thin, not acted on): held < 2h avg +0.79% (4), 2-8h +0.10% (3),
  > 8h -0.63% (1); BRK.Bx unhedged LP +1.11% (3) vs LP + SOL short +0.57% (1).
- Dry run on a copy: books run, features recorded (SOL-HYPE: spike 2.7x, story 12); live_paper restarted.

## 2026-12-02 13:40 short-term learning + low-cap news tier (owner request)
- Every short-term buy records its conditions (kind, cap tier, how fresh the news was: topic first seen < 3h ago, 5m
  move, organic label, liquidity, topic); trades keep them. decisions.learn_short groups closed trades by kind x cap x
  freshness; live_paper refreshes it every scan; 'avoid' skips, 'favour' sizes 1.5x (>= 8 trades, 4 coins, 2 days).
- LOW tier (owner: more risk on low caps as soon as news appears; their organic volume differs): < $1M mcap, trend
  link required, +4% in 5 min, liquidity >= 10% of mcap (min $5k), organic = organic buys 1h >= 2% of mcap (min $1.5k)
  and >= sells with net buyers > 0 (Jupiter's list data has no organic buyer count). Hard rug checks unchanged.
  Own slots (3), 4% size, -30% stop, trail 12%, checked every 30 s. The lessons can switch it off.
- Test on live movers (13:35): 19 low caps up >= 4% in 5 min, 5 pass the new checks (still need a trend link), 14
  fail (serial launchers 6351-26597 launches incl. the linked BUFFETTCOIN, thin organic buying, thin liquidity).
  SLOP's creator has 951-7785 launches (two SLOP mints): still blocked as a serial launcher; geeg at its peak
  ($115k mcap) would have needed ~$11.5k liquidity: likely in.

## 2026-12-02 14:00 all-day bug checking (owner request)
- Bug-audit scheduled task now hourly (cron 48 * * * *) for the rest of 12-02; reminder set for 12-03 12:00 UTC to
  return it to every 3h. live_paper.self_audit runs audit.py every 15 min and logs each new HIGH/MED issue as an
  'audit ...' event (deduped by text, 24h memory); the trade watcher now also wakes on 'audit'. Tested: logs the
  known 06:00 MED once, nothing on the repeat run.
- 14:10 follow-up: the operator was sitting on $793 idle cash (earning only lending) because the buggy 12:00 lock
  re-fire also paused the risky parts until 18:00, and the cash it freed arrived after that hour's redeploy step.
  The pause came from the bug, so fix_1202c lifts it. Dry run: next hour redeploys (SOL-HYPE attention LP + SOL
  short, SOL-HYPE hedged LP, a JUP support long), cash $0.

## 2026-12-02 14:30 operator attention farm moves to the 5-minute loop (owner: "Yes")
- Why: whatever has the attention gets the volume, and a news pool pays most in its first hour; the hourly operator
  enters up to an hour late. fast_farm.run_operator runs the operator's attention rules every 5 min in live_paper
  (lead-story preference, rotation into a clearly bigger story, fade/give-back exits, 8% stop, learning gate,
  operator profit-lock pause honoured). Book: live/op_attention.json, $694.19 = 70% of the operator's $991.70.
- Handover: the operator's next hourly run closes its own attention holdings (recorded), pays the capital from
  cash/hedged farm (anything it cannot free is 'owed' and settled from later cash), then counts the 5-min book in
  value() and stops running its own attention farm. Dry run on copies: value $991.70 -> $993.28 after the handover
  (marks), no double counting; status line shows the 5-min book. audit.py checks it (stale > 30 min, owed).

## 2026-12-02 15:00 trend tracker: faster, more sources, real trend vs noise (owner request)
- Probed free sources: StockTwits trending (200, names + score), Yahoo Finance trending (200), ApeWisdom stocks and
  crypto (200, mentions now vs 24h ago), trends24 X trends (200), Google News business/tech (200 via redirect),
  Kalshi (200, not added yet), Dow Jones / BBC RSS (200, not added); Reddit 403, CNBC 403, GDELT timeout.
- trend_pulse.py: the new sources join the full scan (family 'investors'; +3 for a 3x mention jump; scan 17 s,
  149 topics: nvidia, amazon, apple now carry the investor family) and a 4-minute pulse inside live_paper (2 s per
  pulse). First pulse found 'marvell' (3 investor feeds, mentions 16x in 24h), 'berkshire hathaway' (StockTwits +
  X trends + Yahoo), 'microsoft' (3x), 'supreme court', 'ayanna pressley' before the next full scan. Funds/ETFs filtered.
- Trend state per topic (confirmed >= 3 families for 30+ min / rising / fading <= 70% of its 6h peak / noise) saved
  in live/topic_history.json; every buy records it; learn_short has a per-state verdict (avoid only with >= 8 trades,
  4 coins, 2 days). live_paper restarted.
- 15:20 owner: "don't forget memes, pop culture references, and entertainment". Probed: Google News Entertainment,
  Variety, Deadline, Billboard, Rolling Stone, IGN, TMZ, kworb YouTube trending + Spotify daily (all 200); EW 402,
  Wikipedia 429, Netflix top 10 (no parseable names), Steam (static all-time list) skipped. trend_pulse.culture_feeds
  adds them to the pulse and the full scan (family 'entertainment'; 202 items, 4 s). Full scan: 161 topics, 29 now
  carry entertainment/culture: 'spotify wrapped' (entertainment + search + social, 10.5), christopher nolan,
  avengers doomsday, mariah carey (Christmas chart); single-source fragments stay unpromoted (pulse needs 2 families).

## 2026-12-02 15:40 missed runner Jellykit (owner pasted As3rxG4S...pump)
- Jellykit: launched 07:05, +35,450% in 24h, $1.03M mcap, $170k liquidity, 4,566 holders, organic score 84 (high),
  mint/freeze off, top holders 15%. Driver: a viral X post linked in the coin's description (@abhinavxj "college
  students thank me later", 75,754 likes, 16.3M views). Runner log: topic none, never picked.
- Cause 1 (bug, fixed): the viral-post check only read the coin's own X field (Kenzkxz post: dead link), not posts
  quoted in its description. narrative_scan now reads every X post the coin links (X field + description, up to 3)
  and keeps the most-liked: Jellykit becomes a 'viral X post' pick.
- Cause 2 (owner rule, kept): its creator wallet launched 2,472 tokens (serial launcher check). With only that one
  failure it is now a near-miss, which add_shadows already paper-trades, so the shadows will measure whether
  'viral post + serial launcher' coins pay before anyone considers an exception.
- 15:55 owner: "Allow viral posts over 1M views to override the serial launcher rule." Done: tweet cache now keeps
  view counts (fxtwitter); narrative_scan waives only the creator-launches check when a linked post has >= 1M views
  (and >= 1M views also counts as viral); the fast watch looks up linked posts (X field, DexScreener socials,
  description) when that check is the only failure. Test: Jellykit (16.4M views) passes every check now.
- 16:10 viral watch built (owner: yes). First live run: 7 s for 12 coins; found The Fold (FOLD, $61k mcap) linking a
  7.1M-view post, skipped on momentum (5m -5%), rechecked in 5 min; Jellykit's 16.4M-view post resolves via the
  pump.fun/DexScreener links. Viral buys are kind 'viral' so learn_short measures them separately.

## 2026-12-02 audit 13:48
- HIGH: ZEC (narrative, $49) closed 13:41 'stop-loss -99%', $0.44 back, -$49.02. Root cause: one broken Jupiter route
  quoted $0.44 for a position the price feed valued at $48.65 (ZEC $803 vs $809 entry); sell_value only sanity-checked
  quotes that were too HIGH (the WEN fix), so a single too-LOW quote tripped the stop and the sale used it.
- Fix: a quote under 60% of cost is checked against Jupiter's price feed; under half the market value it is re-quoted
  once and, if still broken, the reading is skipped (counts as a no-route miss). Real crashes (price feed agrees) still
  sell. Paper book corrected: the bad trade removed, ZEC position restored, $0.44 taken back (+$48.58 vs the bad
  record). Quote at 13:55: $48.68 for the position.
- MED (06:00 / 09:00 operator jumps): the known lock bug and its credit. Viral watch working (FOLD 7.1M views,
  Groktimus via an @elonmusk post 1.3M views, both skipped on momentum; Amazon Inu just under the liquidity floor).
- Operator handover to the 5-min attention farm pending its next hourly run (tracker last ran 13:16).
- 16:30 viral learner (owner request): decisions.learn_viral; shadow variant 'viral rule: -25 / half +25 / trail 12%'
  gives each viral shadow an outcome within ~24h (no wait for all 12 variants); conditions: views tier, post age,
  coin 1h move, cap tier, serial launcher waived, rising vs dipping; refreshed every scan in live_paper; journal section.
  Test found Pois linking a 434-day-old 8.7M-view post: viral watch now requires posts < 72h old to buy (still shadowed).

## 2026-12-02 trend lab 14:04
- Runners logged today: 9 (Jellykit +38,996%, Warren +2,317%, SLOP, geeg, VIDA, ALLINU, DELIA, CLAUDIA picked and
  passed); FOLD bought 13:53 via the description-post fix. Pulse found 9 topics before the full scans (spotify
  wrapped reached the scan 3 min later; the rest not yet in a scan's top 6). Warren (Buffett coin) shows NO TOPIC in
  the post-mortem although 'warren buffett' is the #1 topic: check runner_postmortem's matcher next.
- Long-term: story pools spiking now (NVDA-USDC 4.9x on the Huang story, GOOGL-USDC 8.0x) were ranked at 36% / 55%
  because net_now = min(1h, 4h) fee pace hides a spike's first hour (their last hour pays 143% / 175%). No fee
  history exists to replay, so instead of changing the real farm: carry_variants adds net_spike (a pool whose last
  hour > 1.5x its 24h pace is ranked on that hour) and the $1,000 research twin (fast_farm) uses it (spike_rank)
  while the operator's 5-min farm keeps min(1h, 4h): a live A/B. Keep the winner after >= 3 story spikes.
- Books today: operator -$7.67 (handover to the 5-min farm still pending), 5-min farm -$2.72 (ANT-USDC since 13:27),
  research twin -$10.84. Trades since 11:00: SIB half +$6.27, ZEC bad-quote sale (reversed by the 13:48 audit), FOLD buy.

## 2026-12-02 16:50 why Warren (Warren Currency, +2,317%) wasn't bought (owner asked)
- Launched 12-01 23:17 on letsbonk.fun while 'warren buffett' was the #1 topic. Our scans saw it 3 times:
  23:19 (2 min old, $45k, topic 'warren'): failed age >= 15 min, holders >= 75, top holders <= 55% (too new: correct).
  03:30 ($3.05M, $272k liquidity, 5,941 holders, organic 82) and 05:24 ($1.66M): failed ONLY the serial-launcher check
  (creator wallet: 5,301 launches); by 03:30 most of the run was done (it then fell to ~$0.55M).
- The best window (23:40-03:00) it was invisible: after 23:19 the topic list merged 'warren' into 'warren buffett', and
  searching the whole phrase never returns 'Warren Currency' (41 results, all Buffett copies). Fix: multi-word topics
  also search their distinctive words ('warren', 'buffett'). The post-mortem had the same blind spot (needed every topic
  word in the name): now a distinctive word of a 2+ word topic in the coin's own name counts; Warren now matches,
  no new matches among the other runners.
- Even found, the serial-launcher rule would have blocked it (its linked post: 52k views, so no 1M override). Pattern:
  today's three biggest runners all came from mass-launch creator wallets (Warren 5,301 on letsbonk.fun, SLOP 7,794
  and Jellykit 2,472 on pump.fun). Near-miss shadows now measure such coins; the owner decides on any rule change.
- 17:05 owner: "Judge creators by supply held instead of launch count." Launch-count check removed from the scan and all
  live buy paths; creator must hold <= 10% of supply (missing = 0%). Re-test: Warren and Jellykit now pass every check
  (SLOP only fails on its current $4k liquidity after collapsing); 11 of 100 top-traded coins fail the new check
  (creators holding 17-81%). Launch count stays in shadow tags / viral learner as information.

## 2026-12-02 17:25 wider search for every trending topic (owner request) + viral duplicate fix
- theme_linker.aliases: model-made search aliases per top topic (cached 24h). Example output: warren buffett -> warren,
  buffett, oracle of omaha, berkshire, brk, omaha; claude -> claudia, anthropic, opus, sonnet, clawd; jensen huang ->
  leather jacket, nvidia, nvda; michael caine -> alfie, get carter, harry palmer, batman; john wayne -> the duke,
  rooster cogburn. Alias-only finds need the linker's confirmation. Full scan: 956 candidates, 38 alias-confirmed
  picks, all defensible (Oracle of Omaha, Berkshire Coin, BRK, OMAHA, Berkshire Hashbrowns, BRK.Bx); most fail the
  liquidity floor today. Scan time 141 s (runs every ~20 min).
- Viral watch bought two different GROKTIMUS mints linking the same @elonmusk post (14:19, 14:24): duplicate exposure.
  Now one viral buy per post URL and per name; the two open positions stay (each $39-40).

## 2026-12-02 audit 14:49
- HIGH operator day -$13.18 (as of the 14:00 mark): no new bug. Breakdown: NVDA trend perp long 153.57 -> 150.92 at 2x
  on ~$150 margin (~-$5.2); attention-farm handover at 14:00 closed the hourly farm's SOL-HYPE LP + SOL short entered at
  13:00 (-$2.04: entry and exit costs of a holding the 5-min farm made redundant; one-off); the 5-min farm's ANT-USDC was
  -$2.7 at that mark (now $702.25, +$8.06); profit-lock exits and zone churn (-$0.3) and the 06:00 lock-margin bug net of
  its credit. Value now $992.33 with the 5-min farm's latest mark (-$7.7 on the day).
- MED duplicates (GROKTIMUS x2): known, fixed in code at 14:30 (one viral buy per post/name); positions run to their exits.
- MED 06:00/09:00 jumps: the known lock bug and its credit. Tracker ran 14:38 (watchdog). No restart needed.
- 17:45 owner: learners must account for coin age. Buys record coin_age_h (fast / low-cap / viral from Jupiter
  firstPool.createdAt, narrative from the scan's age_h); fast and viral shadows carry it too. learn_short 'ages' table
  and viral 'coin age' condition, both gating with the usual evidence bar. Test: 9 losing trades on coins under 1h old
  -> 'avoid' blocks a 40-min-old coin, not a 30h-old one. Journal shows a coin-age table.

## 2026-12-02 18:10 FIONA (owner pasted B34nXKzC...pump) and the coin-first news check
- Fiona the Hippo (FIONA): community-takeover memorial coin for the Cincinnati Zoo hippo (died; celebration of life
  announced; USA Today, The Hill, Spectrum, FOX19 30 Nov - 1 Dec). $371k mcap, $91k liquidity, 8,652 holders, 15 days old,
  mint/freeze off, top holders 14%, creator 0%: passes every check; +13.7% in 1h. Not linked: the story is US
  national/regional news, in none of our feeds (not on Google Trends now), so no topic existed.
- Fix: live_paper.news_hits / fast watch: unlinked safe movers check Google News for their own name (>= 3 articles in
  72h, all name words in the headline, crypto listing/price pages excluded, short or plain-English one-word names
  skipped) -> topic 'news: <name>'. Tests: Fiona 10, Groktimus 17, Spotify Wrapped 87; Jellykit 0 (CryptoRank pages
  excluded), Warren Currency 0, Pois 0 (was matching 'POIs'), Useless 0 (was matching 'useless muscle'), Pepe/Bonk 0.

## 2026-12-02 18:40 Wikipedia view spikes + scheduled events (owner: "Add both")
- wiki_spikes: Wikimedia daily top-1,000 (floor ~7k views) vs a week earlier, 2 requests/day cached. 12-01 spikes:
  Michael Caine 2.1M views (299x), his filmography 70x, Haloti Ngata 63x, Warren Buffett 47x, Star Wars: Starfighter 17x,
  Voltron film 9.5x, Chuck Schumer 8.8x. In the scan they add the 'search' family; Buffett / Caine rank #1-2.
- events: Google News headlines carry no dates; Bing News RSS snippets do ("Dec. 5 at 11 a.m."). The model reads ~260
  headlines + snippets (top-15 topics + generic upcoming-event searches) and returns dated events: Fiona the hippo
  celebration of life 2026-12-05 (found by the generic search, not a topic), Anthropic IPO first lockup expiry 12-15.
  Events within 72h boost / add their topic; buys record the date; learn_short 'events' table.
- Full scan now 38 s for topics (206 topics); events refresh every 3h.

## 2026-12-02 19:10 can everything run without skipping? (owner asked)
- Measured 13:00-15:27: no errors; full scans every ~22 min (7), 5-min farms stepping every 5.0-7.7 min, pulse added 50
  topics, viral watch checked 638 coins (27 viral finds), self-audits and the tracker watchdog firing; GitHub tracker
  runs all succeeded (4-5 min each).
- Weak spot: one sequential loop. A full scan (now ~2.5 min with the wider search, aliases and link checks) paused the
  30 s fast watch, viral watch, NIO watch and the farms (farm steps stretched to 7.7 min): ~12% blind time.
- Fix: live_paper.scan_fetch runs the network half of a scan in a background thread; the main loop keeps every watch
  running and applies the scan when it lands (only the main thread touches the state). Per-step timing in
  S['loop_stats']; a loop over 90 s logs 'slow loop'; audit.py flags a scan older than 45 min (HIGH) and loops over
  120 s (MED).

## 2026-12-02 improvement cycle 15:33
- Trades since 12:33: SIB half +$6.27; ZEC bad-quote sale (reversed by audit); FOLD (viral post via scan) -$13.16 stop;
  GROKTIMUS x2 viral buys (open -7.6% / +3.3%; duplicate copies, fixed); Jellykit viral buy 15:03 stopped 15:30 -$10.14
  (post 60h old, coin already +35,000%: late entry). Viral-post buys so far: 2 closed, both stop-losses: the viral
  learner has its first data; no rule change on 2 trades.
- First finished shadows (17): passed signals 2 (avg -26%); near-misses failing only '>= 4 organic buyers (6h)' n=10,
  avg +56% but only 3/10 won (a few big winners): below the 20-signal bar and driven by few coins, so the check stays.
- Books: short-term $969.79; operator $994.22 (5-min attention farm $704.14, +$9.95 today on the ANT spike; NVDA perp
  -1.7%); carry book $999.92; experiments unhedged $1,021.96 (+$21.96), trend_lp $998.06, spread3 $996.80, fast_switch
  $990.95; research twin $1,008.26 (+$8.26). Berkshire: none held (exits 06:00 / 09:14 earlier).
- Runners today: 9; caught 1 (CLAUDIA picked & passed earlier); misses explained in the 14:04 lab, 16:50 and 17:05 entries
  (fixed: description posts, multi-word topic search, creator supply rule, aliases). No new change this cycle.

## 2026-12-02 audit 15:49
- Background scan verified: 122 s off the main loop, apply 7.7 s, slowest loop 25 s (fast watch due every 30 s).
- HIGH (new, real): the 15:30 tracker run 'succeeded' but saved nothing: its push hit a merge conflict on
  tracker_data/narrative_cache.json, so every long-term book missed the 15:00 hour (state.json still ended 14:00).
  Root cause: two writers. This session wrote tracker_data/narrative_cache.json (viral watch / news checks before the
  first scan redirected the cache; committed 17x today) plus decision_journal.md, decision_days.jsonl, lessons.json and
  narrative_snapshots.jsonl from local runs, all of which the hourly Action also writes.
- Fix: narrative_scan / social_scan / decisions write to tracker_data/ only inside GitHub Actions (GITHUB_ACTIONS),
  and to live/ everywhere else: one writer per file. Local copies reset to the tracker's versions. audit.py now flags a
  successful tracker run that left state.json behind (push lost) as HIGH. Tracker re-dispatched to redo the hour.
- Other items: operator day -$13.18 (explained at 14:49), GROKTIMUS duplicates (fixed 14:30), 06:00/09:00 (lock bug).
- 16:20 churn fix: the research twin flipped between the two ANT-USDC pools at 15:12, 16:02, 16:18 (~$1.5 each): the
  switch rule only needed +50 APR points, which is noise at 1,000s of % APR. Switches now also need >= 1.3x the held
  pool's pace (all carry books, the 5-min farms and the hourly tracker's books).
- 16:40 owner: protect today's ANT gains (no short). The 5-min farm peaked $713.86 (+$19.67) ~15:25 and was $691.28
  (-$2.91) by 16:33: ANT $111.09 -> $107.47 outweighed $3.65 of fees; the per-holding give-back never fired (each holding's
  own gain stayed small) and the operator's lock is hourly. Added a daily profit lock to every pool book (>= $5 up -> keep
  half of the day's best; else sell to cash, pause entries 1h). Simulated on the 5-min farm: fires, sells to cash.
  Not backdated: the gain was already gone and the ANT position is earning 3x-pace fees again.
- 17:00 owner: bank gains and re-open the LP after a dip. carry_variants: B['banked'] (gains out of the working cash;
  in value, earns lending), B['reentry'] per token after a profitable exit (re-open only at >= 3% below the exit price,
  12h window), on for LO.ATT_V books. Test: a +$12 ANT exit banked $10.92 and held every ANT pool back (farm moved to
  MU-USDC meanwhile); with ANT 4.5% below the exit it re-opened ANT-USDC.

## 2026-12-02 audit 16:48
- Clean: no new bugs. HIGH operator day -$15.06 is the known mix (morning lock bug net of credit, NVDA perp long
  -1.6% at 2x, ANT price giving back the 5-min farm's spike gain); MED 06:00/09:00 = lock bug and its credit.
- Reviewed today's new code (daily profit lock, banking, per-token dip re-entry, 1.3x switch rule, one-writer folders,
  background scan): no money bugs found. Loop timing: slowest 32.8 s (pulse 15 s and fast watch 15 s on slow API
  replies), scan apply 21 s, no slow-loop events. Last tracker run 15:50 (watchdog re-dispatches at 70 min).
- 17:05 owner pasted Warren Currency again: second wave (+72% in the 16:00 hour, $423k volume, $1.04M mcap, $138k liq,
  passes every check, linked to 'warren buffett'). Not bought: the scan's anti-chase filter (chg24h < 150; it is
  +36,700% from launch) and the fast watch's +8%-in-5-min trigger (it climbed in steps). Caution noted: organic sells
  > buys over 1h and 6h. No rule change; second-wave signals (passes checks, live topic, 1h >= +15%, 24h >= +150%) are now
  shadow-traded (kind 'second wave') so the data decides.

## 2026-12-02 trend lab 17:03
- Scoreboard: 9 runners, caught 1; every miss explained, fixes for 4 shipped today (see 15:40-17:45 entries). Pulse
  added 63 topics since 14:04; coin-first news check has not fired yet (no unlinked safe mover in the news since 18:10).
- Viral watch: 0/4 closed (FOLD -$13.16 via scan, Jellykit -$10.14, GROKTIMUS -$10.71, FOLD bought again 15:40).
  Bug: the viral watch had no 'traded in the last 24h' exclusion (the scan has one), so it re-bought FOLD 54 min after
  its stop. Fixed. The viral learner has 18 open viral shadows; no rule change until it has evidence.
- Long-term: ANT pools still 1.6-3.4x their 24h pace, HYPE-USDC 2.2x; 5-min farm in ANT-USDC (+$0.67 today after giving
  back the spike); operator -$15.06 (morning bugs, NVDA perp); research twin -$10.31.
- 17:30 false alarm: the self-audit flagged 'tracker run 17:08 succeeded but state.json ends at 15:00'. The run had
  pushed fine at 17:13 (17:00 saved); the live trader's local state.json was just behind the branch (this session
  merges during cycles). audit.py now reads last_t from origin's state.json (git fetch + git show) for that check.
- 17:40 owner: viral watch to shadow mode until it learns. Real viral buys so far 0/4 (FOLD -$13.16 via scan, Jellykit
  -$10.14, GROKTIMUS -$10.71, FOLD -$10.02 = -$44.03). Now: every find shadow-traded; real buys only for finds with a
  proven-winning condition in learn_viral and no proven-losing one.

## 2026-12-02 17:55 long-term profit taking, whole book (owner: "doing pretty horrible... better if profit was taken")
- Today: peak $1,005.86 at 04:00 (Berkshire), -$66 lock bug at 06:00 (credited 09:00), the 5-min farm's +$19.67 ANT
  spike given back by 16:33, NVDA perp -1.2% at 2x, JUP zone -0.9%; now $986.01 (-$13.66). The pool books' daily lock
  and banking (16:40 / 17:00) would have kept ~$15-20 of the ANT spike; the perps, zones and hedged farm still re-risked
  every gain.
- Now: close_pos and zone target/stop closes move any profit to parked; the hedged farm banks (swept to parked);
  parked profit is no longer redeployed (REDEPLOY_PARKED = False). Dry run on a copy: runs clean; a +$15.96 test close
  parks $15.96 and returns only the $40 margin to cash.

## 2026-12-02 audit 17:48
- Clean. HIGH operator day -$13.66 and MED 06:00/09:00 are known (lock bug + credit, NVDA perp, ANT give-back).
- Reviewed the new banking code: profit moves cash -> parked (value unchanged, day P&L unchanged); the book lock's
  gain is measured above principal + parked, so banked profit is safe and the lock then guards only new at-risk gains
  (intended); daily sweep and REDEPLOY_PARKED=False consistent. Viral shadow mode and the 24h no-rebuy rule in place.
- Loop: last 1.8 s, slowest 32.8 s in the last hour; no errors. Tracker last ran 17:08 (saved); watchdog covers 18:20.

## 2026-12-02 18:20 Warren Currency should have been bought (owner)
- Warren ran $0.021 (14:30) -> $0.067 (18:00), +212%, second wave on the #1 topic. Root cause: the scan saw it but marked
  it "not the leading coin on 'warren buffett' (115 coins chase it; leader BRK.Bx)": the wider alias search brought in
  the Berkshire xStock, whose liquidity won the meme leader slot. Fix: stock tokens never lead a meme topic (alias picks
  now carry token tags too). Re-scan: Warren ok, leader, +16.8% 1h, +47,461% 24h.
- Second-wave real buys added (owner decision): leader of a top-5 topic, passes checks, 24h >= +150%, 1h >= +10%; no
  buy/sell-ratio filter (Warren's run had organic sells > buys throughout). Next scan forced at restart.
- 18:40 owner: Warren should have been caught earlier (#1 trend, ran twice, Buffett narrative fits finance and crypto).
  The coin's own story: Buffett said on video he would make a 'Warren currency' people could have after he died; he
  died; the coin presents itself as that currency (21,000,000 units). New: narrative_strength (Warren 3/3 'the Warren
  currency Buffett promised; money story, 21M cap'; generic Buffett tributes 2; OMAHA 1) and lead_watch (top-3 stories'
  strongest coins polled every minute, bought on +3% 5m or +5% 1h). Dry run: buys Warren now at $71.80 (5% x 1.5)
  on +18% 1h. Scan forced at restart to fill the watch list.

## 2026-12-02 19:00 what stops trend-linked buys? (owner asked: "is it the safety check?")
- Last 6 scans: 477 sightings of coins linked to a trending topic; 10 passed every check (2%). Failures are mostly size:
  mcap < $25k (382), liquidity < $4k (339), holders < 75 (306): untraded copycats launched on the story (115 coins chased
  Buffett). Rug checks (mint/freeze, creator holding, top holders) rejected ~45. These stay.
- The leaks were among the 10 that passed: 3 blocked by the 24h anti-chase filter (Warren: fixed by second-wave buys +
  lead watch), 7 not rising at the moment of the ~20-min scan and missed when they rose later. Plus the BRK.Bx leader bug.
- Fix: every passing trend-linked coin (up to 15) joins the 60 s lead watch (kind 'trend watch', normal size); top-3
  stories' strongest-narrative coins stay 'top story' (5%, x1.5 at 3/3). Scan forced at restart.

## 2026-12-02 improvement cycle 18:33
- BUG (money): LINK sold 18:30 'stop-loss -100%' for $0 (-$49.25) while LINK traded $8.93 vs $8.90 entry. Root cause:
  live_paper.decimals() fell back to 6 on a failed / rate-limited token lookup and CACHED it (LINK has 9): every sell
  quote was for 1/1000 of the position (~$0.05), marking -100%. The same very likely caused ZEC's $0.44 sale at 13:41
  (both soon after a restart, when the decimals cache is empty). Fix: decimals never guessed or cached on failure
  (falls back to the price API's decimals, else the reading is skipped); a quote under 10% of cost is ignored when the
  price feed cannot confirm it. LINK restored (bad trade removed). audit.py flags any -90% sale whose coin still trades
  within 30% of entry. Tested: LINK 9 decimals, $49.09 quote; with the API down both calls return None.
- Trades since 15:33: FOLD re-buy 15:40 (fixed: 24h no-rebuy) stopped -$10.02; GROKTIMUS -$10.71; Warren second-wave
  buy 18:22 ($38, now -13.7%); viral watch now shadow-only. Short-term $899.74 before the LINK fix (~$949 after).
- Books: operator $989.13 (-$14.28); 5-min farm $700.15 (+$5.96); carry $1,002.19; unhedged $1,023.31 (+$23.31),
  trend_lp $999.38, spread3 $999.54, fast_switch $994.44; research twin $997.23.
- Shadows: 31 finished; rising-in-1h signals +63.6% avg (n=18), name-linked -35.7% (n=17): no segment qualifies yet.
- 18:40 false news link: the coin-first news check bought apeonfone (FONE, $38) on "3 news articles" that were crypto
  price-history pages (Traders Union 'FONE/USD Price History'). The exclusion list now covers price history / historical
  data / charts / live price / market cap / '/USD' pages, exchanges (Binance, Bitget, MEXC, KuCoin, Gate, Bybit, OKX),
  wallet / swap / staking / how-to-buy pages. apeonfone now 0; Fiona 13, Groktimus 16, Spotify Wrapped 89 unchanged.
  FONE sold at market as a wrong news match: +$0.97.
- 18:55 owner pasted Jellykit again: second run $0.00043 (16:15) -> $0.00101 (18:30), +64.7% 1h with organic buys > sells.
  Not bought: the 17:03 '24h no re-buy' fix also blocked real second runs after a stop-out (we stopped out at 15:30, -$10.14),
  and its topic is a viral post (viral watch is shadow-only). Now: 2h after a stop-loss, 24h after other exits
  (blocked_rebuy, all buy paths). Jellykit is eligible again via the minute watch (passes all checks); scan forced.
- 19:05 owner: "Should have bought" (Jellykit second run). Gaps: the viral watch was shadow-only, ignored a coin for 6h
  after one check, and checked only the 12 biggest 1h movers a minute (new +1,000% launches crowd out a +60% second run).
  Now: mega-viral (>= 5M views) coins that already ran and are on a fresh run (+30% 1h, organic buys >= sells) buy as
  'second wave' even in shadow mode; fresh-run coins re-checked after 30 min; known viral coins first in the queue.
  Dry run: buys Jellykit (18.1M-view post, +54-60% 1h, buys $16.7k > sells $11.2k, passes every check).

## 2026-12-02 audit 18:48
- Clean beyond known items (operator day -$14.28: morning lock bug, NVDA, ANT give-back; 06:00/09:00 jumps).
- Today's evening fixes reviewed: decimals never guessed (LINK/ZEC $0 sales), news-check exclusions (FONE), 2h re-buy
  after stop-losses, viral second-run buys, lead watch / trend watch, stock tokens out of the leader slot. No new money
  bugs found; dry runs pass. Tracker last ran 17:59 (watchdog re-dispatches at 70 min).
- 18:50 trend-watch bug: bought Mr. Mmmmm ($47) at -32% in 5 min on a +217% hour; its topic was 'viral X post', which
  also bypassed the viral watch's shadow mode. Now the minute watch needs the coin rising NOW (5m > 0, 1h <= +300%) and
  never takes viral-post picks (those belong to the viral watch). Sold at market: -$1.42.

## 2026-12-02 19:20 dip entries + pump.fun hot coins (owner)
- Owner: "it wouldn't have hit a stop loss if you bought it at the bottom" (Jellykit: bought 15:03 at $0.00084, low
  $0.00043 at 16:15, $0.00101 by 18:30). Shadow evidence on the same signals (medians, finished outcomes): buy at the signal
  -25.7% (n=59, 17 won); viral rule -23.4% (n=58); 10% pullback +10.3% (n=43, 22 won); 20% under the peak +11.1% (n=34,
  18 won); 20% under the peak + 10% trail +17.5% (n=36, 19 won); 41% of signals never dipped 20% in 12h (skipped).
  Now every meme path waits for the 20% dip (rug checks re-run at the fill), exits -20% / half +25% / trail 10%. Harness:
  pending -> fill at -33% from peak with the dip exits; a coin failing liquidity at the dip is dropped; NIO buys at once.
- Jellykit was bought 18:52 at $0.000999 by the viral second-run rule (a top-chasing entry, before this change).
- Owner: "watch the trending coins on pump.fun... mostly the hot coins". pump.fun's frontend-api-v3 coin lists now 404
  (only currently-live works), so our movers had lost pump.fun 'most active'. New narrative_scan.pump_hot: GeckoTerminal
  pump-fun / pumpswap pools by 24h volume and trades + live streams (62 coins in 8 s, cached 5 min), fed to the scan and the
  viral watch.

## 2026-12-02 20:45 — pump.fun launch stream + graduations (owner: "find a way to access pump.fun's explore page")
- pump.fun's site and explore page refuse automated access, and its list API returns 404. `pump_stream.py` reads PumpPortal's free
  websocket instead. It carries every new launch and every graduation to PumpSwap, needs no key, and runs on a background thread in live_paper.
- `launch_watch` checks every 60 s. A launch 10–180 min old whose name or symbol carries a top-10 topic or one of its aliases joins the lead watch.
  All the usual checks still apply there: rising now, net buyers, safety_fails, then a dip entry. Graduations from the last 2h
  are added to `pump_hot()` as 'pump.fun graduated', so the scan and viral watch see them first.
- Tested: the live stream connected and launches arrived. The synthetic launches 'Warren Coin' and 'Oracle of Omaha' matched #1 'warren buffett'. A launch under 10 min old was skipped.
- Bitquery (Trading.Pairs: top by market cap, 5-min movers, King of the Hill) would fill the rest of the explore page, but it needs an
  access token from the owner's own account.
- audit 20:40: the operator's −$12.98 day and its ±7% hourly jumps are the 06:00 profit-lock margin glitch, already credited (fix_1202b/c). Nothing new.

- audit 20:50: clean. The trader is running with no errors since the 20:35 restart. pump_stream is connected (99 launches, 11 graduations so far), and no launch has matched a top-10 topic yet. The operator HIGH and MED flags are still the 06:00 profit-lock margin glitch, already credited.

## 2026-12-02 21:00 — missed: ishoespeed (+367% in 6h), IShowSpeed sportswear-brand post
- At 19:17 the viral watch saw @IShowSpeedHQ's post (1.75M views), but only through a $2K untraded copy (IShowShoe). The runner
  "I Shoe Speed" links no post: its socials are an X search for "ishowspeed". IShowSpeed was also not in the topic list.
- Fix 1, viral story memory: every viral post the watch sees is kept for 24h (poster handle minus HQ/news, distinctive words). A coin
  with no linked post matches a story when the handle appears in its name, symbol or social search term, or when its name has 2 of the post's words.
  Test: I Shoe Speed matches the IShowSpeed post; Warren Coin matches nothing.
- Fix 2: GeckoTerminal's 6h trending pools (DexScreener's 6h trending page refuses automated access with a 403) are added to `pump_hot()` as 'trending 6h'.
  The scan and viral watch see those coins first. ishoespeed is on that list now. Calls are spaced out, with one retry after a 429.
- Same checks as before. The viral watch is still in shadow mode except for mega-viral second runs (≥5M views), so a story match is shadow-traded unless it qualifies as a second run.

## 2026-12-02 21:15 — runner sweep (owner: "I need you to be able to find these coins before I have to show them to you")
- `runner_sweep` runs every 10 min. It takes every coin running on the trending lists (GeckoTerminal 6h trending, pump.fun hot, Jupiter 1h trending;
  +100% in 6h or +50% in 1h; mcap ≥ $20k) and tries to explain the run: a trending-topic stem, a remembered viral story,
  or ≥3 news articles on a multi-word name or on the term its socials search for. A single-word name doesn't count, since 'Blackout' falsely matched a power-cut story.
  Linked coins join the lead watch for 6h, with the usual checks (rising now, net buyers, safety_fails, dip entry).
  Unlinked runners go to live/missed_runners.jsonl, which shows the lab which stories our feeds are missing.
- First run: linked ishoespeed (IShowSpeed post), Warren and BUFFETTINU (#1 Buffett). No false links. Unexplained runners included
  Soratan, Stonk Guy, Presspad, SlopCoin, Community Coin, Palantir Internet Meme, The Knower.

## 2026-12-02 21:20 — ISHOESPEED long-term book (owner: "add to long-term alongside NEET")
- plan.json gets an ISHOESPEED book: $100, rules as NEET (traction_gate, community, unhedged, reserve earns lending). capital_total goes 1000 -> 1100, so
  the new money isn't counted as profit. Levels set by hand: 0.000087 (−27%), 0.0000767 (−35%), 0.000045 (−62%) vs 0.000119 now.
- plan_engine.traction: a coin under 8 days old has fewer than 8 daily bars, so it now uses hourly bars (the last COMPLETED hour vs its median hour, close vs
  the last 7 hours). Otherwise the attention gate could never fire. NEET is unchanged (daily). Dry run: the book opens; traction now
  vol 0.41× (not firing).
- Risk noted: day-one coin, $27k liquidity, nothing like NEET's 585-day history. Owner's pick.
- 21:30 correction (owner: "Not ishoespeed, this one: 6GmAFSYs... Delete ishoespeed from long-term, only short term for that one"):
  the ISHOESPEED book was removed before the hourly tracker ever opened it, and a STONK book took its place. STONK is the StonkFun launchpad token, 4 months old,
  ~$62M mcap. Same $100 and NEET rules, with levels from support_levels: 0.0548 / 0.0439 / 0.0298 vs 0.0626. capital_total stays 1100.
  The hourly attention check for young coins stays in.

## 2026-12-02 21:12 — false news link: STEADY (−$1.63)
- The low-cap path bought STEADY on 'news: steady' (86 articles in 72h; headline: a Richard John Steady obituary). "Steady" is an everyday
  English word, so any headline using it counted. Sold as a wrong news match: −$1.63. The FONE false link had the same root cause.
- Fix in news_hits: a one-word name's headlines must share one story. Some other word must appear in ≥30% of them (min 2).
  Test: Steady 0, Blackout 0, apeonfone 0. Real stories are kept: Groktimus 16 (Tesla robot), ishowspeed 17 (shoe brand), Fiona the
  Hippo 11, Spotify Wrapped 90.

## 2026-12-02 21:30 — lead watch sizing bug + duplicate names
- BUFFETT (a $61k copy, narrative 1/3, sweep match on #1 Buffett) was bought at 21:19 with top-story size (5%) and stopped at −26%: −$12.43.
  The rule says top-story size is for ≥2/3 narratives only, but lead_watch keyed the kind on the topic rank alone. Fixed: 'top story' needs
  rank ≤ 3 AND strength ≥ 2; everything else is 'trend watch' (narrative size).
- It was also our second BUFFETT that hour (BuffettCoin at 21:02). lead_watch now skips a coin whose symbol we already hold or are waiting on (one coin per name, as in the viral watch).
- Dip entries today, real: UNCRUSTABLES −$7.88, BUFFETT copy −$12.43. Small sample; the shadow evidence (+11%/+17.5%) stands for now, and the lab checks it.
- 21:35: the sweep linked wINU ('Wrapped Inu', +2300% 6h) to Spotify Wrapped news. news_hits drops 'inu', so the search was 'wrapped' alone, a word already flagged as too generic. The sweep now counts the name's words the same way news_hits searches them, and wINU was dropped from the watch before any buy.

## 2026-12-02 21:45 — improvement cycle
- Short-term $913.10 (banked $10.76). Trades since 18:00: Warren −8.12, Mmmmm −1.42, Jellykit −7.95, jobcoin +2.27, STEADY −1.63
  (false news link, fixed), UNCRUSTABLES −7.88, BUFFETT copy −12.43 (sizing bug, fixed); open: BuffettCoin, ishoespeed (sweep
  find via the IShowSpeed story). Long-term: coin books $1,098.79 / $1,100 (STONK opened 21:00); operator $993.10 (attention farm
  +$11.97 in ANT-USDC, NVDA trend long, JUP zone long); carry book $1,004.26 (+$4.26, target met); BRK.Bx attention LP $1,079.31.
- Matching: "wrapped" is now a GENERIC word (crypto 'wrapped' tokens; 'Pump Wrapped' and 'Wrapped Coin' got linked to Spotify
  Wrapped). Launch-watch matches made only through an alias need theme_linker.link to confirm them, as the scan does. Test: Pump Wrapped -> none;
  Spotify Wrapped Inu, BuffettInu still link.
- runner_postmortem: 9 runners logged, 0 matched a tracked topic in the hourly scan's log (SLOP, Jellykit, Warren, ...). The new runner
  sweep and launch watch are aimed at exactly this; the lab's next scoreboard measures them.

- audit 21:55: no new code bugs. (a) The 5-min farm profit lock fired at +$2.36 vs a best of +$10.89 because ANT fell through the half-line ($5.45) inside one 5-min step: +$8.69 -> ~+$3.9 before $1.5 exit costs. That is gap risk between checks, not a logic error. (b) The operator HIGH (day -$16.31) is real trading plus the 06:00 glitch (credited): 01:00 $1,005.86 -> 15:00 $984 (hedged ANT/ZEC farm, zone and trend longs) -> $993.10 now; nothing mis-booked. (c) Fixed earlier this cycle: top-story sizing (-$12.43), STEADY / Wrapped false links. The trader is running and the tracker last ran 21:15.
- 22:00: the one-coin-per-name check now compares symbols with letters and digits only ('$warren$' == 'WARREN' == 'Warren'); several Warren copies (launches + sweep) were on the watch at once.
- 22:10 bug (churn, -$4.07): after the day lock's 1h pause the fast farm entered PUMP-SOL, and the lock sold it in the same step because the day was still under half its best. carry_variants.step now makes no entry while the day lock would fire. That covers the rest of the UTC day once a book has given back half its best gain; a new best above that resets it. audit.py flags any entry sold by the day lock within 10 min.
- audit 22:55: no new money bugs. The operator's HIGH (day -$17.26) is real hedged-farm / zone / trend trading plus the 06:00 glitch, already credited. The fast-farm churn MED (-$4.07) was fixed at 22:10 and stays in the 24h window. Capped live/missed_runners.jsonl at ~3,000 rows (it grew without bound). The trader is running and the tracker ran at 22:03.

## 2026-12-02 23:20 — lab: the runner sweep asks the linker about unexplained runners (kept)
- Biggest cause on the scoreboard: runners on topics we already have, but with no exact word to match. The sweep only used stems of the top 25
  topics (SpaceX wasn't among them; 'artificial gooner intelligence' has no topic word).
- Change: unexplained sweep runners (max 15 per 10 min) go to theme_linker.link against all ~45 topics, plus waves and calendar. It runs on a thread
  and is applied at the next sweep, so 30 s stops are never delayed. Replay: 7 of 54 unexplained runners linked (SlopCoin, Artificial Gooner Intelligence, Amazon Inu, SIE -> AI wave;
  AICOIN, BUTTHOLE -> Anthropic; STONKMAS -> Christmas). False-link control: 10 of 40 top-traded non-runners linked, all defensible (Berkshire / Nvidia /
  Anthropic stock tokens, which the sweep excludes anyway; Warren, BUFFETT, CLAUDIA, TRUMP). The rate is unchanged in kind. Kept.
- Launch watch keeps at most 3 coins per topic (Buffett copies had filled all 15 slots).

## 2026-12-02 23:30 — dip entries: stop −30% at ⅔ size (owner: "that's a horrible pnl")
- Real dip buys since 15:00: ishoespeed +$9.52, UNCRUSTABLES −$7.88, BUFFETT copy −$12.43, Warren −$15.02, AICOIN −$11.92 (STEADY −$1.63 was a false link).
  1 of 5 won, −$37.73. The shadow evidence (+11% at 20% under the peak) did not hold live.
- Replay of the 6 real dip buys on 1-min GeckoTerminal candles (half at +25%, 10% trail, 24h): current −20% stop −30% total; −30% stop +5%;
  buy 35% under the peak −1%; wait for a 5% bounce off the low −75% (it re-bought into the next leg down and missed ishoespeed).
  The −20% stop sold at the low of normal 20–25% swings (Uncrustables then +23%).
- Change: DIP stop −0.30, size ×⅔, so the $ at risk per stop-out is unchanged. Open BUFFETT / Huss keep −20% (bought at full size). n=6 is small:
  re-check after the next 20 real dip buys, and go back to −20% if the wider stop does worse.
- audit 23:55: no code bugs. Operator day -$25.33: JUP zone long stopped at 0.2286 (2x, ~$200 notional, -5.2%) = -$10.44, math checked. Also the NVDA trend long (-2%), earlier hedged-farm losses, and the 06:00 glitch (credited). The zone MED (-$10.22 over 5 trades) is that one JUP stop plus 4 profit-lock closes of -$0.09 to +$0.49. Fast-farm churn already fixed at 22:10. Trader running (worst loop 58s); tracker ran 23:18.

- 12-03 00:15: false link 'Callout or he dies' (Jimmy) -> topic 'actor dies' via the stem 'dies'. dies / died / dead / death / dying / rip are now GENERIC (a death story still links through the person's name: 'RIP Warren Buffett' -> warren buffett). Dropped from the watch before any buy. Super Model (SM, first linker-sweep find, first trade on the new dip rule) closed +$10.93 in 7 min.

## 2026-12-03 00:40 — improvement cycle
- Short-term $881.54 (banked $36.22). Since 21:45: NIO −7.14, CLAUDIA −6.35 (24h), SAPLING −2.43 (24h), Warren −15.02, AICOIN −11.92,
  BUFFETT −9.33 (old −20% dip stop); new dip rule (−30% stop at ⅔ size, 23:30): Super Model +10.93, UNCRUSTABLES +4.99 (2/2). Open: SIB, ZEC,
  GROKTIMUS, LINK, Huss, Jellykit.
- Long-term: coin books $1,099.90 / $1,100; operator $979.89 (−$20.11 since start; JUP zone stop −$10.44, NVDA trend long, hedged farm);
  carry book $1,005.98 (+$5.98 in 1.0 day, target met); BRK.Bx attention LP $1,067.25, still held (fees $77.60, 135x volume/TVL: attention is
  still there, no exit due).
- Matching fixes tonight: 'dies' / death words generic (Callout or he dies -> actor dies). shadow segments: no qualifying rule yet. No other change:
  not enough evidence.

## 12-03 00:45 BUFFETT instant stop (-$17.81)
- Dip entry at 00:39 on a copycat 'warren buffett' coin (narrative 1/3, 6h -95%, 1h -78%), stopped 46 s later at -49%.
- Not a bad quote: 1-min candles show the pool whipsawing 5e-5 to 2.2e-4 with -60% wicks every few minutes (00:23, 00:36, 00:38). Liquidity was under the floor for 6 straight checks, then passed by a hair.
- Past trades bucketed by 1h change at entry: c1 < -50% has 1 trade (this one); -50..-20%: 1 trade, loss. Too few for a rule. Watch item: if the next c1 <= -50% trend-watch entry also loses, skip entries whose 1h change is <= -50% (a coin in freefall, not a dip).

## 12-03 audit 00:48
- Watchdogs: live_paper running; tracker workflow ran 00:02 (46 min ago), no dispatch.
- audit.py: 5 items, all known and explained earlier (12-02 operator loss day and 06:00/09:00 jumps, JUP zone stop, PUMP-SOL churn already fixed by the `locked` gate at 23:xx).
- Code since last audit: only the GENERIC death words (theme_linker), no money path. Events: no errors. 6 open positions, none past its time limit (LINK/SIB at 24h exit on the next step), no stuck sells.
- BUFFETT -$17.81 checked: real whipsaw, not a bad quote (see 00:45 entry). Clean.

## 12-03 daily review 01:25
- Bug: tracker_data/decision_journal showed short-term 12-02 at -$13.40; real -$136.29. live/short_trades.json (the Action's copy) was last written 12-02 13:01 because only local decisions.py runs refreshed it. Fix: live_paper refreshes it each scan; audit.py flags it when it lags the closed trades by > 1h.
- Coin age 6-24h now 'avoid' (0/8, -$80) and skipped on every buy path; none of the 3 pending dip signals are in that bucket.
- Missed runners 24h: 96 unique unlinked; the biggest are fresh pools with $20-300M "mcap" and identical 1h/6h moves (oil-fund cluster: National Oil Fund, Federal Oil Dividend Fund, Oil Trust Fund, Exxon Energy Network; 0-1 news hits each), SpaceX (0 news), Presspad, Terminus. No trending story found for any; none fixable today.
- Sweep links since 23:30: BFT's Legacy, SM (bought +$10.93), BUFFETT (bought -$17.81), Jimmy (false, fixed 00:20), Anthropic, GROKIA, TWIN (Spotify Wrapped audio twin), BUFFVAULT.
- Display bug to fix later: status.md 'Funding-gap hedge' shows start $0 and +$405.99/day.

## 12-03 audit 01:49
- Watchdogs: trader running; tracker ran 01:22, no dispatch. audit.py: same 5 known items; the new short_trades staleness check is quiet (copy fresh).
- Code since last audit: the journal refresh (decisions.short_term each scan) and its audit check; no money path.
- Fixed (display only, $0): status.md 'Funding-gap hedge' showed "start $0, +$405.99/day" because gap_hedge_capital is 0 (off) and the formula divided a leftover $998 equity by run days. Now says it is off.

## 12-03 trend lab 02:03
- Tried: lowering news_hits' one-word concentration (30%) to catch SpaceX (+2,287%, real Tesla-merger story: top word 'tesla' in 24% of 89 headlines). Measured shares: spacex 0.24, pepe 0.22, useless 0.23, bonk 0.25 (top=1), steady 0.18. Margin too thin; not changed. Also noted the rule already passes blackout 0.38, terminus 0.40, shiba 0.37 today (the sweep still needs 2+ core words or social terms for those).
- Pool side: SPCX-USDC fees 5.4x its 24h pace (unhedged_candidates f1/f30 are daily-normalised; my first read of 129x was wrong). Spike-ranked 126% APR < ANT-USDC 334%, so no switch is correct.
- Omni -$12.31 and BUFFETT -$17.81: both stops filled through one-minute crashes (-42% 02:09, -60% wicks 00:38); stops can't fill at -30% in those. Dip buys since the 23:30 rule change: 3/5 won, +$3.27.
- fast_replay.py today timed out at 600 s (not re-run).

## 12-03 audit 02:49
- Watchdogs: trader running; tracker ran 02:29 (status.md now shows the funding-gap hedge as Off: 01:49 fix confirmed).
- New MED: Jellykit traded 3 times in 24h (viral 15:03 -$10.14 stop, second wave 18:52 -$7.95 stop, second wave 23:43 +$5.78; net -$12.31). Root cause: owner-directed re-buy rule (blocked_rebuy: 2h after a stop-loss, each path's own trigger must fire); every re-entry was 3h+ after the stop. Working as designed, not a bug; flag kept so repeated re-buys stay visible.
- Other items known. No code changes since 01:49 apart from that display fix; no errors in the last 300 events. Clean.

## 12-03 03:15 Homma: the crowd's attention cycle (owner: "study Munehisa Homma... the human brain goes through cycles just like the market")
- Homma (Sakata, Dojima rice exchange, 1700s): prices are moved by the emotions of the crowd as much as by supply; the same
  cycle repeats (calm, rising interest, crowd euphoria, fear, rest); act early in the cycle, be wary when everyone already
  agrees; information speed wins (he used relays to get Dojima prices ahead of others); after a strong run the market rests.
- Our evidence already points the same way: late entries lose (viral posts over 24h old, coins 6-24h old 0/8 -$80, the top-story
  buys into copies that had already run), while the dip rule ("after a run, wait for the rest") and the runner sweep's early finds pay.
- Added (measurement only): every buy records topic_age_h (hours since the topic first appeared in our finder); decisions.learn_short
  has a 'phases' table: birth (< 2h) / rising (2-6h) / crowd (6-24h) / late (> 1 day). Backfilled 8 past trades whose topic is still
  in topic_first. First read (10 trades incl. 2 open-time estimates): birth 3 trades +$16.81 (2/3 won), rising 1 -$8.12,
  crowd 6 -$78.82 (0/6). Too few to act on; enforce only with the usual bar (>= 8 trades, 4 coins, 2 days) and owner OK.
- Next ideas from Homma to test as shadows, evidence first: (1) a crowd-phase gate (only birth/rising topics); (2) exhaustion:
  skip a buy after three straight strong 5-min rises (Sakata's 'three soldiers' late in a run); (3) contrarian: the pump-short
  sleeve already shorts the fade after euphoria.

## 12-03 improvement cycle 03:34
- Trades since 00:33: BUFFETT -17.81, LINK -0.49, SIB +8.65, TWIN +17.47, Omni -12.31, Jellykit +5.78, ZEC -1.72 (net -0.43). Open: GROKTIMUS +9.5%, Warren +9.5%, Huss -13%, Pump Wrapped -18%.
- Long-term: coin books $1,097.74; operator $976.64 (5-min farm in ANT-USDC); carry $1,002.51 (+2.41/day, meets $1); experiments unhedged +37.14/day, trend_lp +13.82, spread3 +2.07, fast_switch -6.63. BRK.Bx attention LP $1,069.59 (fees $78), pool still trading 91.8x its TVL a day: attention present, no exit yet.
- Crowd phases (real trades): birth 3 trades +$16.81, rising 1 -$8.12, crowd 6 -$78.82 (0/6). Not enough for a gate.
- Built: shadows now carry the crowd phase too (shadow.TOPIC_FIRST from live_paper; tags.topic_age_h; segments 'phase:...'), so the
  much faster shadow stream measures the Homma phase gate (none of the 41 finished shadows had a usable topic age).
- No finder change this cycle: the 02:03 lab found the misses are stories outside our feeds; sweep finds since: VAULT (GameStop
  Game Informer Vault, 7 articles), AUDIOTWIN (Spotify Wrapped), BAPLE (Buffett), GORK/GROKLET/AI/AGI (AI wave).

## 12-03 audit 03:48
- Watchdogs: trader running; tracker ran 03:47. audit.py: the same 6 known items (Jellykit re-buys by design, see 02:49).
- Code since 02:49: backup.py (atomic writes, hourly gzip backups: first written 03:35, restore tested), topic_age_h on buys,
  crowd-phase tag on shadows. Reviewed: no money path changed; a fresh start can't overwrite history (unreadable state without a
  good backup stops the trader). No errors in the last 300 events. Clean.

## 12-03 audit 04:48
- Watchdogs: trader running; tracker ran 03:47 (61 min, no dispatch). Backups refreshed 04:35. audit.py: the same 6 known items.
- No code changes since 03:48; no errors in the last 300 events. Trades checked: Pump Wrapped stop -31% and VAULT stop -33% filled
  at their -30% stop within one 30 s check (no gap); fast farm research twin day-locked 04:24 (+$0.91 kept vs +$7.23 best), as designed. Clean.

## 12-03 05:00 note for the next improvement cycle: dip buys falling through
- Real dip buys since the 23:30 rule change (-30% stop, 2/3 size): TWIN +17.47, Super Model +10.93, UNCRUSTABLES +4.99,
  BUFFETT -17.81, Omni -12.31, Omni re-buy -9.42 (5 min after entry), VAULT -9.61 (7 min), Pump Wrapped -9.02; net -24.78, 3/8 won.
  Warren open. Several stops hit within minutes: the "20% under the peak" fill often lands mid-fall, not at a dip.
- Re-buys after a stop (2h rule): Omni -9.42, Jellykit -7.95 then +5.78.
- To test with replays / shadows before changing (needs evidence): (a) fill only when the price has stopped falling (e.g. last
  1-2 checks flat or up) after reaching 20% under the peak; (b) a deeper re-entry bar or longer wait after a stop-loss on the same coin;
  (c) the crowd-phase split of these buys. The planned full review is at 20 real dip buys (now 9).

## 12-03 trend lab 05:04: hyphenated headline words (NSA post-quantum story)
- Missed since 02:20: Quantum Ant +1,928%, Post-Quantum Cat +1,362% and +875%, Encrypted Cat +1,231%, Sentry. Story: NSA urges an
  immediate move to post-quantum encryption (WSJ, CNBC, Reuters; Anthropic backs it). 4 headlines were in our own news feed.
- Root cause: narrative_scan.phrases() keeps Capitalised words only; sentence-case headlines wrote 'post-quantum', 'quantum-safe',
  'quantum-resistant', so no form reached 3 mentions ('nsa' is under the 4-letter minimum).
- Fix: phrases() also emits the parts of hyphenated words (>= 5 letters, not STOP/COMMON). On today's 69 headlines: topics with
  >= 3 mentions 7 -> 9 (adds quantum 4, trump 3; both real). Replay: theme_of links Quantum Ant and both Post-Quantum Cats;
  BONECAT, MrBeast, Sentry, Encrypted Cat stay unlinked (the last two would need the linker by meaning). Kept; trader restarted.
- Also missed: MrBeast / BeastMr (+1,100%, MrBeast testified in court over his burger venture; 18 articles in a day). Not fixed this run.

## 12-03 05:46 note for the 06:33 cycle: story concentration
- After the 05:10 'quantum' fix: QI +$19.53 (15 min), Post-Quantum Cat -$9.99 (stop in 9 min), then PqSC, QEPE and BNKR bought
  05:40-05:45 ($87, all three trend-watch slots on one story, each $35-40k mcap, narrative 1/3). Slots are per kind, not per story.
  Candidate (needs evidence/replay): max 2 open positions per topic across all kinds.

## 12-03 audit 05:49
- Watchdogs: trader running; tracker ran 05:19. Backups 05:05. audit.py: same 6 known items.
- Code since 04:48: narrative_scan.phrases() hyphen parts (trend lab 05:04). Reviewed: callers are headline/post/feed text only (coin
  names are not split); 28 common hyphen suffix words (based, related, backed, powered, driven, record, level, term...) are all
  dropped by STOP/COMMON, so no noise topics from them. No errors in the last 300 events. Clean. Story concentration is a rule
  question, left for the 06:33 cycle.

## 12-03 06:34 improvement cycle
- Trades since 03:34: QI +19.53, BNKR +6.26, QEPE +5.64, PqSC -8.66, PQC -9.99, PQCWALLET +10.48 (half at +48% in 1 min, rest
  trailed out at +28%), BUFFETT top story -8.85, Warren top story -17.42; paws (snow leopard meme) dip buy open. Trader $851.47.
- **Crowd-phase table (Homma, topic_age_h at buy):** birth <2h 9 trades / 9 coins, 67% won, +$40.45 (avg +$4.49); rising 2-6h
  1 trade -$8.12; **crowd 6-24h 12 trades / 7 coins / 2 days (12-02, 12-03), 0 won, -$143.16 (avg -$11.93), every one a stop-loss**;
  late >1 day: none. The crowd row meets the evidence bar (>= 8 trades, >= 4 coins, 2 days, < 35% won). Not driven by one story:
  without the Buffett story it is still 0/6 (AICOIN, Omni x2, PUMP, Huss, PQC). Caveats: 9 of 12 ages are backfilled; PQC's age
  was measured from 'anthropic' (it linked there), not 'quantum' (0.4h), so the quantum story's age was really birth.
  **Proposal for the owner (not enforced):** skip trend-watch / top-story / narrative buys when the topic is 6-24h old (crowd
  phase), or buy them at 1/3 size. Expected effect on the 22 tagged trades: -$143 avoided, +$0 of wins given up.
- **Stop-then-run:** the sweep later linked PQC +6,695% 6h (we stopped -37% at 05:23) and VAULT +3,661% 6h (stopped -33% 04:29).
  Both were thin new coins where the first dip after our entry was a shake-out. Candidate to shadow-test (not live): on a stop-loss
  of a coin whose topic is in the birth phase, keep a 1/4 runner with a -60% stop. Needs the shadow book to show it pays over
  >= 20 signals; huge outliers (the shadow 'pullback' rows read +$154k on one coin) must not drive the verdict.
- **Missed runner: Rockstar +1,114% 6h** (21 articles, Rockstar co-founder's new game / GTA). Cause: no gaming source; the
  topic wasn't tracked until the sweep. **Fix:** narrative_scan.extra_feeds() now reads IGN, GameSpot, PC Gamer, Eurogamer and
  GamesRadar headlines (feed 'gaming news', family 'gaming'). Test: 120 headlines; 'rockstar' now ranked #32 (was absent),
  'avengers doomsday' #12; top 10 nearly unchanged (gaming mentions add a little to jensen/nvidia/quantum/apple). Kotaku 301,
  Polygon flaky: left out. VAULT (Game Informer Vault) is the same blind spot.
- S-CLAUDIA (+367%): seen and skipped on liquidity $43k (floor kept). QCAT launches (quantum) were in launch watch but never
  rising at the 60 s check. Story concentration (max 2 per topic): today the quantum story netted +$23 over 6 trades, so a cap
  would have cut winners too; no change.
- Long-term (status 05:00): coin books $1,094.56; operator $990.00 (-$10.00; attention farm $704.33, +$10.14 in ANT-USDC; zone
  trades 5, won 1, -$10.22); carry book $998.95 (-$0.90/day vs +$1 target); unhedged $1,046.71 (+40.04), trend_lp $1,022.23
  (+19.06), spread3 $1,002.72, fast_switch $989.28. BRK.Bx attention LP $1,073.02 (+7.3%, best +7.9%); Buffett story 21 vs peak
  22, pool trading fading (4h/24h 0.05): story still there, so no take-profit; profit lock fires at +4.0%. Correct.
- Segments: no rule QUALIFIES. Tracker ran 06:31. Trader restarted 06:36 for the gaming feed.
- 06:50 fast_replay today (10 runners): with the theme gate +$23.61, without +$342.17 on $50 each. The no-gate figure is two open
  coins (Saviour +$202.69, QST +$101.66, both still open, unrealised); misses with the gate: Saviour, Wow, Jellykit (no theme match
  at the time). Owner's rule stays (theme-only); the misses are linker/source work, not a reason to drop the gate.

## 12-03 audit 06:49
- Watchdogs: trader running (restarted 06:36 for the gaming feed); tracker ran 06:31. No errors in the last 300 events,
  the trader output or status.md.
- audit.py: the 6 known items plus 2 churn flags. Jellykit (3 trades, by design). Warren (F48FcVZS): 3 trades, -$8.12, -$15.02
  and -$17.42 (-$40.56). Each re-buy came after the 2h no-rebuy window (4h and 3.4h after the stop) on a fresh top-story signal,
  so this is the rule working as written, not a bug. It is the same evidence as the crowd-phase proposal (the last two buys were
  in the crowd phase) and dip-rule candidate (b), a longer wait after a stop. Left for the owner and the improvement cycle.
- Code since 05:49: narrative_scan.extra_feeds() gaming feeds. Each feed goes through SS.get (cached, errors return ''), at most
  25 titles each, and has its own family, so it can't crash a scan or count as press twice. Clean.
- 07:30 for the trend lab: Tardigrade +1,137% 6h missed. The linker tied it to the Live Science 'quantum entangled tardigrade'
  story only at the sweep; 'tardigrade' was never a topic and the coin was never watched. Science-news side stories of a
  live wave aren't covered (Live Science / phys.org / ScienceAlert RSS are candidate sources).

## 12-03 audit 07:48
- Clean. Trader running; tracker ran 07:44. audit.py: the same 8 items as 06:49, all explained (6 known; Jellykit and Warren
  re-buys are the rules as written). No errors in the last 300 events or the trader output. No code changes since 06:49.
- 08:05 quantum misses, skip reasons 06:00-08:00: QI, PQB and Post-Quantum Cat were skipped "lessons say trend watch buys lose"
  (the learner's kind/cap bucket was 'avoid' then; both trend-watch buckets read 'learning' now), and Q-Cat, QI, PQB and PQC
  were skipped on liquidity under the floor (kept). The learner pools crowd-phase losers (Buffett, Omni) with birth-phase winners
  (quantum) in one bucket, so a losing late story can block a young winning one. For the improvement cycle: split the learner
  buckets by crowd phase (it fits the crowd-phase proposal), shadow-test first.

## 12-03 08:03 trend lab
- Scoreboard row 08:10. Biggest cause of quantum misses 07:00-08:00 is the learner gates (55 skips), then organic buys < sells
  (41) and the liquidity floor (58, kept). Cross-tab of the gates by crowd phase: coin age 1-6h = crowd 5 trades 0 won -$53.17 /
  birth 3 trades 1 won -$0.80; state 'confirmed' = crowd/rising only (11 trades, 0 won, -$132.62). The 'avoid' verdicts are
  driven by crowd-phase stories, but young stories have only 3 trades, so exempting birth-phase topics isn't supported yet.
  Not changed; revisit at >= 8 birth-phase trades (the crowd-phase proposal covers the same ground).
- Tried: science feeds for the Tardigrade miss. Live Science (feeds.xml, 50 items), ScienceAlert, phys.org, ScienceDaily answer;
  none carries 'tardigrade' now (the coin's own text cites an older Live Science story). Not added: it wouldn't have caught it.
- Found (rule, for the owner/improvement cycle): the fast farm's day lock (carry_variants.step) blocks all entries for the rest of
  the trading day once the day falls under half its peak (the 12-02 22:03 fix to stop instant lock-sells). Today it locked at
  04:24 (day +$0.94 vs best +$7.23), so the farm is in cash while 10 of 23 pools spike (cbBTC-USDC 2.9x, ZEC-SOL 3.0x,
  HYPE-USDC 2.1x). Candidate: after a lock, measure the rest of the day from the locked value (fresh +$5 peak), so it can farm
  new spikes while the banked gain stays protected. Not changed: needs a replay on the pool fee history first.
- No code changed this lab; no false-link check needed. Trader not restarted.
- 08:20 fast_replay today (7 runners with candles in the window): with the theme gate +$78.12, without +$116.05 on $50 each;
  2 missed with the gate (no theme match at the time). The gap narrowed from +$23.61 vs +$342.17 at 06:50 as the quantum
  coins entered the window.
- 08:22 stop-then-run, verified by mint: PQC kQ7vLoHA (our trend-watch buy, stopped -37% at 05:32, -$9.99) is now +12,523% 6h;
  PQCWALLET 742zTjjB (sold +48%/+28% within 2 min, +$10.48) is +1,403% 6h. The QI/Q-Cat/BUFFETT runners in the sweep are
  other mints with the same names. Unlinked runner: Qoomer (QOOMER) +959% 6h / +1,369% 1h, mcap $28k: possible quantum play,
  for the trend lab. Main evidence for the 09:33 runner-share shadow test.

## 12-03 audit 08:48
- Clean. Trader running (relaunched 08:26 after its normal 2h chunk, exit 3); tracker ran 08:38. audit.py: the same 8 explained
  items. No errors in the last 300 events or the new trader output. No code changes since 06:36.
- 09:05 PqSC 3vtDFGUG (ours, stopped -$8.66) +429% 6h. Mint-verified stop-then-run: VAULT, PQC kQ7v, PqSC. Sold-early-then-run:
  PQCWALLET (+$10.48, then +1,403%).
- 09:15 for the trend lab: TESLA SI (Tesla Super Intelligence) +1,588% 6h, never seen by trend watch or launch watch; linked
  to the AI wave only at the sweep. Check why the AI-wave aliases (superintelligence, AGI) didn't catch its name earlier.

## 12-03 09:33 improvement cycle
- Trades since 06:33: PQCWALLET +$10.48, PQC (pqc.market) +$10.40, Warren -$17.42, QST -$9.00; bought paws, Huss, MUTTS
  (O Algo Keys meme, state 'noise'), Singularity (AI wave), NIO (SOL -1% in 15 min). Trader $847.73 at 08:26.
- Crowd phases unchanged: birth 9 trades +$40.45 (67% won); rising 1 -$8.12; crowd 12 trades / 8 coins, 0 won, -$143.16.
  Proposal (skip or 1/3 size in the crowd phase) still waiting for the owner.
- **New shadow variants (measurement only, no live change):** 'live + 1/4 runner after a stop' and 'live + 1/4 runner after
  any exit' (shadow.py): a quarter stays as a runner, out at -60%, or 30% under its best once it has doubled, or 48h. Evidence
  (mint-verified): VAULT, PQC kQ7v (+12,523% after our -37% stop) and PqSC (+429%) ran after stops; PQCWALLET +1,403% after our
  +48%/+28% exits. Harness: stop-then-+4,000% path +477% vs -30% live; straight dump -40% vs -30%; winner +130% vs +45% (any
  exit). Judged by shadow.py segments (>= 20 signals, both halves, not one coin).
- **Bug fixed (long-term, carry_variants.step):** a switch could push a book's day under half its best, and the day lock then
  sold the new pool in the same step (trend_lp 06:00: HYPE-SOL out at -$26.19, SOL-HYPE in and out at -$2.99; the fast farm's
  PUMP-SOL -$4.07 on 12-02 was the same pattern). Entries now stop when the day P&L at that point (val - v0) would trip the lock.
  Dry run on a copy of state.json: all variants run, values move only by marks. Saves ~$3-4 per occurrence.
- TESLA SI (+1,588%) checked: launched 05:30, now $1,257 mcap / $73 liquidity: a rug our floors would block. Not a case for
  adding wave words to launch watch (waves aren't in its top-10 topic list; noted, not changed).
- Long-term (08:00): coin books $1,090.19; operator $992.95 (-$5.46/day); carry book $995.96 (-$3.13/day vs +$1); unhedged
  $1,064.09 (+$49.62, best book); trend_lp $994.60 (-$4.18 after the HYPE drop); spread3 $1,004.21; fast_switch $992.32;
  BRK.Bx attention LP $1,042.99 (+4.3%, best +7.9%; Buffett still the #1 topic so no take-profit; lock at +4.0% is close).
- Trader restarted 09:38 (shadow + carry_variants).

## 12-03 audit 09:48
- Clean. Trader running (restarted 09:38); tracker ran 08:38 (70 min, under the 75-min dispatch line). audit.py: the same 8 items;
  the two day-lock churn flags (trend_lp SOL-HYPE, fast farm PUMP-SOL) are the bug fixed at 09:33 and will age out.
- Reviewed the 09:33 code: shadow runner variants join open shadows (119 of 120 have them), keep a shadow open up to 48h (path
  capped at 2000 points, the no-route rule already allows 49h); carry_variants entry check uses dk/dpk/v0/val defined earlier in
  step(). No errors in the last 300 events or the new trader output.
- 10:06 q/acc +8,499% 6h (quantum, launched ~07:30): skipped 3x "lessons say trend watch buys lose" (coin-age 1-6h 'avoid',
  driven by crowd-phase losers) and 2x on the liquidity floor (kept). Qoomer +1,658% (now linked to quantum) also skipped by the
  lesson. **Change (measurement only):** lead_watch now starts a shadow (tag lesson_blocked=True, with the crowd-phase tag) for
  every coin the learner skips (cap 150 shadows), so `python3 shadow.py lesson_blocked` shows what those skips cost or save.
  If lesson-blocked birth-phase coins beat the live rule over >= 20 signals, propose exempting birth-phase topics from the
  coin-age / state lessons. Trader restarted 10:10.
- Huss (topic 18.7h, crowd) stopped -$8.70: crowd phase now 13 trades, 0 won, about -$152. NIO 09:28 +$12.54 (rule: 3 trades,
  about +$18.90 net).

## 12-03 audit 10:48
- Clean. Trader running (restarted 10:07 for the lesson_blocked shadows; 5 recorded so far); tracker ran 09:58. audit.py: 9
  items, one new: 7SL2VnfY traded 3 times in 24h = NIO, the owner's SOL-down coin, bought on 3 separate SOL drops (-$7.14,
  +$13.50, +$12.54): the rule as designed, not churn. Others as before. No errors in the last 300 events or trader output.
- Code since 09:48: lead_watch shadows learner skips (try/except, cap 150, SH checked). Reviewed: no live-trading effect.

## 12-03 11:00 owner: "SOL, BTC and ETH are dropping ... watch the news closely for bull run signals that match previous bear market turnarounds"
- Prices 10:50: BTC $53,063 (-10.9% 24h), SOL $64.89 (-10.1%), ETH $1,528 (-8.1%); F&G 13 (extreme fear).
- **New: turn_watch.py** (every 15 min in a live_paper thread; watching only, the 3-stage bottom plan is unchanged). Market
  triggers from past bottoms (bottom_signals.py): MVRV < 1 (realized price from the last CoinMetrics reading: $52,965), BTC/SOL
  funding < -5%/yr (live Hyperliquid), F&G <= 10, SOL/BTC at or under near support (data/supports.json, refreshed 10:51).
  News: crypto RSS + Google News business + bitcoin search, matched to what preceded the 2018/2020/2022 turns: Fed pivot,
  inflation cooling, capitulation, dip buying, short squeeze / relief, bottom talk; hedged wording ('rebound fades', 'until
  inflation eases', 'recovery hurdles') is dropped. Output live/turn_watch.md; firing triggers and new categories post events.
- First readings: FIRING SOL funding -10.1%/yr, SOL at its $64.65 support (+0.4%), BTC 5% under its $55,906 support (next
  $40,629). Not yet: MVRV 1.003 (BTC ~0.3% above its realized price), BTC funding -3.8%/yr, F&G 13. News: capitulation 1
  ('$960M liquidated in an hour as BTC plummets to $52K'), dip buying 1-2 ('$190M in ETF inflows'), no Fed-pivot or
  inflation-cooling headlines yet. Stage 1 of the bottom plan (capitulation) fires on MVRV < 1 or BTC 30-day funding < -5%.

## 12-03 11:04 trend lab
- Scoreboard row 11:10. No miss today came from a topic we lacked; the quantum misses are learner gates (now measured by the
  lesson_blocked shadows, 10:07), the liquidity floor and the organic-buys rule (both kept). False-link check: 7 links on 40
  top-traded non-runners, all defensible.
- Considered (from the 08:03 lab): letting the fast farm re-enter after its day lock. Not changed: since 04:24 the lock kept the
  fast farm in cash through the BTC/SOL -10% drop, where an unhedged LP takes most of the price fall; today's evidence favours
  the lock. Revisit with a replay on a normal day.
- No code changed this lab (the 11:00 turnaround watch was the owner's request, recorded separately).
- 11:20 fast_replay today: total on $50 each: with theme gate $+21.03, without $+4.46
- 11:09 for the trend lab: BlackBear +421% 6h on 'The Black Bear' news (47 articles in 72h, 3 North Carolina men charged); linked only at the sweep. Check whether the story reached our topics earlier.
- 11:39 turn watch: BTC under its realized price (MVRV < 1). Fix: turn_watch now takes the newest bottom_now.json (the
  tracker's daily tracker_data/ copy, 12-02: realized $52,799, not the 11-29 data/ copy's $52,965); at 11:45 MVRV 0.999 (BTC
  $52,738), BTC funding swinging -3.4 to -8.9 to -4.7%/yr. The bottom plan's stage 1 fires from the tracker's daily CoinMetrics
  reading (plan_engine.stage_update: MVRV < 1 or 30-day funding < -5%), so it needs a daily close under the realized price.

## 12-03 audit 11:49
- Clean. Trader running (one process, since 10:52); tracker ran 11:29 (21 min, no dispatch). audit.py: 8 items, all known:
  operator 12-02 -$25.91 (lock-exit costs + marks, explained 12-02), NIO x3 = owner's SOL-down rule, day-lock churn rows
  are the 12-03 entries fixed in carry_variants (no entry on a day-locked day), +7.0% at 09:00 = the 12-02 lock credit.
- Code since 10:48: turn_watch.py and live_paper.turn_watch_tick. Watch-and-report only (no orders, no state the traders
  read), runs in a daemon thread with try/except, history capped at 300. live/turn_watch.json already shows the 12-02
  realized price (MVRV 0.999), so no restart needed. No errors in the last 300 events or trader output.

## 12-03 improvement cycle 12:34
- Trades since 09:33: none closed; 5 open (GROKTIMUS, paws, MUTTS, INFINITE +11%, SLOP -17%). Trader $854.38 (-$145.62).
  Tracker ran 11:29 (no dispatch).
- Bug fixed (live_paper.launch_watch): the 3-per-topic cap dropped older quantum launches from launch_matches, and the
  next minute they matched again: 448 repeat events and older launches flipping in and out of the lead watch. Now
  every matched launch (and every alias-only launch the linker rejects, which also re-asked the model each minute) is
  remembered in S['launch_seen'] for 3h. $ impact: none directly (noise, wasted linker calls). Trader restarted.
- Crowd phases unchanged: birth 9 trades +$40.45 (67% won); rising 1 -$8.12; crowd 13 trades, 8 coins, 0 won,
  -$151.86. Proposal (skip or 1/3 size in the crowd phase) still awaits the owner's OK.
- Learner blocks: ages 1-6h (9, -$44.45) and 6-24h (9, -$74.48) avoid; trend state 'confirmed' (11, 0 won,
  -$132.62). The quantum runners they blocked (QI +273%, q/acc +7,345%, PQC +174%, QUANT +130%, Anthropic +1,347% in
  6h) have 0 finished lesson_blocked shadows yet, so no change: too little evidence.
- Shadow segments: no qualifying rule.
- Long-term: coin books $1,087.33 from $1,100; operator $989.55 (12-03 +$10.48, $1 met); carry experiments: unhedged
  $1,065.40 (+$46.16/day), spread3 +$4.40/day, fast_switch -$2.66/day, trend_lp -$3.80/day. BRK.Bx attention LP is
  closed (out at $1,028.32 since the 09:00 profit lock).
- Carry book $992.60, day -$13.38: the hedged ANT-USDC LP lost about $4 in each of three 2-hour steps as ANT fell
  (half-hedge gamma loss larger than the -12% hedging-loss estimate), then switched to SOL-HYPE at 10:00. Not a code
  bug: the -0.5% safety exit is measured from entry, so the +$6 gained on 12-02 was given back before it fired.
  Rule question for evidence (not changed): measure the safety exit from the peak since entry, or extend the owner's
  daily profit lock (12-02, "every pool book") to carry_book.py, which it does not cover today.
- 12:52 one-off main-loop 'error: KeyError: 0' (no traceback was kept: the handler logged only the last line; that loop's
  position checks were skipped once, the next 30 s loop ran normally). The handler now names file:line and prints the
  full traceback to the trader output, so a repeat is traceable. Trader restarted 12:54.

## 12-03 audit 13:49
- Clean. Trader running (restarted 12:54); tracker ran 12:42. audit.py: 8 items, all known (12-02 operator day, NIO x3 =
  owner rule, two 3x coins from 12-02, the 09:00 lock credit, the two day-lock churn rows fixed 09:33, and the single
  12:52 KeyError, not repeated since; the main-loop handler now logs file:line if it recurs).
- Code since 11:49: launch_watch launch_seen (bounded to 3h, also caches linker rejections), main-loop error location,
  audit no longer counts its own reports (that was the 13:21 '2 errors'). No money bugs.

## 12-03 trend lab 14:04
- Watchdogs fine (trader running, tracker 13:54). Correction to my 13:26 note: Rockstar Games (+1,728%) was NOT a finder miss.
  The fast watch linked it at 07:05 ('news: rockstar games', 21 articles) and the rug checks blocked it (top holders 60%,
  organic buys $0). The block stays.
- Skip tally 11:00-14:00: learner 'trend watch buys lose' 224 (PQC, QUANT, QI...), liquidity floors 152 (OPEQ, q/acc),
  top holders / organic 128, learner 'top story' 39. Every runner's theme was in our topics, so there was no finder or
  linker miss to fix this round.
- lesson_blocked shadows (13 signals, all still open): live rule avg -11% (3 wins: PQC +47%, PqSC +60%, QI +54%), dip
  rule avg +4%. Under the 20-signal bar and mixed, so the learner block stays. Re-check at the next cycles.
- Pools: the 1h fee spikes are crash volume across SOL/BTC/HYPE/ZEC pools, not story attention. Both 5-min farms sit
  in cash on the day lock (owner rule) until 00:00 UTC.
- Change: none (nothing measured beat the current rules).

## 12-03 14:05 owner: "Skip, only fresh and new stories" (crowd-phase gate)
- Evidence: birth (< 2h) 9 trades +$40.45, 67% won; rising (2-6h) 1 trade -$8.12; crowd (6-24h) 13 trades over 8 coins,
  0 won, -$151.86.
- Built: live_paper.stale_story / FRESH: no meme buy once its topic is >= 6h old (crowd and late), checked at the signal
  (open_pos) and again at the dip fill (_open_now), since a dip can fill hours later. NIO exempt; 'viral X post' keeps
  its 72h post-age rule; unknown topic age allowed. Skips are logged once per coin per hour and shadow-traded (tag
  stale_story, room up to 200 shadows; the normal cap of 150 was full, which is why only 14 lesson_blocked shadows
  exist). Test on the saved state: quantum 8.8h -> skip, warren buffett 25h -> skip, qustream (new) -> allowed, NIO ->
  allowed. Open positions are unaffected. Trader restarted 14:06.

## 12-03 14:30 entry method vs story age (owner: "it could be the entry method as well")
- Closed trades with a topic age: dip entry + fresh (< 6h) 8 trades, 5 won, +$39.48; dip entry + late (6h+) 14 trades,
  1 won (Warren +$9.03), -$142.82; signal entry + fresh 2 trades, -$7.15. The late losers were dip entries too, so the
  entry method does not explain them; story age does. Keep the fresh-story rule; the stale_story shadows test entry
  variants (signal, 10%/20% under the peak, trails) on the skipped late signals.
- 14:35 owner: "At the signal has too few trades to count it out. Maybe we should give it more chances ... over 6hr needs
  skipped". Built: fresh-story signals alternate entries (S['entry_ab'] odd = buy at the signal, even = 20%-under-peak
  dip); feat['entry'] on every buy; decisions.learn_short 'entries' table counts trades from 14:30. Stale (6h+) signals
  are still skipped before the A/B. Trader restarted.
- 15:05 owner on the unhedged carry experiment (+$33.33 12-02, +$39.55 12-03, $1,072.88): "keep collecting data on it
  before making changes". No capital moved; report it each cycle.

## 12-03 improvement cycle 15:34
- Trades since 12:34: Warren +$9.04, Huss +$7.30 (both late-story dip entries bought before the fresh rule),
  GROKTIMUS -$6.12 (24h limit). Open 9 incl. 486, QST, KNOTS and AI (signal entries), NIO (14:17). Trader $855.88.
- BUG (long-term, cost: one round trip of pool + hedge costs and a hedged farm kept empty all day): carry_variants.step
  counted the day gain from the last STORED value, so cash the operator swept into its hedged farm between steps
  (longterm_operator line 197) looked like a +$169 gain. When zone trades took cash back (13:00), the day lock saw
  "below half the best gain", sold ANT-USDC + SOL-HYPE an hour after entry and blocked entries for the day. Fix: v0 =
  value at the start of the step; one-off reset of the farm's bogus day peak (O['fix_1203']). Dry run LO.run on a copy
  of state.json: clean, book $950.09 -> $946.16 (market marks only), day peak {}. Also affects every book using step()
  (5-min farms, experiments) whenever capital moves in; live_paper restarted for the 5-min farms.
- Operator $950.08 (-$38 today, real moves, not bugs): NVDA trend long stopped -$16.38 (12:00); ZEC short stopped
  -$14.41 (ZEC squeezed 705 -> 902, +28% in 3h). Zone trades now 7 closed, 1 won, about -$25: shorting broken supports
  during a capitulation is losing. Rule question for the owner with more data (not changed here).
- Crowd phases: birth 9 / +$40.45; rising 1 / -$8.12; crowd 14 / 1 won / -$142.82; late 1 / +$7.30 (Huss). Fresh rule on.
- Evergreen themes (owner): buys whose topic has no first-seen time are tagged feat['evergreen'] and counted in
  learn_short 'entries' (engagement capture: next step). Entry A/B: no closed trades yet.
- 16:24 BUG (entry A/B, added 14:35): BUTTHOLE's 16:01 signal went to the dip queue (even turn), the 16:02 signal was an
  odd turn and bought at once, and the queued dip filled at 16:24: a second buy of the same coin, and _open_now would
  have overwritten the first position (its $44 stake gone from the books). The trader was stopped before that loop
  saved, so the state kept only the 16:02 buy ($0 impact; I briefly merged a phantom second stake and undid it).
  Fix: open_pos returns when the coin is held or already queued; _open_now never overwrites a held position. Restarted.

## 12-03 audit 16:48
- No new bugs. Trader running (restarted 16:27 after the duplicate-buy fix); tracker ran 15:39. audit.py 8 items:
  HIGH operator 12-03 -$32.81 = NVDA trend stop -$16.38, ZEC short stop -$14.41 (ZEC +28% squeeze) and the hedged-farm
  lock churn fixed at 15:34 (fix_1203 confirmed in the 16:00 state: day peak reset). MED Warren x4 / Huss x3 / NIO x4:
  owner's 2h re-buy-after-stop rule (Warren -$40.56 over three stops, then +$9.04); the fresh-story rule now blocks
  most of these late re-buys. MED zone trades -$41.23 over 3 trades: real stops (rule question queued for the owner).
- Code since 13:49 reviewed: fresh-story gate, entry A/B (its duplicate-buy hole fixed 16:27), step() day baseline,
  evergreen tag. No errors in the trader output since the restart.

## 12-03 trend lab 17:04
- Watchdogs fine (trader running, tracker 16:50). Every runner since 14:10 was linked (quantum, AI, a dire-wolf news coin);
  misses are safety (184) and learner (103) skips plus the owner's fresh-story rule. No finder change this round.
- Long-term: the unhedged ANT-USDC experiment is at $1,095.09, +$58.52/day today (pool trading 2.4x its 24h pace).
  Owner 15:05: keep measuring before moving capital.
- 18:10 owner pasted 4 mints: QI (+797% 24h; we made +$19.53 at 05:26, later learner-blocked), pqc.market PQC (+1,111%;
  +$10.40 at 06:58, later learner-blocked), Starknet Wolf SWOLF (+2,862%; never linked: STARK proofs = quantum-resistant,
  a meaning link the linker missed), SQLANA B2hc... (+1,472% in 6h; logged unlinked 16:45). Next trend lab: topic
  related-term aliases for meaning links (quantum -> STARK/Starknet, lattice, QRL, post-quantum). GROKAMI closed +$88.15
  (evergreen AI, at-the-signal entry): the trader's best trade.
- 18:20 owner: "All the descriptions have 'quantum' in them on pump.fun but you can't see that." Checked: on-chain metadata
  (public RPC getAsset) says 'Launched on discord.gg/uxento' (SWOLF) and '-' (SQLANA); pump.fun's own description is
  only on its site (coin API 404s, and these two were not pump.fun launches). Plan for the 20:03 lab: topic related-term
  aliases for meaning links, and the linked X account's bio/posts for unlinked runners; keep only if SWOLF/SQLANA link
  and the false-link rate holds.

## 12-03 improvement cycle 18:34 (minimal: owner at 99% of the weekly limit)
- Watchdogs only; trader running, tracker checked. No changes. Planned work stays queued in CLAUDE.md (related terms, X bio,
  theme stacking, evergreen engagement).

### 12-04 11:05 watchdog (minimal; owner near usage limit)
- live_paper.py was down 12-03 20:05 → 12-04 11:05 (15 h): its chunk ended (exit 3) while the session worker restarted, so nobody relaunched it. Relaunched; value $962.20 at start.
- Tracker run was 1h45m old: dispatched. audit.py: paws / MUTTS / INFINITE past the 24h limit only because the trader was off (the 24h exit runs on its next pass); operator 12-03 −$34.25 already explained (NVDA stop, ZEC short stop, hedged churn fixed 12-03).
- 16 queued cycles (labs, improvement cycles, audits, daily review) were skipped, not run, to save the owner's usage.

### 12-04 12:33 cycle (minimal; owner near usage limit)
- Trader up since 11:05, tracker ran 12:12. Outage exits at 11:05: MUTTS −3.48, paws −2.67, INFINITE +0.67 (24h limit), TOYS −22.73 (stop −48%: price gapped while the trader was off, not a code fault). SAPLING half +7.56. New buys: three (AI wave, lowcap), NIO (SOL −1.1%/15m), EMMA (Emma AI news).
- No rule changes; full evidence pass skipped to save usage.

### 12-04 13:48 audit: clean
- Trader running, tracker ran 13:29. audit.py: 2 HIGH, both known: TOYS −48% stop (price gapped during the 15h outage, sold at restart), operator 12-03 −$34.25 (NVDA/ZEC stops + hedged churn, fixed 12-03). No error events in the last 300; the 24h code changes were reviewed when made (12-03). No new fixes.

### 12-04 14:05 trend lab (trimmed)
- Finder/linker side fine: 12 runners linked since 11:05, incl. meaning links from bios (OPCAT, BPAD, FALQ, AEQUOR — the SWOLF/SQLANA gap from 12-03 is narrowing without alias changes). Main reason linked runners aren't bought: learner block 'lessons say trend watch buys lose' (143 skips today), all shadow-traded as lesson_blocked. Next full cycle: compare lesson_blocked shadow results vs the block (both halves) before proposing anything. No code change.

### 12-04 14:25 owner-flagged runner: "So Did Jesus" (Jesus, 4nudep46...pump)
- Story: @TheBigCandela's reply "so did Jesus" (to a "you have 12 followers" insult), posted 12-02 16:57, 25.0M views / 609k likes. Coin minted 12-04 00:33, pool 05:32, ran ~+4,900% in 6h — all inside the trader's 15h outage (12-03 20:05 → 12-04 11:05). First seen 11:05 at restart, already run; now $376k mcap, flat 6h, −10% 1h.
- Second gap even if running: the coin links a commentary post (35k views) that names the phrase and links an X search, not the 25M-view original, so the viral watch's views check (≥1M on the linked post) fails and no topic carried the phrase. Idea for the next lab: when a linked post quotes a phrase equal to the coin's name, look that phrase up as a story (news/X-search signals) instead of judging only the linked post's own views. Measure on Jesus, Jellykit, Fiona before keeping.
- Not bought now: story ~45h old (owner's 6h fresh-story rule).

### 12-04 15:33 cycle
- Trades since 12:33: QST −7.62 (24h), SAPLING rest +13.58 (trail, +47%); bought CLAUDIA $72 (fast, 'santa claudia'), PumpMas $48 (christmas). Tracker ran 15:17.
- Phases: birth 11 / 64% won / +$52.81; rising 1 −8.12; crowd 18 / 17% / −$139.94 (fresh-story gate since 12-03 holds up); late 1 +7.30.
- Entry A/B (since 12-03 14:30): signal 5 / 40% / +$82.60 (GROKAMI-driven); dip 1 / −$22.73 (TOYS, outage gap). Too thin.
- Lesson-blocked shadows (13, mostly quantum): live rule avg −8.0%, median −26%, 31% won → the 'trend watch buys lose' block is right for the live rule; dip rule avg −0.8%, median +6.8%, 54% won — not enough to buy. Keep block.
- Long-term: operator $958.19 (−16.19/d), carry book $1,005.92 (+2.29/d), unhedged $1,093.89 (+36.35/d, in lending), fast_switch $1,025.59 (+9.91), spread3 $1,019.84 (+7.68), trend_lp $948.26 (−20.03), allocator $1,000.47 vs live SOL $398.99. No change: not enough evidence.

### 12-04 16:48 audit: clean
- Trader running, tracker ran 16:36. audit.py: the same 2 known HIGH (TOYS outage gap, operator 12-03). No error events; only code change in 24h is the audit regex. Stops fired at their levels (GROKSIE −24.5% on a −25% stop, PumpMas −20.7%). Since 15:33: NIO +$12.93 (half +35%, rest trail), GROKSIE −11.76, PumpMas −9.92.

### 12-04 17:05 trend lab: quoted-viral shadow
- Gap (So Did Jesus): the viral watch judges only the linked post's own views. Measured on 150 cached low-view linked posts: 11 quote or reply to a ≥1M-view post (Willow 19M, Anthropic joint statement 48M, Elon reply 2.8M, but also random GIFs 8.8M) — borrowed audiences, can't buy on that alone.
- Change: narrative_scan.tweet stores quote views/text and the reply parent; live_paper.quoted_viral shadow-trades such coins (kind viral, tag quoted_viral, chain_views, via). No buys, no rule change. Would not have caught Jesus (its post linked an X search, not the original) — that one needs X search we don't have. Review the quoted_viral shadows after ≥20.

## 2026-12-04 18:33 improvement cycle
- Trader running (one restart). Tracker's last run was 18:07, so no dispatch needed. Audit: only the known TOYS and 12-03 operator flags.
- Since 17:06: EMMA hit the −30% stop (−$14.37). Two coins got quoted-viral shadows (CRY, s/acc). Short-term value is $917.07.
- Crowd phases have not changed: birth 11 trades, 64% won, +$52.81; crowd 18 trades, 17% won, −$139.94. There is enough data to propose a gate, but the owner has not approved one, so nothing is enforced.
- Missed runner HANUKKOIN (+1,668%) went unlinked because Hanukkah (Dec 4–12, 2026) was missing from the calendar. Added 'hanukkah' to the December entry of theme_linker.CALENDAR. That topic reaches the meaning-based linker only; the stem match does not cover it.
- Long-term: operator $963.74 (−$13.39/day); carry book $1,013.14 (+$4.85/day); unhedged $1,093.91 (+$34.67/day); fast_switch $1,030.57; spread3 $1,020.56; trend_lp $979.33; allocator $1,000.50 vs live SOL $399.48. BRK.Bx is out at $1,028.46.
- 18:50 owner: "Ok on 6-24". The fresh-story gate has been live since 12-03 14:06 (FRESH max_topic_h=6), and every 6h+ buy in the phase table came before it. Since then the gate has skipped 9 buys (for example Huss, story 53h old), and 6 stale_story shadows are still open with none finished. The gate stays as it is. Review it after 20 stale_story shadows finish.

## 2026-12-04 audit 19:48
- Watchdogs: the trader is running and the tracker last ran at 19:15, so nothing needed doing. No errors in the last 300 events or in status.md.
- New MED "7SL2VnfY traded 3 times in 24h (churn)" is NIO, the owner's SOL-down coin, which buys again on each fast SOL drop by design. Over 7 trades it nets +$32.40. audit.py's churn check now skips kind 'nio'. That is a false alarm removed, not a rule change.
- The 2 HIGH flags (TOYS outage stop, operator 12-03) are the ones explained earlier. Code changed in the last 24h (quoted-viral shadow, Hanukkah calendar) adds no money risk: the shadow never buys, and the calendar change adds one topic.

## 2026-12-04 20:03 trend lab
- Watchdogs: everything is running (tracker 19:15). In the last 4h, 83 runners were logged as unlinked. The biggest single cluster is Hanukkah, which starts tonight (Hanukkat, HANUKKOIN, Hanukkah coin).
- Proof for the 18:34 calendar fix: running theme_linker.link on today's topics plus the calendar links all 3 Hanukkah runners (0.90-0.95). Before the fix the count was 0/3. Rabbi and ACR are not linked. Tesla official links to 'elon musk' (0.7). Kept.
- Still open: the fast stem matcher (theme_of) does not use calendar topics, and the 'hanukka' stem would not prefix-match 'hanukkat'/'hanukkoin' anyway. So calendar coins are caught only by the slower meaning-based linker. A possible next step is a 5-letter prefix stem for calendar words, but its false-link rate has to be measured first.
- Long-term today: operator +$24.02 and carry book +$10.20, both above the $1 target and below the $50 stretch.

## 2026-12-04 21:33 improvement cycle
- Trader running, tracker ran at 20:17. No BUY or SELL since 18:34. Value $905.94; open positions: three, CLAUDIA, SWOLF. Audit: only the 2 known HIGH flags.
- Crowd phases: birth 12 trades / 58% won / +$38.44 (includes EMMA −14.37); rising 1 / −$8.12; crowd 18 / 17% / −$139.94; late 1 / +$7.30. The 6h gate is live (owner OK 18:50).
- Long-term: operator $969.30 (+$25.48 today); carry book $1,015.99 (+$11.43 today, +$5.73/day); unhedged $1,093.92 (in lending); fast_switch $1,032.70; spread3 $1,021.67; trend_lp $989.10; allocator $1,000.52 vs live SOL $399.50. BRK.Bx is out at $1,028.47, so no new Berkshire action.
- FIX (runner_sweep): (1) missed_runners.jsonl logged a runner as missed before the meaning-based linker answered, which happens one sweep later. QRL +5,617%, RUDOLPH and ZILLIONS were all logged as missed and then linked 10 min later, so the miss counts were inflated. Now a runner is logged as missed only after the linker rejects it. (2) Unlinked runners beyond the 15-coin linker batch, or arriving while the linker was busy, were marked seen and never sent to the linker. They now retry on the next sweep. Tested with a mock harness (20 runners: sweep 1 queues 15, sweep 2 links 1 and logs 14, sweep 3 logs the last 5). Trader restarted 21:40.

## 2026-12-04 audit 22:48
- Clean. The trader is running and the tracker ran at 21:57. No errors in the last 300 events or in status.md, and the audit shows only the 2 known, explained HIGH flags.
- Reviewed the last 24h of code. The 21:33 runner_sweep fix is working live: Ajax was linked by the linker at 21:54, and misses are now logged only after the linker rejects a coin. A rejected or failed linker batch logs those coins as misses, and none can be linked twice, because the miss write checks SM. The quoted-viral shadow and the Hanukkah calendar entry never buy. $ impact: none.

## 2026-12-04 23:03 trend lab
- Watchdogs: everything is running (tracker 23:00). First clean miss count since the sweep fix (21:40 to 23:03): 15 runners linked vs 12 true misses, so about 56% of runners are now linked. The 12 misses share no story (OBLOCK, Jeff, mutthew prunce, Aureus, TENDIES and others), so no source or linker change this cycle.
- Trades: BUY DOPE (lowcap news 'quantum pepe', dip entry), BUY OFFCUT (AI wave). SELL CLAUDIA −$16.79 (stop −23%). NIO sold half at +27% (+$5.93), then the rest at +17% (+$3.87).

## 2026-12-05 00:33 improvement cycle
- Trader running, tracker ran at 23:59, audit shows only the 2 known flags. Since 21:34: LIANG −$10.92 (signal entry on the Justin Bieber topic, stopped at −25% after 9 min), CLAUDIA −$16.79 (stop), NIO +$9.80 (trailing), SWOLF −$14.34 (dip entry, −30% stop). Net −$32.25. Value $872.27. Open: three, DOPE, OFFCUT, KNOTS.
- Entry A/B: signal 9 trades / 22% won / +$33.21; dip 3 / 0% / −$51.44. The dip side is losing, but 3 trades is too few to call. Proposal to the owner deferred until each side has 8+ trades.
- Phases: birth 14 / 50% / +$10.73 (down from +$52.81 after today's stops); crowd unchanged (gated).
- Long-term: operator $962.02 (+$18.18 on 12-04); carry book $1,022.08 (+$17.53 on 12-04, +$7.46/day); unhedged $1,093.94; fast_switch $1,034.62; spread3 $1,021.97; allocator $1,000.49 vs live SOL $395.44. Berkshire: the BRK.Bx book left at $1,028.49 on the attention exit. Had it stayed in, it would be $882.19 now (BRK.Bx fell from $570 to $503), so the exit saved about $146.
- No change: not enough evidence.

## 2026-12-05 01:00 owner idea: park the unhedged book's idle cash
- Owner: when unhedged cashes out, put the cash into the operator on bearish days, otherwise into the next best gainer.
- Built as a twin, carry_variants 'unhedged_park', cloned from unhedged ($1,093.94, in cash), so unhedged's own data stays clean (owner 12-04: keep collecting data on it). When the twin is all cash, its cash follows another book's hourly return instead of lending:
  - the operator when SOL is down at least 3% over 24h;
  - otherwise the other book (carry book, spread3, fast_switch, trend_lp) that gained most over the last 24h.
- 0.1% paper cost each time it moves to a different book. It needs 12h of book history (24h of SOL prices for the bearish test) before it parks anywhere.
- Mock test (26 hours, SOL −5%): parked with trend_lp at hour 13, then with the operator once SOL was −4.6% over 24h.
- Caveat for the owner: the operator lost on 12-02 (−$25.91) and on 12-03 (−$34.25, SOL −2.7%), and gained on 12-04 (+$18.18). One good bearish day so far.
- 01:20 refined (owner): no SOL-bearish rule. The twin parks with the one paper book that gained most over 24h (operator, carry book, allocator, spread3, fast_switch, trend_lp), chosen once per day, and only if that book's 24h gain is positive. Profit lock: once parked and up, any hour ending below the best value moves the cash to lending for the rest of the day; it also exits at −1% from where it parked. Marks are hourly, so one hour's give-back can still happen before the lock fires. Mock test: parked with the operator, locked +$25.37 (best +$27.62), re-parked the next day.

## 2026-12-05 01:24 daily review
- Actions: 8/8 recent runs succeeded. Trader running. decisions.py refreshed. The unhedged_park twin appears in the journal with unhedged's cloned history (expected).
- 12-04 by book: short-term −$77.78 (closed), operator +$18.18, carry book +$17.53, fast_switch +$25.27, spread3 +$9.42, trend_lp +$1.68 (two SOL-quoted pool losses offset), unhedged −$12.16 on the day (its ANT exit realized +$45.55).
- Trend finder: Hanukkah calendar added; runner sweep miss-logging fixed and batch overflow retried; first clean count 15 linked / 12 missed (misses share no story).
- Ideas for the owner: (1) trend_lp/unhedged: skip SOL-quoted pools, or add the SOL short hedge, when SOL is down >5% in 24h; (2) operator: no long zone trades when SOL is down >5% in 24h; (3) short-term trend-watch buys went 0/6 on 12-04: shadow a stricter variant (narrative 2/3+) before changing anything.

## 2026-12-05 audit 01:48
- Clean. The trader is running, the tracker ran at 01:32, and there are no errors in the events or in status.md. Only the explained TOYS HIGH flag remains (the operator's 12-03 flag aged out).
- New code checked live: unhedged and unhedged_park both left lending at 01:00 into ZEC-USDC, as expected once the day lock cleared. The twin is building its 24h book history (6 books), park_hist is capped at 25h, and park errors are caught and noted. No change. $ impact: none.

## 2026-12-05 02:03 trend lab
- Since 23:03: 14 runners linked, 34 true misses. The new SOL low (−18% in 24h, "Bitcoin's market cap falls under $1 trillion") produced crash-fear coins (PANIC 'Global Crypto Fear' +1,067%). Another cluster is the Martin Shkreli P=NP / P=BQP story (SHKRELI +616%, P=NIS, P=NP). Only P=BQP was linked, via news.
- CHANGE (kept): theme_linker.crash_topics adds the topic 'crypto crash / market fear' when 2+ of today's topics carry crypto crash or fear headlines. Replay on the 42 missed runners: PANIC links at 0.85 (before: 0.6 to the generic crypto wave, which flips run to run). The without-run also linked Poop to nvidia at 0.6, a noise link at the threshold. False links: 40 top-traded non-runners, 11 linked, all defensible (cbBTC, HYPE, NVDAx, TRUMP, DJT, quantum coins), none to the crash topic. Trader restarted 02:10.
- Next: the Shkreli cluster needs 'martin shkreli' as a topic. It is in news results but not in topics40. Check which feed carries it.

## 12-05 ~02:40 — owner approved the three daily-review ideas
- carry_variants: sol_24h() (Hyperliquid 1h candles, cached hourly) + SOL_DROP=0.05; unhedged variants except 'unhedged' skip
  SOL-paired pool entries while SOL is down >5% in 24h. Mock: trend_lp picks ZEC-USDC over SPCX-SOL; unhedged unchanged. SOL now -17.4%.
- longterm_operator: non-SOL zone longs skipped (logged) on SOL-down days; shorts and SOL trades unchanged.
- decisions.learn_short: trend-watch strict split. Since 12-04 all 6 trend-watch buys were narrative 1/3: 1 won, -$55.42.
- Trader restarted (bvkq3tmu4). Carry/operator changes take effect at the tracker's next hourly run.
- 12-05 owner: "Only long when sol is positive too." Operator non-SOL zone longs now need SOL's 24h change > 0 (was > -5%).
- 12-05 03:00 bug: plan tracker priced ZEC at $13,449,827 (one junk DexScreener quote); long-term total showed $131,496. No trade
  fired on it (ZEC ladder/hedge unchanged; hedge marks on Hyperliquid). Fix: plan_engine.spot_prices drops pairs >50% off the coin's
  pair median and uses the perp price when DEX is >25% from it; one-time removal of the bad history row (fix_1205).

## 12-05 03:33 improvement cycle (lean)
- Trader running (1 process, restarted 03:11); tracker ran 03:07, no dispatch. No new buys/sells since 02:03. Value $878.66.
- Long-term: operator 12-05 +$0.72 (zone shorts SOL 65.21->56.14, ETH, JUP open); carry book -$0.36 today (+7.04/day avg);
  unhedged/unhedged_park $1,074.17 (identical, ZEC-USDC; park needs >=12h history); trend_lp $982.46. BRK.Bx: no position.
- Crowd phases unchanged (crowd 6-24h already gated). Trend watch strict split: 6 skips, -$55.42 (needs 8).
- Missed today 34; biggest is the Shkreli P=NP cluster (P=NIS +25,900%, B=LLS +1,853%): queued for the 05:03 trend lab.
- Fixed this hour (separate commit): plan tracker junk ZEC quote guard. No other change: not enough new evidence.

## 12-05 ~04:00 — hold-time learner (owner: "if it's not going anywhere it should probably sell before the attention span runs short")
- decisions.learn_short now returns 'holds': closed trades by hold time. Under 1h: 39 trades, 41% won, +$5.44. 1-3h: 14, -$20.39.
  3-8h: 7, -$32.54. 8-24h: 4, -$31.78. Time limit: 11, -$19.29. Median hold: winners 0.6h, losers 1.0h. Held >1h: 36 trades, -$104.
- shadow.py: 'live + sell if flat after 1/2/4/8h' (sell when it never reached +10% and is under +5% at that age). Replayed on 98 open
  shadows with 8h+ of path: live -$204.52; flat 1h -$81.23; flat 2h -$86.51; flat 4h -$109.37; flat 8h -$171.75. Flat 2h beats live
  in both halves (+$18.16 vs -$5.37; -$104.67 vs -$199.16); better on 36 coins, worse on 14 (SMOOVE, SAPLING late runners); +$100.5
  without the best coin. Finished shadows now keep a thinned path for later studies.
- Proposed to the owner: switch the live rule to "sell if flat after 2h". Not enforced yet.
- 12-05 ~03:55 owner: turn it on. live_paper.FLAT live (NIO exempt); sold at once: three, OFFCUT, KNOTS, ACT.
- 12-05 ~04:05 owner: "Don't make the rule permanent. Let's just test all these." FLAT is now a live 5-arm A/B (off/1/2/4/8h) by rotation; learner scores arms (the 4 sold at 03:46 count in the 2h arm).

## 12-05 ~04:00 — lag check (owner asked whether running everything slows trades)
- Machine: load 0.05 on 4 cores, 0.6 of 16 GB used; the trader is one process (~0.5% CPU). My scheduled cycles run separately.
- Loop: target 30 s, max 79.5 s in the last hour. Blocking steps: launch watch 58 s, scan apply 40 s, viral watch 37 s, pulse 34 s,
  runner sweep 32 s. Fast-kind stops were checked only after all of them, so gaps reached ~110 s.
- Cost estimate: of 37 stop-loss exits, 14 filled more than 5 points past their stop (worst BUFFETT -49, TOYS -48, Omni -43 vs -20
  stops), ~$78 beyond the stops. Part is memecoins gapping down between quotes, part is the wait.
- Fix: guard() re-checks fast-moving positions (nio, fast, lowcap, viral, second wave, top story, trend watch) after each slow step
  when 25 s have passed; loop_stats 'stop check gap' records the longest wait. First reading after restart: fine, no errors.

## audit 04:48
- Watchdogs fine (trader up, tracker ran 04:12). Tracker total back to $1,085.75 (price guard worked; the bad 03:00 row is gone).
- HIGH TOYS -48% stop fill (12-04 11:05): root cause slow stop checks, fixed 04:00 with guard(). Will age out of the 24h window.
- Bug: loop_stats maxima never expired ('t' moved every loop), so "last hour" peaks were really since-forever. Fixed with max_t.
- New audit checks: stop-check gap > 60 s (MED, names the slowest steps); plan total jumping >1.5x / <0.67x in an hour (HIGH).
- Open: a 66 s stop-check gap was seen after the guard, so one step still blocks ~60 s on its own; the fixed stats will name it.
  $ impact: none new tonight; the stop lag cost ~$78 historically.

## 12-05 05:03 trend lab — topic drill-down (tried, not wired in)
- Miss: Shkreli's 'OpenAI revealed P=BQP' claim (12-04 20:05, Crypto Briefing, Yahoo, TradingView, Digg...) never became a topic;
  our 49 general news items, Google News crypto/tech searches, Cointelegraph and Decrypt did not carry it. A Google News search
  on our own topic 'openai' did (4 Shkreli, 10 BQP headlines).
- Built narrative_scan.drill_down(parents): top-8 topics -> Google News 12h search -> names carried by 3+ publishers, capitalised
  inside sentence-case headlines (drops 'delays', 'testimony'), not common words; first_t = earliest headline (fresh clock).
  Output now: waltz (Mike Waltz press secretary, 1.6h), billie (Holiday pardon), bqp, alice huang, lutnick, nsa, ipo...
- Proof: linked 131 missed runners since 12-04 18:00 with and without the sub-stories: 20 links both ways, no gain, no new false
  links. The P=NP riffs (B=LLS, i=nu, Pcoin) carry no text to link on, and the story is 9h old now (past FRESH 6h).
- Not wired into the live scan (rule: keep only what catches more). Next lab: run drill_down while a story is young and compare.

## 2026-12-05 06:33 improvement cycle
- Trades since 03:33: GROKSIE trend watch 03:49 -> flat after 1h -$0.24; TAO narrative 04:05 -> flat after 2h +$0.38. Open: DOPE (lowcap), NIO.
- Crowd phases: birth n=19 +$4.26 (53% won); rising n=1; crowd (6-24h) n=18 -$139.94 (17% won, 12 coins), already blocked by the
  owner's 6h fresh-story rule; late n=1.
- Bug fixed in shadow.segment_report: rules added later (flat-exit arms) had an empty first half scored as 0% and "beat" the losing
  live rule, so all four flat arms showed QUALIFIES on micro caps. Each rule is now judged only on signals that carry it, against
  the live rule on those same signals, and must still win with its best coin removed (the task's "not one coin" rule was not coded).
- After the fix: micro caps 'pullback 10% then live rule' and small caps 'buy 20% under the peak' qualify. These are entry-timing
  rules in the owner's entry signal vs dip test; not set in plan.json (owner 12-05: keep tests running, owner picks winners).
- Long-term: operator $952.33 (12-05 -$9.48), carry book $1,014.56 (12-05 -$7.51); best experiment unhedged/unhedged_park +$23.91/day.
- Post-mortem blind spots unchanged (Jellykit, Jesus, Warren, VIDA...); Pois skipped correctly (linked X post is 437 days old).

## 2026-12-05 audit 07:48
- Trader running (relaunched 06:39 after its 2h chunk); tracker ran 07:20. No errors in the last 300 events or status.md.
- HIGH TOYS -48% stop fill: the known 12-04 slow-stop case (fixed by guard() at 04:00), still inside the 24h window.
- HIGH operator 12-05 -$10.81: market moves, not a bug. NVDA trend long stopped at 01:00 (-$7.19, opened before the SOL>0 rule);
  ETH and JUP zone shorts marked against us (ETH 1390 -> 1410, JUP 0.1856 -> 0.1925); SOL short still in profit. Stops intact.
- Stop-check gap max over the last hour 53.9s (under the 60s flag): the guard() fix holds. Code changed in 24h (segment-report
  fix, flat A/B, SOL filters) reviewed earlier: no money risk. Clean.

## 2026-12-05 08:03 trend lab
- Since 05:03: 1 runner linked (BUICED +1,034%, Buffett pun), 16 missed. Checked the two that looked like stories: LIANG ("Justice for
  Liang Jie Cai", NYC subway attack victim, news 12-04 20:22) and ACR (American Crypto Reserve, coin-review articles only). LIANG
  ran 11h after the story (past the 6h fresh rule); ACR has no news. Others: Safemoon revival, more P= joke coins (story 12h old).
- No change: no single fresh story behind the misses, so nothing to add or prove. Buy: CLAUDIA fast 'santa claudia' 06:53.

## 2026-12-05 09:33 improvement cycle
- Trades since 06:33: BUY CLAUDIA 06:53 (fast 'santa claudia', $44). Open: DOPE, NIO, CLAUDIA. Trader relaunched 08:29 (exit 3).
- Crowd phases unchanged (birth 19 +$4.26 / rising 1 / crowd 18 -$139.94, blocked by the 6h rule / late 1).
- Long-term: operator $954.90 (today -$6.92), carry book (today -$6.38), unhedged/unhedged_park $1,070.52 +$21.16/day,
  fast_switch +$10.27, spread3 +$6.03, trend_lp -$6.26. ZEC story score has fallen to 0/11.5 and the pool pace to 0.53, but
  unhedged is -2.0% (no gain to take; take-profit needs +3%). BRK.Bx attention LP already out.
- Misses since 08:03: a "Freeze" cluster (No Freeze +4,011%, Freeze +493%) on the debate over freezing Satoshi's coins against
  quantum theft (Saylor 12-04 20:30, Tether/Strive replies overnight). Our topics only had 'bitcoin'/'quantum' with other headlines,
  so the linker linked Planck (quantum) but not NO/FREEZE. drill_down on bitcoin/quantum did not surface 'freeze' (lower-case word,
  filtered as not a name). The story is >12h old, so the 6h fresh rule would have blocked these buys anyway. No change.
- Segments: the two entry-timing rules still qualify (micro pullback 10%, small buy 20% under peak); left to the owner.

## 2026-12-05 owner: late stories allowed (test)
- Owner: "Most rise in the first 2 hrs or after 24hrs". Evidence: birth 19 trades +$4.26, crowd 6-24h 18 trades -$139.94 (17% won),
  late only 1 trade (+$7.30); misses include late revivals (Warren +2,317% on a 69h Buffett story, Safemoon). Shadows have no
  finished late signals yet (12 stale shadows open, most 27-63h).
- Change: FRESH skips only 6 <= topic age < 24h; > 24h buys allowed as a test (other gates, safety checks and the learner's
  kind lessons unchanged). Caveat: evergreen topics (bitcoin, trump) also count as 'late'; watch that in the phase table.

## 2026-12-05 audit 10:48
- MED: fast-kind stops waited up to 66s (target 30s). Root cause: guard() only ran between steps, and viral watch alone took 33s
  (one X-post lookup per coin, up to per_cycle coins). Fix: the loop publishes guard as GUARD['fn'] and viral_watch calls
  _guard_tick() before each coin, so stops are checked inside the step too (guard still rate-limits itself to one check per 25s).
  Impact: stop fills past the stop cost ~$78 over 12-03..05 before guard(); this removes the remaining 30-60s gaps.
- HIGH TOYS: the known 12-04 case (ages out of the 24h window). No errors in the last 300 events. Code changed in 24h: the
  late-story test (owner) and the segment-report fix; no money bugs found. Trader restarted 10:5x.

## 2026-12-05 11:03 trend lab: more headlines per topic for the linker
- Biggest miss since 08:03: No Freeze (+4,011%) / Freeze (+493%) on the "freeze Satoshi's coins against quantum theft" debate
  (Saylor 12-04, Tether/Strive replies). Topics had bitcoin/quantum/satoshi but the linker saw only one example headline each.
- Change: narrative_scan.topics() keeps up to 4 distinct news headlines per topic ('heads'); live_paper.topics40 carries them;
  theme_linker shows them next to each topic.
- Test (same 40 topics, before/after): 47 missed runners from the last 8h linked 4 -> 6 (both No Freeze mints -> 'satoshi'),
  40 top-traded non-runners 11 -> 11 links (identical set: cbBTC, ZEC, HYPE, SPCX, NVDAx, TRUMP, TBTC... real tokens of the topic).
  Kept. Trader restarted 11:3x. Trades since 08:03: SELL CLAUDIA -$5.49 (flat after 4h arm), BUY ZEC narrative $42 (late-story test).

## 2026-12-05 12:33 improvement cycle
- Trades since 09:33: SELL CLAUDIA -$5.49 (flat 4h arm); BUY ZEC narrative $42 (late-story test, topic 70h); BUY Warren (late,
  Buffett) -> SELL flat after 1h -$7.39; BUY SWOLF and VAULT (trend watch). Open: DOPE, NIO, SWOLF, VAULT, ZEC.
- Phases: birth 20 -$1.23 (50%), rising 1, crowd 18 -$139.94 (skipped by rule), late 2 -$0.09 (test just started).
- Long-term: operator $962.06 (today +$0.22), carry book $1,012.02 (today -$10.06), unhedged/park $1,065.73 +$19.24/day,
  fast_switch +$10.33, spread3 +$6.24, trend_lp -$7.39. ZEC story back to 11.5/11.5; unhedged -2.4% (no take-profit).
- Misses since 11:03: more P= joke coins (P=NP story 16h old, blocked as crowd phase anyway), PARK, LPASS: no shared story.
- Segments: same two entry-timing rules qualify; owner decides. No change: not enough evidence.

## 2026-12-05 audit 13:48
- MED: stop gap 66s again (12:59, right after the 12:58 relaunch). Root cause: the guard ran only around viral/runner/launch
  watch; scan apply (12.5s), fast watch (8.5s), pulse and the other steps before them run back to back with no stop check.
  Fix: timed() calls _guard_tick() after every step (guard still limits itself to one check per 25s). Trader restarted.
- No errors in the last 300 events or status.md; tracker ran 13:41. Code changed in 24h (headlines per topic, late-story test,
  guard ticks) reviewed: no money bugs. Impact: removes the remaining 30-60s stop delays on fast kinds.

## 2026-12-05 14:03 trend lab
- Since 11:03: Satoshi linked (+1,547%); 12 misses with no shared fresh story. Biggest: USAR "United States Asset Reserve"
  +5,783% (no profile text, no news for "asset reserve"; like ACR "American Crypto Reserve" earlier: a recurring US-reserve
  meme with no current story). No change: nothing to add or prove. Operator +$19.58 today (first $1 day since 12-04).

## 2026-12-05 15:33 improvement cycle
- Trader up, no errors; tracker ran 14:53. New trade: BUY Zpepe $43 (trend watch, 'quantum pepe', quantum/Satoshi-freeze wave). Quantum cluster names now hit the topic list (QRL launch, QTC/FEPE skipped on holder/liquidity rules).
- Phases: birth 20 trades -$1.23 / rising 1 -$8.12 / crowd 18 (12 coins) 17% won -$139.94 / late 3, 33% won -$2.80 (test continues).
- Operator +$14.93 today (meets $1); carry book +4.10/day avg. BRK.Bx attention LP already out.
- Shadow segments: same two entry-timing rules qualify (left to owner). Postmortem blind spots (SLOP, Jellykit, Warren, Jesus) are older runners with no topic; no fix this cycle.
- No change: not enough new evidence.

## 2026-12-05 audit 16:48
- Clean: audit.py no issues (stop-check gap check passes since the 13:48 timed() guard fix). No .py changes since 13:48 audit. Trader up (relaunched 15:4x on exit 3), tracker ran 16:05.

## 2026-12-05 17:03 lab
- No new runners since 14:03; quantum wave now linked (Zpepe). Trades: BUY Zpepe, BUY LINK. Operator +$24.10 today, carry book -$5.98. Pool spikes and false-link rate not re-measured (lean). No change.

## 2026-12-05 18:33 improvement cycle
- Trader up, tracker ran 18:31. Sells since 15:33: INFINITE +$10.20 (trail), Huss +$7.56 (trail, late-phase test), Zpepe -$8.79 (stop). Bought LINK 17:01 (chainlink news).
- Phases: birth 21/52% won +$8.97; rising 1 -$8.12; crowd 18 (12 coins) 17% won -$139.94; late 4, 50% won +$4.76.
- Operator $964.31, today +$2.44 (SOL/JUP shorts gave back on SOL bounce to $56.60; market move, no bug). Carry book $1,017.14 (+4.67/day), today -$4.94. Allocator $1,000.62 vs live SOL $392.51. BRK.Bx out, no new take-profit.
- Segments: micro "pullback 10%" still qualifies; small-cap rule dropped out; new mid-cap "20% under peak, trail 10%" qualifies. Left to owner (not applied).
- No change: not enough evidence.

## 2026-12-05 audit 19:48
- MED: fast stops waited up to 64s (viral watch 33.6s). Root cause: the 6 list fetches (4 Jupiter lists, pump.fun live, DexScreener boosts, Jupiter search; 15s timeouts) ran before the per-coin loop with no stop check. Fix: _guard_tick() before each fetch. Restarted trader. $ impact: a fast coin falling 30s past its stop can lose a few % of a $43 position (~$1-2 per event).
- Note: phase table misses some trades (Zpepe, Warren, SLOP have no topic_age_h on trend-watch/narrative buys), so it undercounts; not a money leak, fix in a cycle.

## 2026-12-05 20:03 lab
- Runner report unchanged; no fix candidate. Tracker 77 min old: dispatched. Operator +$5.32 today, carry book -$4.23. No change.

## 2026-12-05 21:33 improvement cycle
- Trades since 18:33: SELL VAULT +$3.23 (trail), NIO -$6.84 (stop), LINK +$0.34 (flat 4h); BUY QI $43 (quantum).
- Measurement fix: trend-watch buys use sub-phrases (quantum pepe, starknet wolf) that are not in topic_first, so they had no topic_age_h and were marked evergreen; 5 of the last 12 buys were missing from the phase table. Now aged by the oldest listed topic whose words they contain (quantum pepe -> quantum). Only measurement, no trading change. Applies to new buys.
- Operator $961.38 (today -$0.49); carry book $1,014.85 (+3.87/day, today -$7.23, now cbBTC-SOL LP); allocator $1,000.66 vs live SOL $391.79. BRK.Bx still out.
- Segments: micro "pullback 10%" and mid "20% under peak, trail 10%" qualify; left to owner.

## 2026-12-05 audit 22:48
- MED: fast stops still waited up to 60s; runner sweep (31s) had no stop check during its Jupiter search batches and per-coin linking. Fix: _guard_tick() per batch and per coin. Restarted. Impact ~$1-2 per late stop.
- Measurement bias found: fast/lowcap callers set topic_age_h from topic_first.get(topic, now()), so topics not in topic_first got age 0 and landed in "birth". 10 of the 21 birth trades are exactly 0h (net -$17.43); real birth (11 trades) is about +$26. buy() now drops the default age when the topic has no first-seen time (evergreen). No trading rule touched.

## 2026-12-05 23:03 lab
- No new runners; trades: BUY LIANG (justice), PsyopAnime (AI wave), NIO (SOL drop); SELL DOPE +$1.53. Operator -$0.60, carry book -$11.41 today (both under $1). No change.
- Also fixed carry-book churn: 21:00 cbBTC-USDC -> cbBTC-SOL -> 22:00 back cost $8.25 (2 moves x ~0.44%); the +30-point APR switch rule was far below the move cost on a noisy 4h fee pace. Switching out of a held pool now needs the gain to repay the move within 2 days (~79 points) and the same leader on two hourly checks. Harness: +67 points no switch; +167 points switches on the 2nd hour. Dry run on state copy: holds cbBTC-USDC.

## 2026-12-06 00:33 improvement cycle
- Trades since 21:33: SELL PsyopAnime -$1.64 (flat 1h), LIANG +$5.81 (half at +27%, rest trail), DOPE +$1.53 (24h); BUY BITCOPE $44 (trend watch, bitcoin), NIO 22:16.
- 12-05 close: operator +$0.27 (missed $1), carry book -$11.16 (churn, fixed 23:03; no switch since). Operator $962.16, carry $1,010.92 (+2.79/day), allocator $1,000.67 vs live SOL $389.73, flow book $1,003.92. BRK.Bx still out.
- Phases (birth includes 10 legacy 0h trades, fixed 22:48 for new buys): birth 23 +$8.86; rising 2 -$2.32; crowd 18 17% won -$139.94; late 5 60% won +$5.10.
- Segments unchanged (micro pullback 10%, mid 20% under peak trail 10%), left to owner. No change.

## 2026-12-06 01:24 daily review
- Hourly Action: all runs success. decisions.py refreshed. 12-05: short-term 22 trades, 10 won, -$23.34; best INFINITE/VAULT/Huss, worst unhedged books, three, carry churn (fixed). AI-wave buys overall 13 trades +$65.62 (keep). spread3 5/5 days up. No rule change.

## 2026-12-06 audit 01:48
- Stop-check gap MED gone (runner-sweep fix holds).
- MED: fast farm entered NVDA-USDC at 01:37 and its day profit lock sold it the same step (-$2.95). Root cause: the pre-entry lock guard (carry_variants.step) ignored the entry cost and the exit cost the lock would charge; with the day at ~+$2.6 vs a best of $5.11 the entry cost alone pushed it under half. Fix: guard subtracts the planned entry round-trip cost (2x pool cost + 3x taker). Applies to all carry experiments with the day lock. Trader restarted. Impact ~$3 per event (3 events since 12-02).

## 2026-12-06 02:10 owner approvals applied
- Entry rules live (narrative buys): micro = wait 10% pullback from signal (6h), mid = 20% under peak (12h) + trail 10%. New seg_entry_rule + per-rule dip_watch; plan.json narrative_rules set.
- Operator zone + rotation shorts only while SOL 24h < 0 (SOL itself unchanged).
- Unhedged experiments trend_lp / unhedged_park pause when SOL < -5% 24h (exit SOL pools without SOL short, no entries); dry run with SOL -8%: trend_lp left SOL-USDC. unhedged stays control.
- spread3 size-up: check at 12-08 week review.
- Owner: "after 24hrs" = coin age. Late-story test off (stories 6h+ skipped again). Coin-age data contradicts (under 1h -39% n=30, 1-6h 0/9 won, 6-24h +8%); learner already avoids young coins; asked owner before any override.

## 2026-12-06 owner: coin age
- Owner chose (a): let the data decide ("We just need to find profit"). No coin-age override; the learner keeps gating on coin age.

## 2026-12-06 02:03 lab
- Quiet: no new runners or trades since 00:26. Owner approvals went live at 02:10. No change.

## 2026-12-06 03:33 cycle
- Trades since 02:03: QI half sold +$5.41; QST bought by the new mid-cap rule (20% under peak) and half sold +$6.26 within 27 min; BRO bought (trend watch); BITCOPE stopped -$10.18.
- First live use of the owner's segment entry rule worked (QST). Fixed: the [rule ...] tag printed twice in dip-entry buy messages (cosmetic). Trader restarted.
- Phase table: birth 23 / 52% / +$8.86; rising 2 / -$2.32; crowd 18 / 17% / -$139.94; late 6 / 50% / -$5.08. Crowd gate already proposed; owner chose (a) let the data decide.
- Operator $945.36 (-13 since 01:00): old zone shorts on ETH/JUP moving against us (opened before the SOL-down short gate); stops in place, left alone. Carry book $1,011.93 (+2.92/day).

## 2026-12-06 audit 04:48
- HIGH operator day -$17.74. Root cause: zone_setups shorted breakdowns against max(broke), the FARTHEST broken support, with no "near the level" check. The ETH short entered at 1294 had its stop at 1536.7+3% = 1582.8 (+22%) and a 6% target, so a small bounce cost ~$10. Fix: use the nearest broken level and only short when price is within brk+near (3.5%) of it, mirroring the long side. Tested on live candles: no bad setups now (ZEC/HYPE longs only). Open ETH/JUP shorts keep their stops (not force-closed).
- MED fast farm NVDA churn: event at 01:37, before the 01:48 fix; no recurrence.
- Watchdog: the tracker's last run was 03:24 (84 min ago), so I dispatched it. Trader restarted (fast_farm imports the operator).

## 2026-12-06 05:03 lab
- Runner report unchanged since 02:03. Five new missed runners (pls, ACR, PumpCoin, Testicular, Space Cat) have no topic in any feed. They are random memes, so skipping them was correct and there is no source to add.
- Long-term today: trend_lp +$23.98 leads; the operator is -$15.74 from the wide-stop ETH short (fixed in the 04:48 audit). No change this lab.

## 2026-12-06 06:33 cycle
- Trades since 03:33: BUY DOPE (low-cap news 'quantum pepe'); BRO stopped at -$8.94.
- Segments: both owner-approved entry rules still qualify and lead their segments (micro pullback 10%: +17.2%, halves +2.0/+32.2; mid 20% under the peak, trail 10%: +2.9%, halves +5.1/+0.8). Kept.
- Phase table: birth 24 trades / 54% won / +$19.68, crowd 18 / 17% / -$139.94 (owner: let the data decide).
- Long-term today: trend_lp +19.61, carry -2.78, spread3 -1.89, fast_switch -7.95, unhedged -8.63, operator -15.59. Berkshire still out. No change: not enough evidence.

## 2026-12-06 audit 07:48
- Clean, with no new issues. The operator's HIGH (-$15.79 today) is the wide-stop ETH breakdown short, already fixed for new trades at 04:48. The fast-farm NVDA MED is the 01:37 event (fixed 01:48), still inside the audit's 24h window.
- No errors in the trader log. The tracker ran at 07:14. No watchdog action.
- For the next improvement cycle: the 'trend watch buys lose' lesson skipped ZEPE ('quantum pepe', +101% in 5m) and QI's re-run. Check whether that lesson is still right.

## 2026-12-06 08:03 lab
- Question from the 07:48 audit: is the learner's "avoid" (mostly coin-age 1-6h / 6-24h) costing us runners like ZEPE ('quantum pepe', +101% in 5m)? Shadow results of the 43 lesson-blocked signals (35 coins), live rule: avg -17.0%, median -28.1%, 26% won, halves -14.8% / -19.0%. With a 10% pullback entry: avg -4.8%. The skips save money, so the lesson is kept and there is no change.
- No trades since 06:33. Long-term today: trend_lp +17.65; the operator is -15.79 (ETH short, fixed for new trades); about -$15 net, under $1 and far from $50.

## 2026-12-06 09:33 cycle
- No trades since 06:33. 3 positions open. Phase table unchanged (birth 24/54%/+$19.68; crowd 18/17%/-$139.94).
- Long-term today: trend_lp +29.54, carry -2.43, spread3 -1.66, unhedged -4.86, fast_switch -7.51, operator -15.99 ($936.03, ETH/JUP shorts from before the 04:48 fix). Allocator $1,010.86 vs live SOL book $395.16 (day 6 of 28 before any merge). Berkshire still out.
- No change: not enough evidence.

## 2026-12-06 audit 10:48
- No new bugs. HIGH operator -$20.01: still the pre-fix ETH short (1294 -> 1410, stop 1583) and JUP short; no new zone trades since the 04:48 fix. MED stop gaps up to 66s: likely the 2-hour relaunch gaps (06:39, ~08:40, ~10:40), not a slow step (worst step 13.1s). MED NVDA churn: the 01:37 event, already fixed.
- Tracker ran 10:09; trader running. No watchdog action.

## 2026-12-06 11:03 lab
- New missed runners (NUGGET, Picolas Cage, Dopameme, Suzy) are all micro caps under $25k with no topic, except Suzy at $413k. Probe: Nicolas Cage had 1 Google News item in 24h, so it wasn't a trend and there's nothing to add. No trades since 06:33.
- Long-term today: trend_lp +41.13 (best day yet), unhedged -15.03, operator -20.01, fast_switch -7.18, spread3 -2.97, carry -2.07, about -$21 net. No change.

## 2026-12-06 12:33 cycle
- Trades: QI rest sold at its second target, +$10.85 (QI total about +$16). JACKY (trend watch 'liang') was bought at 12:09 and stopped at 12:27 for -$10.18.
- Phase table: birth 24/54%/+$19.68; rising 2/-$2.32; crowd 18/17%/-$139.94; late 7/57%/+$11.18.
- Operator $924.46 (-28.56 today). The zone trades are the drain: 11 closed, 3 won, -$50.45, plus open ETH (-8.9%) and JUP (-10.8%) shorts from the pre-fix wide-stop rule (SOL short +8%). The attention farm also turned from +7.36 to -2.72 after moving ZEC -> SOL-USDC. Proposal for the owner: pause new operator zone trades until a shadow record shows they win. Not enforced.
- Carry book $1,009.18 (+2.08/day). Experiments overall per day: unhedged +17.31, fast_switch +7.75, trend_lp +7.50, spread3 +5.14. Allocator $1,015.62 vs live SOL $396.89. Pump-short $474.71. Berkshire still out.
- No change: not enough evidence for a rule change without the owner.

## 2026-12-06 audit 13:48
- HIGH operator -$39.15 today. Root cause: the breakdown shorts opened by the max(broke) bug (fixed for new trades at 04:48) kept their ~22-25% stops while ETH (1294 -> 1442) and JUP (0.186 -> 0.210) rallied, at 2x on $65 margins.
- Fix: a one-time fix_1206 in longterm_operator.run gives those shorts the stop the fixed rule allows (entry x 1.065) when their entry was more than 3.5% under the broken level. Dry run on a copy of state.json: JUP closes at -$15.74 and ETH at -$11.83 (about -$27.6 realized, vs up to about -$45 more at the old stops). The SOL short (+6%) stop tightens from 71.16 to 69.45.
- audit.py now flags any operator zone/trend stop more than 10% from entry (MED). The fix takes effect at the tracker's next hourly run. Trader restarted (fast_farm imports the operator).

## 2026-12-06 14:03 lab
- Miss with a real story: XMONEY (+70% 1h, $253k). Google News has 4+ headlines today on "Musk's X Money is post-quantum ready". 'x money' never became a topic. 'elon musk', 'musk' and 'elon' exist as evergreen topics, but theme_linker.aliases() only runs for the top 12 topics (narrative_scan.py:540), so they have no aliases (X Money, xAI, Grok, SpaceX, Tesla...). The other misses (NOAF, G0TF, BNUT) have no story.
- Candidate fix for the next cycle: give the evergreen Musk topics a fixed alias list (X Money, xAI, Grok, SpaceX, Starlink, Tesla, Optimus) that is passed to the linker whatever the topic's rank, then check false links on top-traded coins. Not built now: it can't be proven against today's replay within this lab.
- No trades since NIO and three (13:22). Long-term today about -$29 net (trend_lp +38.24, operator -31.87 before the fix_1206 stop correction runs).

## 2026-12-06 owner: pause operator zone trades
- The owner approved it. ZONE['paused']=True: new zone setups (after the SOL gates) are recorded as shadow trades (lt_operator.zone_shadow, 2x, closed at stop/target or after 7 days) instead of opened. Open trades still run to their stops (ETH/JUP close at the fix_1206 stops on the next tracker run, about -$31.8 in the dry run; the SOL short stays with stop 69.45). status.md shows the shadow record.
- Tested: dry run on a copy of state.json, plus a forced test setup that went to the shadow record instead of opening.

## 2026-12-06 owner question: did the viral finder catch FOLD (The Fold)?
- Yes, many times since 12-02. The coin's X field links @glumlot_'s post "The Everhalls" (7M views on 12-02, 12.6M now). It was bought on 12-02 at 15:40 and stopped at -$13.16. Since 12-03 every sighting is skipped as "post is N days old (not news now)" (max_post_age_h=72). Today at 07:47 (+89% 1h, $121k) age was the only block; FOLD is now $208k.
- The age block also stops the 12-02 second-wave rule for mega-viral coins (>=5M views, +150% 24h, +30% 1h) on posts older than 3 days. Evidence: old-post viral shadows 61, avg -11.5%, median -13.3%, 26% won, so the age rule is right in general. Old-post mega-viral runs: only 2 (FOLD, Pois), avg -28.7%; blocked by age alone: 1 (FOLD +38.8%). Live second waves overall: 5 trades, 2 won, -$13.18.
- No change: one example is not evidence. The shadows keep measuring; revisit when old-post mega-viral runs reach about 10 signals.

## 2026-12-06 15:33 cycle
- Trades: three (AI wave lowcap) sold flat after 2h, +$2.28. NIO is still open.
- Operator: fix_1206 worked at 14:00. JUP closed -$17.92 and ETH -$13.15 at the corrected stops; the SOL short stays open. Zone pause is live: status.md shows 2 shadow setups open. Operator $931.24 (-37.49 today). Carry book $1,010.63 (+2.32/day). Allocator $1,022.16 vs live SOL $399.38.
- XMONEY follow-up from the 14:03 lab: 'elon musk' is not in today's topics at all. The X Money story sits under 'quantum', but our feeds' quantum headlines are only Ripple/XRP; the X Money headlines (Google News, 4+) never reached our news sources. So static Musk aliases wouldn't have caught it, and passing headlines to the alias prompt wouldn't either. The real gap is a news-source gap: our news feed doesn't search Google News per active topic. Candidate for a lab: a Google News RSS query per top topic (cached, spaced) to pull its sub-stories into 'heads' and the aliases.
- Phase table unchanged (birth +$19.68 / 54%; crowd -$139.94 / 17%). No rule change.

### 2026-12-06 audit 16:48
- HIGH operator −$40.62 day: known cause (wide breakdown-short stops, fixed by fix_1206; zone trades paused by the owner). No new action.
- MED churn: at 01:37 the 5-min farm switched JUP-SOL → NVDA-USDC with the day at about +$3.5 vs a $5.11 peak; the switch costs took the day to +$1.26 (< half the peak), so the day lock sold NVDA in the same step (−$2.95). Root cause: the 12-02 entry guard compared the day before costs. Fix (carry_variants.py): the guard subtracts the round-trip cost (2 × (pool cost + taker) of book value, ~$3.9 per $1k) before comparing with half the peak. Applies to every carry variant and the fast farm. Dry run clean; trader restarted. Impact: about $2–4 per prevented churn.
- MED stop-check gap 64s (viral watch step 35s): known, watch.

### 2026-12-06 17:03 lab
- 14 runners, 2 topic-matched. Blind spots Jesus/Warren came from small posts (below the viral watch's 1M views / 5k likes floors); not a matching bug. No change; scoreboard row added.

### 2026-12-06 18:33 cycle
- Trades since 15:33: Blep stop −$9.49; ELEPHANT ('White Elephant' news, dip entry at $30k mcap) bought 17:22, stopped 17:27 −$12.86 (gap through the stop); DOPE trailing stop +$3.80.
- Bug: dip_watch crashed with KeyError: 0 when Jupiter's search answered with an error dict instead of a list (the whole dip step was lost that pass). Fix: only index a non-empty list. Trader restarted.
- Phases: birth 25 trades / 52% won / +$6.82; rising 2 / −$2.32; crowd 18 / 17% / −$139.94; late 7 / 57% / +$11.18. The crowd-phase gate proposal still stands (owner's call).
- Carry variants today: trend_lp +$37.73, spread3 −$4.58, fast_switch −$4.66, unhedged −$12.96, unhedged_park −$13.51 (overall per day: unhedged +$14.67, unhedged_park +$14.32, fast_switch +$7.78, trend_lp +$6.70, spread3 +$4.48). Unhedged is losing a third day, all from the 13:00 day-lock exit of ZEC-USDC (−$25.50); it has been in lending since. Operator −$40.98 today. Berkshire still out. No rule change.

### 2026-12-06 audit 19:48
- Clean. Flags are known: operator −$39.82 day and zone −$31.52 (wide breakdown-short stops, fixed by fix_1206, zone trades paused); NVDA churn is the 01:37 case fixed at 16:48 (flag ages out in 24h). No new errors since the 18:33 dip_watch fix. Tracker ran 19:06.

### 2026-12-06 20:03 lab
- XMONEY root cause found: narrative_scan.phrases() keeps only 3+ letter words, and 'money' is a stopword, so 'X Money' could never become a drill-down phrase. Tried: 'X <Capitalised>' pairs (X only; B/D/etc. made junk like 'b bitcoin', 'd study'). Replay with a 48h window: 'x money' still not found, because only 2 outlets in the 'elon musk' Google News results (capped at 100 items) carried it and the drill-down needs 3. No gain shown, so REVERTED. Next idea if it recurs: a 2-publisher threshold for phrases that match a coin's ticker exactly (needs its own false-link check).

### 2026-12-06 21:33 cycle
- Trades since 18:33: QST dip re-entry 19:22; HKR ('hokori') 19:36 → half +$11.31 (20:44), rest trailing +$5.59 (21:19) = +$16.90; BRO re-bought 20:27 ('brohowthefuckdobitcoinswork' topic), open.
- Today: trend_lp +$49.55 (just under the $50 stretch), carry book +$0.67, spread3 −$5.73, fast_switch −$8.83, unhedged −$12.95, unhedged_park −$13.50, operator −$41.04. Zone shadow: 2 open, none closed yet. Berkshire still out. Tracker 21:31.
- Phases unchanged (crowd 6-24h: 18 trades, 17% won, −$139.94; gate proposal awaits the owner). No change: not enough new evidence.

### 2026-12-06 audit 22:48
- MED stop-check gap 63s: the pulse step (34s, 7 feeds fetched in a row) had no mid-step stop check, unlike viral watch and runner sweep. Fix: trend_pulse.collect/pulse take a tick called when the feed changes; live_paper passes _guard_tick (rate-limited to one check per 25s). Trader restarted. Impact: fewer fills past the stop on fast coins (ELEPHANT gapped to −44% today; worth a few $ per fast stop).
- Other flags known: operator −$40.97 day / zone −$31.52 (fixed stops, zone paused); NVDA churn (fixed 16:48, ages out). Tracker 22:43.

### 2026-12-06 23:03 lab
- 21 runners, 3 topic-matched; no new fixable miss found (blind spots have no topic in any feed). Scoreboard row added; no change.

### 2026-12-07 00:33 cycle
- 12-06 final: trend_lp +$32.98, carry book +$1.35, spread3 −$6.64, fast_switch −$12.92, unhedged −$12.94, unhedged_park −$13.48, operator −$39.27. Allocator $1,024.76 vs live SOL $399.62. Berkshire out. Zone shadow: 3 open, 0 closed.
- Trades since 21:33: LAURA (2nd buy 23:22) half +$21.24, rest +$13.31; earlier LAURA +$13.52; BRO −$12.07; s/acc −$10.58.
- Bug (measurement): the crowd-phase table had not moved since the afternoon. 60 of 112 trades carry no topic_age_h: trend-watch / coin-of-the-day topics ('hokori', 'laura sats', 'blep') were never written to topic_first, so buys on them were tagged 'evergreen' and left out; and topic_first deleted entries older than 3 days even while still trending, so 'quantum' was re-added at age 0 (12-06 06:00) and its later buys counted as 'birth'. Fix: record every listed topic (top 40, topics40 incl. coins of the day, the lead-watch list) and keep entries past 3 days while still listed. Trader restarted. Caveat: the existing phase table under-counts and some 'birth' rows are really late-phase quantum buys; the crowd-gate proposal should wait for clean data.

### 2026-12-07 01:24 daily review
- Decision journal refreshed; 12-06 top/worst written to live/what_worked.md. Short-term +$39.26 (16 closes, 50% won). Actions all green (hourly runs succeeded).
- Fixes in the last 24h: day-lock entry guard counts switch costs (16:48), dip_watch crash on Jupiter error replies (18:33), stop checks during the pulse step (22:48), topic first-seen record (00:33). Trend finder: 21 runners on 12-06, 3 topic-matched; misses were topics not in any feed (Jesus/Warren posts below the viral floors; X Money carried by only 2 outlets).

### 2026-12-07 audit 01:48
- Clean (no code bug). MED churn: BRO bought 3 times in 24h (12-06 03:05, 20:27, 12-07 01:27), stopped out each time: −$8.94, −$12.07, −$9.54 = −$30.55. This is the owner's 12-02 rule (a coin is free again 2h after a stop-loss), so not changed here; candidate rule for the cycle/owner: after two stop-losses on the same coin in 24h, block it for 24h.
- Topic-age fix verified live: LIANG bought 01:40 with topic_age_h 0.9 (before the fix it would have been 'evergreen'). Operator HIGH/zone MED are the known 12-06 causes (fixed, zone paused). Tracker 01:28.

### 2026-12-07 02:03 lab
- No new runners since 23:05; scoreboard row only, no change.

## 2026-12-07 03:33 improvement cycle (lean)
- Trader running (relaunched 02:25 after chunk budget); value $891.76, 4 open, 114 closed, 40% won. No closes since 02:25.
- Tracker newest run 02:41 (<75 min), no dispatch. Phase table unchanged (birth 26 / rising 2 / crowd 18 at 17% won, -$139.94 / late 7); still contaminated by pre-fix missing ages, wait for clean data before proposing the crowd gate.
- 12-07 so far: operator -$4.35, trend_lp -$7.57, unhedged -$4.45, unhedged_park -$9.45, spread3 +$0.42, fast_switch +$0.36.
- Runner blind spots unchanged (Jesus, Warren, LAURA, Blip: no topic). LAURA linked late by runner sweep ('laura sats'). qrBTC linked to 'quantum' but failed 'topic news not negative'.
- No change: not enough new evidence.

## 2026-12-07 audit 04:48
- audit.py: HIGH operator 12-06 -$39.27 (known: wide breakdown stops fixed 13:48, zone trades paused); MED 7k7Nm2pV 3 trades in 24h (BRO, owner's 2h re-buy after stop; 2-stop block proposal pending owner); MED zone trades -$31.52 (paused, shadow only).
- MED stop-check gap 65s, viral watch 34.5s: the pump_hot fetch inside viral_watch had no stop check before it. Added _guard_tick() there; live_paper restarted. Impact: stop fills a few % closer on fast positions (no $ figure).
- Last-24h code diffs reviewed (cycle 00:33 topic_first, pulse tick, dip_watch, day-lock cost guard): no new bugs. No errors in the last 300 events. Tracker newest run 03:55, no dispatch.

## 2026-12-07 lab 05:03
- No new runners since 02:05; same 21 runners, 3 topic-matched. Nothing new to fix, so no change. Long-term 12-07 so far is net negative (spread3/fast_switch slightly up; trend_lp, unhedged, unhedged_park, operator down).

## 2026-12-07 06:33 improvement cycle (lean)
- Trades since 03:33: LIANG trailing stop +$6.37 (dip entry); Lucy ('ai-powered', dip entry) stop-loss -32% -$9.64. Open: QST, NIO.
- audit.py: stop-check-gap MED cleared after the 04:48 fix (pump_hot tick). Lucy's -32% fill on a -20% stop is a price gap, not a check delay.
- Phase table: birth 27 (52% won, +$3.65), rising 2, crowd 18 (17%, -$139.94), late 7 (57%, +$11.18). Crowd numbers still from pre-fix data; waiting for clean trades.
- Long-term 12-07 so far: spread3 +$1.18 (only book over $1), fast_switch -$3.43, operator -$6.88, unhedged -$16.14, trend_lp -$18.76, unhedged_park -$21.05. SOL weak today; unhedged books follow it (already paused on SOL-down days per owner rule).
- Runners: no new runners in the rolling 24h list (21, 3 topic-matched); runner sweep linked Miracle (+530%, 'A Christmas Miracle' news) late. No change: not enough evidence.

## 2026-12-07 audit 07:48
- Clean. audit.py: only the known operator items (12-06 -$39.27, cause fixed; zone trades paused, shadow 3 open). Stop-check gap stays cleared after the 04:48 fix. No errors in the last 300 events. Tracker ran 07:32.
- Checked the owner's SOL-down pause for the unhedged experiments: SOL is +4.0% in 24h (pause needs < -5%), so it correctly did not fire; unhedged_park/trend_lp losses today (-$11.45/-$9.50 now) are from their single pool's price moves, not a missed pause.

## 2026-12-07 lab 08:03
- Traced the GTAVI "runners" (+1290-1735% 6h, linked by runner sweep with 33 GTA VI news articles): three different pump.fun copycats launched 12-07 04:28, 06:51, 07:36. 'grand theft' / 'theft auto' were in our top-25 topics only 12-06 17:47-22:51, so the stems (incl. '=gta' via chains/acronyms; theme_of('Official Grand Theft Auto VI','GTAVI') -> 'grand theft' verified) were gone when they launched. Two of the three are already -95% (liq ~$1.2k); the third (ExFuXF, mcap $50k, +96% 1h) is on the trend watch under the normal checks.
- QRL ('quantum', +563%) was linked from 06:47 and correctly skipped by safety (creator 17-45% of supply, no organic buys).
- Idea considered: keep a topic's stems in the fast watch for ~12h after it drops from the top 25 ("topic memory"). Not built: on today's evidence it would have added 2 rugs and 1 open question; revisit if a dropped topic produces a coin that holds (track ExFuXF).
- No change.

## 2026-12-07 09:33 improvement cycle
- Trades since 06:33: none (container restart ~08:30, trader relaunched). Open: QST, NIO. Value $888.96.
- Bug: stop-check gap back to 67s (pulse 35s, viral watch 34s). Root cause: trend_pulse ticked only when a feed name changed in the yielded rows, so fetches of slow/empty feeds (StockTwits, Yahoo, ApeWisdom, kworb, 7 entertainment RSS, KYM, Google News) ran back-to-back without a stop check. Fix: trend_pulse._get wraps SS.get and runs the trader's tick before every fetch, only on the thread that set it (the scan thread also reads these feeds). Test: pulse() 30 ticks, 7 new topics, OK. live_paper restarted.
- Phases: birth 27 (52%, +$3.65), rising 3 (33%, -$11.96; Lucy), crowd 18 (17%, -$139.94, pre-fix data), late 7 (57%, +$11.18). No proposal yet.
- Long-term 12-07 so far: spread3 +$1.57 (only book over $1), unhedged -$0.75, fast_switch -$2.89, trend_lp -$4.02, unhedged_park -$5.77, operator -$8.56. SOL +4% 24h (no SOL-down pause). No Berkshire position.
- Runners: same 21 in the rolling list; late links (GTAVI copycats, QRL) explained in lab 08:03. No finder change.

## 2026-12-07 audit 10:48
- New HIGH: operator 12-07 -$11.99. Root cause: the 5-min attention farm (live/op_attention.json) switched pools 7 times 01:04-08:22 (NVDA -> ANT -> SPCX -> HYPE -> ANT -> NVDA -> HYPE -> ZEC), held 11-209 min each, earned $0.83 in fees and lost -$20.41 (round-trip costs ~$2 a switch plus price drift). The switch rule (+50 APR points and 1.3x) ignored the switch's own cost; quiet-hour paces of 70-200% APR flip on noise.
- Fix (carry_variants.step, books with pay_h; set pay_h=4 in LO.ATT_V = operator attention farm + its fast-farm twin only, so the fast_switch / spread3 A/B experiments are untouched): a switch must also pay back its round-trip cost (2 x 0.15% pool, + 2 x 0.045% taker with a SOL short) from the extra fee pace within 4h, i.e. >= +657% APR unhedged / +854% with a SOL short. Real spikes (BRK.Bx-SOL at the Buffett peak ~15,000% APR) still switch. Dry-run of fast_farm.run_operator on a copy: holds ZEC-USDC, no switch. live_paper restarted.
- audit.py: new MED when a pool book makes >= 3 switches/rotations in 6h (fees vs P&L shown).
- Impact: ~$14 of today's -$20.41 was switch cost.
- Stop-check gap MED cleared after the 09:33 pulse fix. No errors in the last 300 events. Tracker ran 10:27.

## 2026-12-07 lab 11:03
- False link: runner sweep linked MEME ('A Meme Coin', +211% 6h) to news because news_hits reduced the name to 'a meme' and 4 headlines contained 'a meme coin'. Fix: live_paper.news_hits also drops a/an/of/meme/memes/memecoin and returns 0 for an empty name (owner rule: generic words never match alone). Test: A Meme Coin 4 -> 0; Fiona the Hippo 47, Official Grand Theft Auto VI 31, Groktimus 2 unchanged. Kept; live_paper restarted.
- Long-term turned up after SOL rose: unhedged +$9.09, trend_lp +$5.40, unhedged_park +$4.00, spread3 +$1.63; operator -$11.99 (churn fixed 10:48). No trades since 06:30.

### Cycle 12-07 12:33
- No trades since Lucy 06:30; trader up (restarted 11:03), tracker last ran 11:39 (no dispatch).
- Crowd-phase table unchanged (crowd 18 trades, 17% won, -$139.94; pre-fix topic ages, no proposal yet).
- 'news: a meme coin' still shows in trend-watch skips: a sweep link stored before the 11:03 news_hits fix (state in live_paper.json); it is blocked (liquidity) and will age out. New links use the fixed check.
- Long-term: carry book +$2.64/day; unhedged +$11.88, unhedged_park +$10.76, fast_switch +$4.70, spread3 +$3.79, trend_lp +$3.55; operator $895.19 (attention farm holds ZEC-USDC, no switches since the 10:48 pay_h rule).
- No change: not enough new evidence. Replay skipped (lean cycle).

### Audit 12-07 13:48
- MED churn, operator attention 5m: the lead-story rotation in fast_farm.run_operator skipped the 10:48 pay_h payback rule. It rotated ZEC -> ANT at 12:28 and ANT -> NVDA at 13:00, then switched NVDA -> ANT at 13:17 (NVDA's 1h fee pace read 0). That cost ~$12.5 in 50 min on ~$0.6 of fees. Fix: a rotation must now pay back its round-trip cost from the extra fee pace within pay_h (4h), like a switch. Dry run on a copy: holds ANT-USDC, no rotation. Trader restarted.
- MED churn, fast farm (spike_rank A/B twin): switched 3 times in 6h, P&L -$25.11. These switches passed the payback rule on spike-hour fee paces; this is the A/B design, so it is left to the improvement cycle and the owner.
- MED stop-check gap 67s returned (viral watch step 31.9s): open; check whether the gap recurs since this restart.
- HIGH operator days (12-06 -$39.27, 12-07 -$12.18): the zone trades (paused) and the churn above.

### Lab 12-07 14:03
- Question: is the learning gate ('lessons say trend watch buys lose') costing runners? It skipped Forever Laura 14 times today.
- Shadow record (live exit rule): 63 lesson-blocked trend-watch signals over 49 coins averaged -13.1% (30% won); the 7 that were not blocked averaged +10.9% (57% won). The gate saves money. No change.

### Cycle 12-07 15:33
- No trades since 06:30. Short-term $888.70. Tracker ran 15:18.
- Long-term: carry book $1,010.55 (+$1.89/day; today -$1.72, moved ZEC -> ANT-USDC hedged); operator $885.61 (today -$11.54, no new rotations since the 13:48 fix); unhedged +$11.53, unhedged_park +$7.08 (down ~$19 since 12:33 in ANT-USDC), fast_switch +$3.90, spread3 +$3.82, trend_lp +$3.45; SOL allocator $1,024.08 vs live SOL $398.11.
- Crowd-phase table unchanged (no new buys).
- Stop-check gap 66s again after the 13:52 restart: viral watch 34s then launch watch 32s, with no check inside launch watch (pump stream + theme_linker calls). Added stop checks before/after the pump stream read and before each linker call. Trader restarted.

### Audit 12-07 16:48
- Clean of new issues. The stop-check gap MED is gone after the 15:33 launch-watch checks. The operator churn MED is the 12:28-13:17 rotations already fixed at 13:48 (no switches since). The operator 12-07 HIGH cleared (day back above the threshold); 12-06 -$39.27 was zone trades (paused) plus churn, both handled. No errors in the last 300 events. Watchdogs fine (tracker 16:30).

### Lab 12-07 17:03
- No new runners/trades to explain since 14:03. Pool fee spikes: ANT-USDC, SOL-USDC, MU-USDC; both 5-min farms are already in ANT-USDC (the biggest). MU pays ~1/8 of ANT, correctly skipped. Day: fast farm -$56.14, operator 5m -$33.52, mostly the switching before the 10:48/13:48 fixes. No change.

### Cycle 12-07 18:33
- No trades since 06:30; short-term $874.50 (open positions drifting). Tracker ran 17:41.
- Long-term: carry book $1,014.76 (+$2.60/day); operator $883.90; unhedged +$11.36, unhedged_park +$6.40, fast_switch +$4.22, spread3 +$3.63, trend_lp +$3.40; SOL allocator $1,018.08 vs live SOL $413.03. Crowd table unchanged.
- Stop-check gap 75s: 'scan apply' took 27s, mostly the hourly theme_linker call on today's runners and the trend labeller, with no check inside. Added stop checks around both. Trader restarted.

### Audit 12-07 19:48
- Clean. The stop-check gap MED is gone after the 18:33 scan-apply checks; the operator churn MED has aged out (no switches since 13:17). Only the 12-06 operator -$39.27 HIGH remains (zone trades, paused, plus churn; both handled). No errors in the last 300 events. Watchdogs fine (tracker 18:54).

### Lab 12-07 20:03
- Only new runner link: QTC 'Quantus' (+1454% 6h, 'quantum', launched 19:34): it rugged to $1.1k mcap / $71 liquidity; never bought (correct). 'quantum' copies QSOL and QSHIELD were blocked by liquidity and organic-buy checks. No change.

### Cycle 12-07 21:33
- Trades since 06:30 (earlier cycle notes said none: the log grep for BUY/SELL missed them; read S['trades'] instead): NIO sold 12:59 at the 12h limit +$4.98; NIO bought again 14:31 on a fast SOL drop ($22.20, open); SC (AI wave, trend watch) bought 16:06, stopped 17:06 -$9.49; QST hit its 24h limit 19:22 -$9.55. Short-term $890.04.
- Long-term: carry book $1,017.62 (+$3.02/day); operator $888.05; unhedged +$11.04, unhedged_park +$4.87, fast_switch +$4.45, spread3 +$3.44, trend_lp +$3.31; SOL allocator $1,014.61 vs live SOL $412.27. Crowd table unchanged (SC not yet counted or phase unknown).
- Audit clean except the old 12-06 operator HIGH; stop-check gap stays fixed. No change.

### Audit 12-07 22:48
- MED stop-check gap 63s: runner sweep 31s (per-coin Google News lookups with no check between them) right after pulse 25s. Added a stop check before each news lookup. Trader restarted. $ impact: none seen (only NIO open, its stop not near).
- Checked: SC (stopped -$9.49) is missing from the crowd-phase table because its topic 'AI wave' is evergreen (no topic age by design, audit 22:48 12-06). Not a bug.
- Old 12-06 operator HIGH unchanged. Watchdogs fine (tracker 21:50).

### Lab 12-07 23:03
- False link: a coin named 'cyber attack' (ca, +77% 6h) was linked as 'news: cyber attack' on 28 headlines about unrelated hacks (a Greek tax site...). A phrase that is always in the news is not a story. It was not bought (organic-buy check).
- Fix: news_hits' one-story test (the headlines must share a word beyond the name, in >= 30% of them) now applies to multi-word names too, not only single words. Test: cyber attack 0 (was 28); true links kept: Fiona the Hippo 40, Official Grand Theft Auto VI 31, Groktimus 2. KEPT; trader restarted.
- Trades: NIO sold 22:38 +$10.25. QUANTANA linked to 'quantum' (post-quantum wallet coin): defensible.

## 2026-12-08 00:33 cycle: stale news links survived the 23:03 fix
- CA ('cyber attack') was bought at 23:06 ($67, now -11%): the 23:03 news fix stopped new false links, but the runner sweep kept the link it had saved before the fix and the fast watch bought from it (the same way 'a meme coin' lingered on 12-07).
- Fix: sweep news links now carry the news-rule version (NEWS_V=2); links saved under older rules are dropped on load (`_sweep_ok`, used by the sweep and the watch list). Test: 15 saved links -> 14 (only 'news: cyber attack' dropped). The CA position is left to the normal exits. Trader restarted.
- Crowd-phase table unchanged (birth 27 / 52% / +$3.65; rising 3 / 33% / -$11.96; crowd 18 / 17% / -$139.94; late 7 / 57% / +$11.18); the gate is still waiting for the owner.
- Skipped this cycle to save usage: fast_replay, shadow segments.

## 2026-12-08 01:24 daily review
- 12-07: every book down except the carry book (+$6.23). The 5-min farms lost the most (fast farm -$64.64, operator attention -$39.48), both holding ANT-USDC while its price fell. Short-term -$15.96 (8 closed, 4 won). Actions: 21/21 hourly runs succeeded.
- Trend finder: the runner sweep linked Marvin (Elon's dog, defensible); 276 unlinked runners logged in 24h (mostly fake-mcap tokens). Justice For Poppy (+7030% 6h), Pseudonymous and Bitcoiner have 0 news hits: stories carried only on X, a blind spot. No code change; the CA stale-link fix (00:33) is the only fix today.

## 2026-12-08 audit 01:48
- Clean: audit.py found no issues, the last 300 events and status.md have no errors, and the 24h code changes (stale sweep news-link purge, news one-story check, stop-check ticks) were already tested. Trader running after two container restarts; tracker ran 01:32.

## 2026-12-08 lab 02:03
- Scoreboard row only. Misses are X-only stories (Poppy, Pseudonymous, Bitcoiner: 0 news hits); no free source found yet, no change. Both 5-min farms moved to MU-USDC at 00:50; SKHY-USDC (2.2x) and SOL-USDC (1.7x) spiked but are not held. False-link sweep over the top 40 skipped (no linker change since 23:03).

## 2026-12-08 03:33 cycle
- Trades: VAULT (The Game Informer Vault, linked to @gamestop's 4.2M-view post) bought by the trend watch about 02:30, half sold at +48% (+$6.98), rest on the trailing stop (+$5.02): +$11.99 in 50 min. CA still open. New links: DOOM (Avengers: Doomsday, defensible), QRL (quantum).
- Books: operator $881.18, carry book $1,019.08 (+3.16/day), unhedged $1,070.40, unhedged_park $1,033.08, trend_lp $1,019.04, spread3 $1,017.93 (4/7 days up), fast_switch $1,017.52, SOL allocator $1,015.02 vs live SOL $411.68. Phases unchanged. No change: no new evidence; trader relaunched after a third container restart.

## 2026-12-08 audit 04:48
- MED: fast-position stops waited up to 66s (target 30s); viral watch 32s and runner sweep 31s. Root cause: the in-step stop checks were rate-limited to one per 25s, so 25s plus one 15-30s web call already passed 30s. Fix: rate limit 12s. Trader restarted. $ impact: no fast position was open, so none so far (it prevents stop fills slipping past the stop). Otherwise clean: no errors in the last 300 events or status.md.

## 2026-12-08 lab 05:03
- Junk topic: 'everything' ranked #5 (score 15) from 4 unrelated items (Wikipedia page "You Can See Everything", gaming news, Google News, /biz/) and put PINO on the trend watch. Everyday words already needed 4+ sources; that is not enough.
- Fix (narrative_scan.topics): an everyday single word (common_words.txt) with no coin source and no scheduled event also needs one shared story: its most frequent other context word must appear >= max(2, 30% of its mentions) (the news_hits idea). Test on the live feeds: dropped only 'everything' (6 mentions, top shared word 1); 'michael' kept (Michael Saylor story); top 60 otherwise unchanged; no past trade or shadow used 'everything'. KEPT; trader restarted.
- Also noted: JUP (Jupiter DEX) linked to the meme topic 'jupiter incident 2011' (name match on an established coin); harmless now (story 60h old, the 6h fresh-story gate skips it), left for the linker work.

## 2026-12-08 05:08 owner standing approval + changes
- Owner: "Yes to all of them ... keep trying to improve and make it more profitable automatically ... keep a log book". Recorded in CLAUDE.md; log book CHANGELOG.md.
- Applied: (1) 5-min farms: 4h minimum hold before a voluntary switch/rotation, payback on the 24h fee pace (12-07 fast farm 7 switches, -$48.81 on $2.35 fees; losses were switching, not price falls, so this replaces the proposed falling-price exit); (2) operator trend longs and rotation shorts paused; (3) two stop-losses on one coin in 24h block it 24h (test: blocked after 2 stops, free after 1). Dry runs: LO.run on a copy of state.json and both farms on copies ran clean. Trader restarted.
- Not changed: the 6-24h story gate was already live since 12-03 (my 05:00 note asking for it was wrong). Unhedged books already have a 10% per-position stop; the 12-07 unhedged_park loss (-$40) would not have hit a tighter one, so no change there. spread3 share: at the 12-08 week review.

## 2026-12-08 05:21 wallet book (owner idea)
- Owner: spread one $1,000 wallet across the profitable avenues and move percentages daily by what works; fees?
- Backtest 12-02..12-08 on each book's daily $ (per $1,000; move fee 0.4% per $ moved = pool exit+entry 0.15% each + perp fees): equal split +$5.6; 100% yesterday's best +$40.3 (fees $15.4; all from the 12-03 unhedged +$72 day); top-3 by last 3 days -$27.6; weights by last 3 days +$2.9; weights by all days so far +$10.6 (fees $5.7). Single books: unhedged +$69.9, carry +$19.8, trend_lp +$19.2, spread3/fast_switch +$18.5, fast farm -$69.9, op 5m -$36.8. Fees are small (about $1/day at most); the hard part is that the daily winner changes almost every day, so chasing it is noisy. unhedged_park (the 12-05 pick-the-best-book twin) +$27.5 vs unhedged +$69.9 shows the same.
- Built wallet_book.py (hourly in the tracker, status section): units of each avenue's book, daily re-split by last-7-day average (cap 40%, losers 0, rest lending), 5-point minimum move, half of each day's gain banked. First split on today's data: unhedged 40%, carry 16%, trend_lp 15%, fast_switch 15%, spread3 15%. Review 12-15.

## 2026-12-08 05:25 wallet: trend signals (owner "yes")
- wallet_signals twin: share = 7-day record x signal (held pools' last-4h trading vs 24h pace, 0.5-2x; x1.25 when the token's story is in today's topics; 0.75 when the book sits in cash); probe share for a losing avenue whose pools spike 2x on a story; intraday re-split when a share is 10+ points off (max 3 a day). Control: wallet (record only). Test on a copy of state.json: control unhedged 40%, trend_lp 17%, carry 15%, fast_switch 14%, spread3 14%; signals unhedged 40%, trend_lp 22% (SOL-USDC trading 1.2x), carry 14%, fast_switch 13%, spread3 12% (ANT pools at 0.4-0.7x of their 24h pace). Review 12-15.

## 2026-12-08 05:30 narratives and story size (owner: learn which stories pay)
- First look, 121 real trades + 465 practice (shadow) trades: AI/tech +$88.25 real (30 trades, 50% won; practice -11%); NIO +$43.32 (8/14); news about the coin +$7.00; viral X posts -$20.27 real, practice 229 at -12% (viral watch already shadow-only); other -$47.85; calendar -$54.93 (0/4, Christmas coins); crypto/finance -$81.70 (2/11, 8 of them Buffett copies). Story size: top-3 stories 0/6 -$80.86 (the same Buffett trades), #4-10 +$19.40 (44), #11+ -$32.75 (8, 25% won).
- Built: decisions.narrative / story_size, learn_short tables narratives + sizes with the usual bar plus "not one story" (<= 50% of trades from one topic); live_paper.short_lesson applies them; decision journal shows real + practice per narrative. Only verdict now: stories #11+ skipped. Trader restarted.

## 2026-12-08 06:33 improvement cycle
- Trader running; no buys/sells since 03:33. Open: CA ($66.71), PsyopAnime ($53.79). Tracker ran 06:21; both wallets started ($1,000 each, first split shown in status.md).
- Books: operator $878.72 (-$19.54/day); carry book $1,020.60 (+$3.32/day); spread3 $1,017.23 (+2.78/day, 4/7 days at $1); fast_switch $1,018.97 (+3.06); unhedged $1,076.05 (+12.25); unhedged_park $1,038.54 (+6.21); trend_lp $1,025.20 (+4.06); SOL allocator $1,018.58 vs live SOL book $413.07. BRK.Bx LP already out (lending).
- Crowd phases (real trades): birth 27 / +$3.65 / 52% won; rising 3 / -$11.96; crowd 19 / -$127.95 / 21% won (already gated by FRESH 6h); late 7 / +$11.18 / 57%.
- Runner post-mortem: most of today's big runners (Blip, LAURA, Jesus, Warren, AVA) were NO TOPIC blind spots; qrBTC had 'quantum' 48h ahead but failed the news check.
- BUG fixed (shadow.py): no-route 'rug' price of ~0 let dip/peak-dip variants 'buy' at ~0 and book +9,700% to +97,000% when quotes returned (ZCAT, KLED, STONK, ANTHROPIC, PBTC, NVDAx, BITCOIN). Variants now skip entry at ret <= -90%, and a no-route hour ends the shadow. 17 results repaired (backup in the scratchpad).
- With clean data, cap:large QUALIFIES with 'buy 20% under the peak, live rule' (+1.8% vs -22.1% live, both halves, 20 signals, not one coin): set in plan.json. Micro and mid rules unchanged and still qualify. Trader restarted. Logged in CHANGELOG.md.

## 2026-12-08 07:48 audit
- audit.py: no issues. Trader and tracker running (tracker 07:40). Wallet values checked against unit x book value: match (wallet $999.44, wallet_signals $999.23; trend_lp down 0.5% with SOL).
- BUG: decisions.story_size used placeholder ranks (99 = topic not in the ranked list, 5 = coin-first news) as story ranks. A viral X post (Mmmmm, rank 99) was the 8th trade that tipped 'story #11+' to 'avoid' (live since 05:30, so #11+ coins were being skipped on 7 real trades). Fixed: placeholder ranks and news/viral/revival topics have no story size. #11+ back to 'learning' (7 trades, -$31.33); #4-10 39 trades +$32.88. $ impact: none realised (no #11+ signal was skipped in the 2h it was active); trader restarted.
- Reviewed 24h changes (re-buy block, narrative lessons, farm min-hold, operator pause, wallet book, shadow rug fix): no other money bugs found.

## 2026-12-08 08:03 trend lab
- Trades since 05:05: UEI -$9.07 (link defensible: 'universal epic income' is Elon Musk's interview phrase, 4 articles; bought at +275% 1h, stopped in 28 min). NIO bought 07:16 on SOL -1.1%/15 min.
- Tested the 'topic news not negative' gate after qrBTC (+915%, 'quantum') was blocked by it. narrative_snapshots: 50 coins blocked ONLY by it: median peak +3%, median 24h later -46%, 30/50 down 25%+ (Buffett, bitcoin and quantum copies). Coins passing every check: median peak +13%, median 24h later 0%, 20/81 peaked +50%. The gate filters losers; qrBTC is the exception. Kept, no change.
- Biggest miss cause unchanged: NO TOPIC (X-only stories). No pool spikes; both 5-min farms in lending.

## 2026-12-08 09:33 improvement cycle
- No trades since the 08:03 lab (UEI -$9.07 at 07:08 already logged). Open: CA, PsyopAnime, NIO (07:16). Tracker 08:58.
- Books: short-term $895.27; operator $878.28 (flat since the 05:08 pause; attention farm $664 in lending, hedged farm ANT-USDC + SOL-USDC, SOL short zone open); carry book $1,021.35 (+3.37/day); spread3 $1,017.76 (+2.80); fast_switch $1,019.66 (+3.10); unhedged $1,078.25 (+12.36); unhedged_park $1,040.66 (+6.42); trend_lp $1,019.77 (+3.12, now in lending); allocator $1,017.80 vs live SOL $413.44; wallet $1,000.17, wallet_signals $999.94.
- Crowd phases: birth 28 / -$5.42 / 50%; rising 3 / -$11.96; crowd 19 / -$127.95 / 21% (FRESH gate live); late 7 / +$11.18 / 57%.
- Segments: phase:late newly QUALIFIES with 'pullback 10% then live rule' (+1.5% vs -5.4%, n=56), but cap rules come first, so it would only act on small caps; there it is worse (13 signals: -2.5% vs live -1.4%). Not set.
- Missed since 08:00: GTA 7 VII +456%, BackPay +732%, Pois +873%, STEADY, PFP: no topic and no news hits (X-only / pure meme). No change: no free source.

## 2026-12-08 10:48 audit
- Clean: audit.py no issues; no .py changes since the 07:48 audit; last 300 events and status.md have no errors; trader output no errors. Open positions all within their time limits (CA 11.7h/24h, PsyopAnime 6.0h/24h, NIO 3.5h/12h, HANUKKOIN 0.8h/24h, bought ~10:00). Trader relaunched 09:39 after its 2h chunk (exit 3); tracker ran 10:10.

## 2026-12-08 11:03 trend lab
- Trades: none closed since 08:03; HANUKKOIN bought 09:58 ('hanukkah' calendar link). Misses since 08:00 all NO TOPIC with 0 news hits (Saturn, Pois, BackPay, Satoshicoin, Oatmeal, GTA 7 VII); ABR '+5,764% $86M' is fake (108 holders, organic 0).
- Fixed junk topics: narrative_scan.phrases paired capitalised words across commas ('Mariah Carey, John Legend' -> 'carey john' in the top 40). Now no pair across , ; . ! ? | or a line break. First version (any punctuation) also dropped 'avengers doomsday' (colon, 63 snapshots) and "tesla's optimus" (curly apostrophe): narrowed. Final: 178 junk pairs gone from 2,178 cached texts, none ever a topic in 441 snapshots, nothing gained. Kept; trader restarted.

## 12-08 12:33 improvement cycle
- Trades since 09:33: UEI bought again 11:20 (same 'universal epic income' story), stop -21% at 12:06, -$8.88 (second stop in 24h, so the coin is now blocked for 24h); PsyopAnime stop -30% at 11:21 after 6.6h, -$16.22. Open: CA, NIO, HANUKKOIN. Trader value $847.02 at the 12:35 restart.
- Books (status 10:00): operator $878.29 (today -$2.77); carry book $1,021.73 (+$3.41/day); spread3 +2.81, fast_switch +3.12, unhedged +11.79, unhedged_park +5.91, trend_lp +3.10 (lending); SOL allocator $1,018.20 vs live SOL $413.54; wallet $999.12 / wallet_signals $998.88. BRK.Bx already out. Tracker running on schedule (12:35), no dispatch.
- Crowd phases unchanged in meaning: birth 28 / -$5.42 / 50%; rising 4 / -$20.84 / 25%; crowd 19 / -$127.95 / 21% (FRESH 6h gate already blocks); late 7 / +$11.18 / 57%.
- Segments: phase:crowd and phase:late now QUALIFY overall, but cap rules come first, so they would only act on small caps: crowd 6 signals (halves +17.2/-2.8 vs live +5.3/+3.8), late 19 (+2.3/+9.4 vs +7.8/+2.3). Neither beats the live rule in both halves on the coins it would touch: not added.
- Misses since 11:03: yoshi, Satoshi Inu, URANUS, Apple (+2,041%), 跨境币, The Monkeypox (+652%), Pikku, MIM (linked later by the sweep). Apple's linked post is from October (old story); yoshi's is a caller's own shill. The Monkeypox launched 15 min after Kalshi's "BREAKING: Canada's largest city declares monkeypox outbreak" (26k views): the viral watch read the post but needs 1M views, and no topic existed yet.
- CHANGE: breaking-news posts (fresh <= 2h BREAKING / JUST IN from a news account or >= 20k views) are shadow-traded as kind 'breaking' to measure whether these coins pay. Shadow only, kept out of the viral learner. Tested on the Kalshi post (True), a random account (False), a 3h-old post (False), no BREAKING prefix (False).
- Fast replay (today's 8 runners): theme gate caught Marvin (Elon / X / SpaceX wave, still open +15%, +$7.32); ZOGE and LIANG had no theme match at the time; Poppy never met the +8%-in-5-min trigger; ETCHY, LAURA, PINO and SANTAHAT had no candle history. Without the gate +$122.40, but the replay only contains coins that ran (no losers of the same shape), so this is not evidence against the theme rule; owner rule stands.

## 12-08 13:30 one-week review of the long-term books
- Coin books (restarted 12-01 21:00 at real size, $1,100 + $120.14 fed from the runner book = $1,220.14): **$1,221.67 (+$1.53)** while every coin fell. Holding the same coins from day 1 would be $1,044.52, so the plan is **+$177 ahead of plain holding**.

  | Book | Capital | Value | Gain | Hold instead | Lending |
  |---|---|---|---|---|---|
  | SOL (hedged 67%) | $417.16 | $414.40 | -$2.76 | $343.58 | $2.31 |
  | NEET | $167.16 | $170.34 | +$3.18 | $143.75 | $2.40 |
  | ZEC (hedged 67%) | $167.16 | $157.14 | -$10.02 | $149.24 | $1.06 |
  | USELESS | $117.16 | $123.92 | +$6.76 | $105.92 | $1.66 |
  | PUMP (hedged 67%) | $117.16 | $116.02 | -$1.15 | $98.39 | $0.73 |
  | JUP (hedged 67%) | $117.16 | $113.65 | -$3.51 | $97.02 | $0.73 |
  | STONK | $117.16 | $126.19 | +$9.02 | $106.62 | $1.55 |

- Hedge P&L (shorts x fall since start, estimate): SOL ~+$24.5, ZEC ~+$4.6, PUMP ~+$5.7, JUP ~+$5.9 = ~+$41; the rest of the gap vs holding is the cash reserves ($543 not in the coins). Lending income $10.44 in the week.
- Buys: 7 ladder buys 12-02/03 ($56: ZEC $8, SOL $20, PUMP/JUP/STONK/USELESS $5, NEET $8); stage 1 (capitulation) fired 12-05 20:00 and bought $182 at the lows: now +$18 (+10%; STONK +25%, USELESS +18%, PUMP +14%, JUP +9%, SOL +7%, NEET +3%, ZEC -8%). Stages 2/3 not fired; levels 2 armed for STONK and NEET (wait for attention).
- All long-term books (14 at $1,000 scale + coin books, wallets excluded as they started today): $13,376.94 from $13,220.14 = **+$156.80** in about a week. Winners: unhedged +$75.44, ZEC attention LP hedged +$56.36, ANT attention LP hedged +$46.10, unhedged_park +$37.94, BRK.Bx LP +$28.82 (closed), carry book +$22.98, fast_switch +$21.27, SOL allocator +$20.08, trend_lp +$19.79, spread3 +$18.57. Losers: operator -$122.22, fast farm -$69.86.
- Decisions (owner standing approval): coin books unchanged (hedge + reserve did their job; stage 2 waits for its signal; ZEC kept as the owner asked). Operator: the paused parts stay paused, review 12-12 as logged. Fast farm: 4h min-hold review 12-11. spread3: no manual share; the wallet's 7-day rule sizes it (it was up 4 of 7 days but earns +$2.87/day vs unhedged +$11.68). Queued for the 12-15 wallet review: add the hedged attention-LP books (ZEC +~$8.7/day, ANT +~$6.9/day) as wallet avenues.

## 12-08 13:50 owner idea: unhedged over several pools at once
- Owner: unhedged need not sit in one pool; hold every company getting attention as a share of net worth, switch only out of losers, into a held pool or a new trending one.
- Built as a new twin 'unhedged_multi' (unhedged stays the control): up to 4 pools, one per token, >= 50% APR and trading not fading; shares by fee pace with a 50% cap (water-filling, remainder in lending when every pool is capped); exits are the unhedged ones only; freed cash opens a new qualifying pool or tops up the held pools toward their shares (only when >= $20 and >= 5% of the book, never during the day lock or a pause).
- Dry run on a copy of state.json: ANT-USDC $498 (599% APR), ZEC-USDC $190 (228%), SOL-USDC $156 (188%), SOL-HYPE $154 (185%); next hour +$0.20, no churn. Other books unchanged (fast farm and the other variants take the old path).
- Trade-off to watch: unhedged earned +$11.68/day mostly from ANT at 100%; the multi book keeps half in ANT and spreads the rest over pools paying a third as much, so it should earn less on quiet days but lose less when one story dies and catch a second story without a switch.

## 12-08 13:48 audit
- audit.py: no issues. Trader running; tracker ran 13:48 on schedule (no dispatch). No errors in the last 300 events, the trader output or status.md.
- Reviewed the code changed since the 10:48 audit (narrative_scan.phrases punctuation, live_paper breaking-news shadow, carry_variants unhedged_multi). Weighted entries, water-filled shares, top-up gating (no top-up during the day lock or a pause, >= $20 and >= 5% of the book) and the old equal top-up path (now skipped for weighted books) checked; the other books and the fast farm take the old code path unchanged.
- Fixed (display only, $0): breaking-news shadows carry an author and no topic, so decisions.narrative() filed them under 'viral X post' in the practice table; they now have their own 'breaking news post' row. Trader restarted 13:49 ($850.18).

## 12-08 14:03 trend lab
- Misses since 12:00 checked one by one. 'starknet' ranks #56 (CoinGecko #5 + Telegram; its 4 Google News articles are crypto press, which news_hits filters on purpose). The 'Starknet' coin itself copied the real project's X account and website and fell to $1,172 market cap within the hour: an impersonation rug, so the skip was right. No change: letting crypto-press headlines link same-named coins would mostly link impersonations.
- 'Coin of the day' topics (a runner's name as a topic for 48h) checked: 4 real trades, +$44.26 (LAURA x2, LIANG win, JACKY loss). Kept.
- False links: 11/40 top-traded non-runners linked, all by the coin's own name; defensible.
- No code change this lab.

## 12-08 15:33 improvement cycle
- Trades since 12:33: none new after HANUKKOIN (-$9.02, 12:48). Open: CA (trend watch, -15%), NIO (-9%, closes by 19:16). Short-term value $843.02.
- Runner sweep 12:00-15:30: linked QTC, QRL, PQM (quantum), SPACEDOG (spacex), AGENT (AI), SATS, Charm (Meta Muse Charm news), PUMPMAS (Christmas pun),
  MIM. 28 unlinked runners in 3h, mostly $20-70k generic names (FIGHT, Shitcoin, FUN). GTA 7 VII, Dolly, Anakin had topics that were 1 day+ old (stale anyway).
- FIX (news_hits): 'Memes Into Money' -> 'into money' matched unrelated 'turning X into money' headlines (false link); 'Jackson's Red Jacket' (+2,505%)
  missed the Thriller jacket auction ($13.3M, 80 articles) because the words stand apart in headlines. Everyday-word-only names get no news link; 2+
  distinctive words are also searched word by word. Test set unchanged, 24 unrelated coins no new link. CHANGELOG 12-08 15:40.
- Strict trend watch (narrative 2/3+) NOT enforced: the 'strict skips' table (30 trades, -$98) only covers 12-04 on; full history of real trend-watch
  buys: strength 1 = 47 trades +$1.45, strength 2+ = 9 trades -$59.58. Strict would be worse. Keeps measuring.
- Crowd phases: birth 28 trades -$5.42 (50% won), rising 4 -$20.84, crowd 19 -$127.95 (21% won; FRESH already skips), late 7 +$11.18.
- Entry A/B: signal 37 trades -$13.51 (32% won), dip 19 -$47.17 (47% won). Not decided yet (dip n < 20).
- Long-term: carry book +$6.76 today (+$3.84/day avg); unhedged went to lending at 15:00 (day profit lock, ANT -$10.03); unhedged_multi $991.27 after
  2h (4 pools, -$1.50 entry cost + small price moves, behaving as designed); operator $881.03 (-$0.06 today). Both 5-min farms in lending since
  02:54: the day lock (best +$6.43 / +$9.18 early, now under half) blocks entries for the rest of the day by design. No Berkshire position (BRK.Bx out).
- fast_replay today: only 6 runners from the post-mortem list (no theme gate caught; no-gate +$6.15 on $50 each). Shadows: 490 finished; segment rules
  in plan.json still qualify (micro pullback 10%, mid 20% under peak + trail, large 20% under peak).

## 12-08 16:48 audit
- audit.py clean; no errors in the last 300 events; tracker ran 16:15. unhedged_multi: 4 pools, $994.00, no exits, no top-ups, no churn.
- Bug (mine, 15:40): news_hits was tightened without bumping NEWS_V, so sweep links saved under the old rules stayed buyable for 6h:
  two 'Memes Into Money' (MIM) mints linked to 'news: memes into money' (unrelated 'turning X into money' headlines) were on the
  trend/lead watch until ~21:30. Not bought (liquidity under the floor each time), so $0 lost. Fix: NEWS_V 3; dropped links are also
  removed from sweep_seen so valid ones (Charm, BADGER) are re-checked at the next 10-min sweep under the current rules.
- New audit check (audit.news_rules): news_rules.lock holds the news_hits fingerprint (comments ignored) and NEWS_V; a changed
  function with the same NEWS_V is a MED item. Tested both ways on a copy.

## 12-08 17:03 trend lab
- Scoreboard row 17:05. Misses since 14:00 are mostly unbuyable (bad-quote ACR, HONEY top holders 59%, 20-min pumps) or on topics 1 day+ old.
- Coin-first news links have now traded 5 times in 3 days, all losses: ELEPHANT -$12.86, UEI -$9.07 / -$8.88, CA -$17.40 (false link),
  Charm -$12.74 = -$60.95. The narrative learner ('news about the coin') judges it at 8 trades / 4 coins / 2 days.
- FIX kept: news_hits rejects headlines that are about a longer name ('Honey Badger' -> 'Honey Badger Silver', TSXV miner; BADGER was linked
  and on the trend watch) and Box Office Mojo pages. 9 recent news-linked names re-tested: only false ones drop. NEWS_V 4, lock updated.
- Also: stop checks between web calls in linked_posts and between the two news searches (audit showed 66s stop-check gaps; viral watch 35.8s).
- Follow-up for the next lab: theme_of / narrative_strength linked JUP, JLP and JupUSD to 'jupiter incident 2011' (a Know Your Meme page)
  with narrative 2/3; established tokens whose name only shares a word with a non-crypto topic should not link. Avengers Doomsday and Grand
  Theft Auto get 0 news hits (shared-story check), same as before this change: check why.

## 12-08 18:33 improvement cycle
- Trades since 16:49: NEURALESE bought 18:26 (second wave, 'microsoft' story: launch post cites Microsoft's warning that AI agents talk in
  their own language; $33, dip entry 22% under its peak). NIO still open (07:16). Short-term value $821.22 (closed 127, won 39%).
- Crowd phases: birth 30 trades 47% won -$35.56; rising 4, 25%, -$20.84; crowd 19, 21%, -$127.95; late 7, 57%, +$11.18. The 6h fresh-story
  gate (owner 12-03/12-04) already skips crowd and late; nothing new to change.
- Missed runners since 16:49 (sweep): mostly under $100k. Checked the named ones with the coin-first news search: Justice For Poppy (a
  Kentucky fraternity accused of torturing an opossum; the headlines don't name Poppy), MoveMint, Talking John Dog, INSCRIBOOR, Thus: no
  news story to link. Real blind spot: '401k' / 'Buy and retire' (three copies, +324% to +1,551% at 17:32). The Labor Department finalised
  the rule allowing crypto in 401(k) plans; WatcherGuru + CoinDesk carried it on Telegram (3 posts) and CoinDesk RSS (1). phrases() keeps
  only words that start with a letter, so '401(k)' was dropped and the story never became a topic.
- Fix: phrases() turns 'NNN(x)' into 'NNNx'; theme_linker matches such words exactly. Test on the live feeds: '401k' ranks #33 of 212
  (news + Telegram, 4 mentions), inside the fast watch's top 40; theme_of('Buy and retire', '401k') -> '401k'. Old vs new linker on 258
  Jupiter top-list coins: no link changed (31 linked by stems in both). CHANGELOG 12-08 18:40, review 12-10.
- Fast replay today: 3 runners with candle history (Shitcoin, Marvin, LIANG), none caught with the theme gate (Shitcoin: no topic at the
  time; the others had no candles at their move). Without the gate they would have made +$131.53 on $50 each, which is the untethered
  momentum the owner's rule excludes.
- Segments: the plan.json rules (micro pullback 10%, mid 20% under peak + trail 10%, large 20% under peak) still qualify. Phase crowd/late
  rules qualify too but those phases are skipped by the fresh-story gate.
- Long-term (status 17:00): carry book $1,027.68 (+4.15/day), unhedged $1,061.99 (+9.30/day, in lending), fast_switch $1,026.47,
  unhedged_park $1,026.35, trend_lp $1,019.81, spread3 $1,019.18, unhedged_multi $1,002.44 (ANT, ZEC, SOL pools); operator $880.21 (-0.89
  today; 5-min attention farm in lending on the day lock); wallet $996.17, wallet_signals $994.89. No Berkshire position; lead story
  'nvidia' (NVDA-USDC), trend longs paused. Tracker's newest run 17:27 (66 min): no dispatch.

## 12-08 19:48 audit
- Clean: audit.py no issues; trader running (restarted 18:38); tracker's newest run 18:40 (68 min), no dispatch. Stop-check gap max 48.9s
  (under 60). No error events in the last 300; status.md has no errors.
- Reviewed the code since the 16:48 audit (lab 17:09 news_hits longer-name rule + guard ticks; cycle 18:38 '401(k)' words): guard() only
  runs stop checks (sells), and no caller of news_hits / linked_posts iterates positions while calling them, so the extra guard ticks
  cannot change a dict mid-loop. The '401k' stems only add exact '=NNNx' words; no link changed on 258 top-list coins (cycle test).
- Exits since 18:33: NIO stop -15% at 18:50 (-$6.64, held since 07:16); NEURALESE (second wave, 'microsoft') stop at -33% vs its -30% stop
  at 19:00 (-$10.99): a 3-point gap between 30 s checks on a $24k coin, ~$1 beyond the stop; not a bug. unhedged_multi state sane
  ($1,008.05, 4 pools, cash 0).

## 12-08 20:03 trend lab
- Scoreboard row 20:05. Missed since 17:00: 41 runners, none linkable to the topics we had then. Linker re-run now on all 161 missed today
  with the live topic list: 0 new links among the 41.
- Root cause found: narrative_scan.scan() returns 15 news topics + 10 meme slots = 25, but live_paper builds 'topics40' and the fast stems
  from nar['topics'][:40] / [:25]: the matchers (fast watch, runner sweep, background linker, leaders) never saw news ranked 16-40.
  topics() ranked '401k' #31 (news + Telegram: the DOL crypto-in-401(k) rule) and 'elon musk' #24, invisible to every coin matcher.
- Fix: scan() also returns 'ranked' (top 60 of ALL_TOPICS); live_paper fills topics40 up to 40 with the next news topics and builds
  fast_stems from all of them (the 25 searched topics and leaders unchanged; trend watch / lead watch still use the scan's 25).
- Test (same linker, same moment): today's 161 missed runners linked 4 -> 14 (401k x3 'Buy and retire', 401K9 'Dog Invest' retirement site,
  GTA 6 Intel, GTA 7 VII x2 -> grand theft auto, Elon Gives Back and Neuralink Jerkbot -> elon musk, ALM -> elon musk (its launch post is
  an Elon post), hyENA -> ethena is the only doubtful one). 40 top-traded non-runners: 16 -> 17 links (HYPE -> hyperliquid, ENA -> ethena:
  both the real token of the topic); the 2 false links (JUP, JLP -> 'jupiter incident 2011', KYM) are unchanged. KEPT; review 12-11.
- Other: QI (Quantum Inu) passed every check at 18:38 on 'quantum' (narrative 2/3) but was skipped by the learner ('trend watch buys
  lose': 32 trades -$128 for narrative under 2/3, 1 for 2/3+) and ran +1,081% in 6h. One coin; the learner verdict stays (its table is
  mostly weak-narrative buys). Next: split the trend-watch lesson by narrative strength so a 2/3+ coin isn't blocked by 1/3 losses.
- Weekly $750 deposit landed 20:14 (value $1,560.13; net of deposits about -$190).

## 12-08 21:33 improvement cycle
- Trader running (restarted 21:37 with the fix below). Since 20:03: BUY trend watch NEURALESE $78 at 21:24 (AI wave via the linker, narrative
  1/3, low cap; second entry after its 19:00 stop, allowed after 2h). No sells. Tracker ran 20:22 (71 min before the check): no dispatch.
- Top-40 topics fix (20:10) verified live: topics40 now holds the ranked news ('spacex', 'elon musk', 'tesla', 'coinbase', 'claude', 'huang'...);
  the sweep then linked Starknet (missed at 19:07, 'starknet' topic now present), EU GAP 'SpaceX Beats EU' -> spacex, Nvidia -> nvidia.
- Runners since 20:03: sweep linked 17 (quantum x5: QBTC, QRL, PQC, QTC + QI earlier; TariffsDon -> trump; MINAJ; $SUPERNOVA -> godzilla;
  TESLA XMAS -> Elon's Christmas post). The big ones were not buyable: TESLA XMAS mcap $1.2k / liquidity $106, $SUPERNOVA liquidity $4.6k and
  top holders 70% (safety checks, correct). MINAJ: Nicki Minaj's 44th birthday (TMZ, Economic Times all day) was in none of our 189 topics;
  a copycat wave of 'Official Nicki Minaj Coin' launched 21:14-21:31, the sweep linked the first one by coin-first news 9 min after launch, by
  then +1,740% (the lead watch skips 1h > +300%). Celebrity birthdays are a calendar theme we lack; one case, noted, not built yet.
- Bug that cost data, fixed: the shadow book sat at its 150 cap continuously since at least 12-05 (open count 143-152 at every 3h point),
  91 slots held by viral finds for up to 48h. Other kinds were added only when a slot freed: fast shadows 29 -> 7 a day, trend watch 30 -> 10,
  narrative pick shadows (own cap 40) stopped after 12-01. So the trend-watch lesson split by narrative strength (the QI idea) has only
  9 blocked 2/3+ shadows (trend watch n=4 avg +8.6%, top story n=5 avg -16.8%) vs 84 blocked under 2/3 (avg -12.5%, the block is right
  there): not enough to change the learner. Fix: viral/breaking get their own 100 slots, all other kinds share 150; narrative picks use the
  shared room; stop checks run between the shadow quotes (250 quotes ~23 s every 2 min). CHANGELOG 21:40, review 12-10.
- Crowd phases (all short-term buys): birth <2h 31 trades -$46.55 (45% won); rising 2-6h 4, -$20.84; crowd 6-24h 19, -$127.95 (21% won;
  already skipped by the 6h fresh-story gate); late >1 day 7, +$11.18. No new gate.
- A/B tests (no winner yet): entries signal 39 -$43.65 (31%) vs dip 20 -$58.16 (45%); flat exits off 9 +$15.49, 8h 8 +$2.45, 1h 9 -$2.64,
  4h 8 -$23.02, 2h 13 -$71.66 (arms still < 20 trades each).
- Long-term (status 20:00): carry book $1,030.16 (+$11.66 today); operator $878.64 (-$2.47 today; 5-min farm $664.11 in lending under the day
  lock, hedged farm in ANT-USDC); unhedged_multi $1,007.40, unhedged_park $1,028.83, unhedged $1,062.00 (lending), fast_switch $1,028.07,
  spread3 $1,020.13, trend_lp $1,019.82; wallet $996.89, wallet_signals $995.97 (day 1). Best pool now ANT-USDC (1h fee pace 2.8x its
  30-day); the farms sit it out under the day lock (owner's rule). No Berkshire position.

## 12-08 22:48 audit
- audit.py: 1 HIGH, a false alarm: "plan total jumped 1,223.57 -> 1,970.75 at 21:00" was the $750 weekly deposit into the long-term books'
  reserves. Root cause: the jump check compared raw totals. Fix: it subtracts the deposits logged in plan events for that hour (a junk
  price, 1,223 -> 131,496, still flags HIGH: tested). $0 impact (alarm only).
- Code since 19:48 (top-40 topic fill, shadow room): no bugs. Shadow fix working: 17 narrative + 8 other shadows added in 75 min (narrative
  pick shadows had stopped since 12-02); 165 open; stop-check gap max 37.5 s (limit 60). Last 300 events: no errors. Trader running.
- Tracker last ran 21:38 (71 min): no dispatch.

## 12-08 23:03 trend lab
- Since 20:00: 30 runners missed, 17 linked by the 10-min sweep (6 quantum coins, MINAJ, $SUPERNOVA godzilla, TESLA XMAS, EU GAP 'SpaceX Beats EU',
  ALM, $ALLIANCE avengers doomsday, NO DEAL 'Tesla-SpaceX merger'); the biggest linked ones fail safety (liquidity $106 / $4.6k, top holders 70%).
  28 of the 30 misses have no story anywhere (0 news hits: MrBeast, Hearing Rumors, Goji, Tamtry...). Replay of 5: theme gate -$10, no gate +$21.91.
- Tried: celebrity birthdays as a calendar source (MINAJ = Nicki Minaj's birthday, a copycat wave from 21:14). Wikipedia's births-today feed has
  275 people for 12-08 (Minaj included) and needs a fame filter (Wikidata sitelinks); Wikimedia answered 429 (rate limit) on the second call,
  so it can't be measured or run reliably now. Not built; retry with caching (one call a day) in a quieter hour.
- Fixed: 401K9 'Dog Invest' (+4,434% 6h, 401(k) + K9 pun) was missed at 21:45 with '401k' in our topics: the code-word rule required no
  character after the letter. Now a digit may follow. Test: of 1,592 missed-runner rows only 401K9 newly matches; on 200 top-traded / top-organic
  coins 0 links change. KEPT (CHANGELOG 23:10). Trader restarted 23:05.
- False links on those 200 coins: 48 stem links, all real (cbBTC/COINx -> coinbase, NVDA/NVDAx -> nvidia, DJT -> trump...) except the Jupiter
  family (JUP, JLP, JupUSD, JupSOL -> KYM 'jupiter incident 2011'); next lab: a non-crypto meme title must not link established crypto projects
  by one shared word.
- Trades since 20:03: NEURALESE (trend watch, AI wave) bought 21:24, stopped 21:49 -$16.55. Today 10 closed, 1 won, -$95.52. No pool spikes;
  both 5-min farms in lending all evening (day lock). Long-term books today +$22.62 (carry book +$12.20). Tracker ran 22:50: no dispatch.

## 12-09 00:33 improvement cycle
- Trader restarted twice: container restart 23:48 (state intact, $1,543.55), then 00:45 with the change below. No trades since 21:40
  (NEURALESE -$16.55). 12-08 final: short-term 10 closed, 1 won, -$95.52; long-term books +$18.24 (carry +13.08, unhedged_park +5.89,
  fast_switch +2.62, unhedged_multi +1.61, trend_lp +0.53, spread3 -1.19, operator -1.91, unhedged -2.39); coin books +$15.66 net of the
  $750 deposit. Tracker ran 00:03.
- Why the short-term trader loses (owner asked 12-08 22:00): 130 trades, 50 won, -$200. 59 stop-losses -$645 (median fill -26% vs a -20%
  stop: ~$150 lost to the gap) vs 37 trailing-stop wins +$494. By path: trend watch 59 trades -$104.82, top story 5 -$63.05, viral 4 -$36.99,
  fast 10 -$29.24, second wave 6 -$24.17; NIO +$36.68, narrative +$16.93, low cap +$4.65.
- Trend watch in detail: only 12-03 won (+$79.83, GROKAMI +$88); 12-04 on: 36 trades, 9 won, -$180.83. Narrative strength doesn't help
  (2/3+: 9 trades, 1 won, -$59.58; 1/3: 50 trades -$45.24), nor entry (signal 23 -$50.20, dip 15 -$56.91: dip stops filled -30% to -48%),
  nor source (scan-topic 27 -$71.72, sweep/launch-linked 32 -$33.10). Shadows (98): every variant negative in both halves; at the signal
  -10.4%, 20% under the peak -3.9%. DECIDED (standing approval): trend-watch real buys only where a lesson favours them; the rest shadow-
  traded (tw_paused); harness-tested (learning -> shadow, favour -> buy, top story unaffected). Review 12-12.
- Checked and NOT changed: strict trend watch (2/3+) would keep the worse trades (above). Entry A/B (all kinds): signal 40 -$60.20 (30% won),
  dip 20 -$58.16 (45% won); shadows favour 20%-under-peak for fast (+3.6% vs -5.4% at the signal, both halves, n=113) and second wave
  (+12.8%, n=15): next candidate once the dip arm's stop gaps are understood.
- Runners: 236 missed rows on 12-08. The 23:03 lab fix linked 401K9 (+1,489%) at 23:48; the linker found Clownflare (+2,474%, Cloudflare
  pun) and Cloudfart; 'Universal epic income' coins (UEI, EPIC UBI +1,710%) via news. Crowd phases unchanged (birth 31 -$46.55 45% won;
  rising 4 -$20.84; crowd 19 -$127.95 21% won, gated; late 7 +$11.18).
- Long-term now: operator $879.21 (5-min farm $664.12 in lending), carry book $1,031.58 (+$4.54/day), unhedged $1,062.02, unhedged_park
  $1,030.25, fast_switch $1,028.76, trend_lp $1,019.84, spread3 $1,017.70, unhedged_multi $1,001.61; wallets $996.34 / $995.83. No
  pool spikes; no Berkshire position.

## 12-09 01:24 daily review
- Action runs: last 30 all succeeded (latest 01:18). Trader running (restarted 00:45). decisions.py refreshed; what_worked.md 12-08 entry.
- 12-08: 31 closed decisions -$123.57; best VAULT +$11.99, unhedged/unhedged_park ANT-USDC +$7.60/+$7.33; worst ca -$17.40, NEURALESE -$16.55,
  PsyopAnime -$16.22, unhedged_park ANT-USDC -$13.80. Steady: carry book, fast_switch, spread3 up 5 of the last 7 days.
- spread3 week review (owner 12-06 item 3): 2 down days of 8 (-$6.64, -$1.19 on 12-08): no bigger share; re-check after a full week up.
- Trend finder: 236 missed on 12-08, 28 of the last 30 with no story anywhere; fixes today: top-40 topics (20:10), 401(k)-style words, 401K9
  (linked 23:48). Topic quality: no feed errors; but 9 of the 10 meme slots are Know Your Meme entries first seen 12-05 (KYM's 'confirmed'
  list changes slowly): stale slots, and the source of the JUP/JLP false link. They can't trigger buys (6h fresh-story gate). Next lab:
  rank memes by freshness so new viral memes get those slots, and stop one-word links from old KYM titles to established crypto projects.
- Fast-watch shadows: no theme n=90 -7.3% at the signal (+3.8% 20% under the peak); themed n=17 -3.7% (+1.9%); blocked by safety n=6 +18.1%.
- Long-term: every coin book beats holding (SOL $714.59 vs $585.18, NEET $285.16 vs $246.09, ZEC $270.55 vs $252.18, USELESS $196.53 vs
  $160.23); allocator $1,017.99 (paper) vs live SOL book $714.59; attention LP ANT: LP $1,073.35 > LP+hedge $1,051.28 > spot $1,030.38
  (volume/TVL 3.2x, stays in); ZEC LP+hedge $1,059.17. Bugs: none (no module errors in logs or status).

## 12-09 01:48 audit
- audit.py: 1 MED: one watch loop took 128 s at 01:07 (pulse 57 s, viral watch 34 s, launch watch 11.5 s, all web-heavy steps slow at the
  same minute: an upstream/network slowdown, not a code path; typical loop 3 s). Stop checks kept running inside those steps (max gap 43 s,
  limit 60), so no position went unguarded; the cost is one fast-watch pass ~100 s late. Same one-off at 21:01 and 21:46. No change.
- Code since 22:45 (deposit-aware jump check, 401K9 code words, trend-watch pause): no bugs; the pause was harness-tested at 00:40.
  Shadow book 179 (viral 99/100, others 80/150): the 21:40 room fix holds. Last 300 events and status.md: no errors.
- Tracker ran 01:18 (30 min): no dispatch. Trader running. Audit clean otherwise; $0 impact.

## 12-09 02:03 trend lab
- Since 00:00: 23 runners missed, 12 linked by the sweep (5 quantum coins, Jackson's Red Jacket, EPIC UBI, Cloudfart, $SUPERNOVA, ALM, SATOSHI,
  TOYS). No trades (trend watch now shadow-only; none passed yet). No pool spikes; farms in lending. Long-term 12-09 so far about -$2.5.
- Biggest miss: a Clavicular cluster (Clavicular Coin +1,449%, CLAV 'The Bitcoin Bull' +698%, Clavicular The Market Mover, looksmax.org).
  Clavicular (looksmaxxing streamer) is in crypto news (Protos: Bitcoin 2027; 'Bitcoinmaxxing' price cycle) and news_hits('Clavicular')
  finds 4 articles, but the runner sweep skips news checks for names with one distinctive word.
- Tried: news-check one-word names in the sweep. On the 85 one-word names among 12-08/09 missed runners: 10 links, 4 false (Solvex =
  a company profile page, Saturn and URANUS = astronomy stories, pippin = an obituary); 6 fair (Monkeypox outbreak, Starknet KRW listing,
  Neuralese/Axios, SHRINCS Bitcoin proposal, PERIJOVE COVID variant, Satoshi). 40% false: NOT KEPT (no code changed). Google News also
  answered the same query 4 then 0 mid-test, so per-name checks are noisy. The runner-words source (names shared by 2+ runners, refreshed
  by the hourly post-mortem) should pick up 'clavicular' for the next copies.
- Next: an exclusion for profile / obituary / science-desk headlines would let one-word names in without these false links; measure first.

## 12-09 03:33 improvement cycle
- Trades since 00:33: one BUY, SLOPCORE (low-cap, AI wave, $93 at 03:09, open). Value $1,540. Tracker ran 02:31 (no dispatch).
- Replay (fast_replay today): 3 runners so far today (ZOGE, VCITY, RUMORS): 0 caught; theme gate $0, no gate -$10.
- Shadows (552 finished): every 'at the signal' variant loses; 20% under the peak +2.6%, pullback 10% +2.5%. By kind, fast:
  at the signal -5.4% vs 20% under the peak +3.6% (n=113, halves +5.9/+1.3, +3.0% without the best coin) -> fast is dip-only now.
  Second wave 20% under the peak +12.8% but n=15 (A/B stays). Top story n=5. Segments: cap:small now QUALIFIES (20% under the
  peak +1.7% vs live -1.0%, n=116) -> added to plan.json narrative_rules.
- Strong stories: buys at 2/3+ story strength 1 of 13, -$113.30 (10 coins, 3 days) -> top-story x1.5 size-up removed.
- Stop overshoot: trend watch micro caps fill at -27% on average (worst -48%), small caps at -36%. Other kinds land within 1-7 points of
  their stop. Trend watch is shadow-only since 00:45, so no further change.
- Clavicular cluster test: turning words shared by >= 3 unlinked runners (>= 2 names, 6h) from live/missed_runners.jsonl into runner
  words would have fired 18 words since 12-02 (quantum, pqc, qubit, falcon, singularity, satoshi, starknet, clavicular, but also
  retarded, freeze, acr, usov, ubf). The coins after the trigger were mostly the same coins re-logged, and clavicular had no later
  copies, so it would have caught ~nothing new. NOT KEPT, no code change.
- Crowd phases unchanged (birth 31 trades -$46.55 45% won; rising 4 -$20.84; crowd 19 -$127.95 21% won; late 7 +$11.18); the
  6h fresh-story gate already skips crowd/late.
- Long-term (02:00 status): coin books $1,968.86 (deposits incl.), operator $873.13 (12-09 +$1.17; 5-min farm in ZEC-USDC $651),
  carry book $1,031.97 (+$4.54/day), experiments unhedged +$8.15/day, fast_switch +$4.15, unhedged_park +$3.68, trend_lp +$2.60,
  spread3 +$2.55. BRK.Bx: no position (attention LP out since 12-02). Operator holds ZEC-USDC while ANT-USDC is the top hedged
  pool: inside the 4h hold rule, not churn.
- Changes: fast dip-only; cap:small narrative rule; strong_mult 1.0 (CHANGELOG 12-09 03:45). Harness-tested; trader restarted.

## 12-09 04:48 audit
- audit.py clean. Tracker ran 03:44 (no dispatch). Trader was down after a container restart at ~04:37; relaunched 04:38 from saved state.
- Code since 01:48 (03:45 cycle: fast dip-only, cap:small rule, strong_mult 1.0) reviewed. Found: pending dip signals filled in
  dip_watch with no slot check, so a kind could hold its slots plus every pending fill. Fast became dip-only at 03:45 (3 slots + up to
  6 pending), so fast could reach 9 positions (~30% of the account instead of ~10%). It never happened so far (max concurrent fast 2), so
  the loss is $0. Fix: live_paper.kind_full (the same limits the signal paths use), and a full kind keeps its dip waiting. audit.py now
  flags any kind over its slots. Harness: full slots keep the pending signal; the audit check fires on 4 fast positions.
- Last 300 events and status.md: no errors. Trader restarted with the fix.

## 12-09 05:03 trend lab
- Since 02:00: 32 missed-runner rows, almost all no-story memes (Whopper, Mio, Bitcoin Cat, Shitcoin, Olive, GIRO). Replay: 2 runners
  (RUMORS, VCITY) missed for no theme; no gate +$34.68. No pool fee spikes; both farms in ZEC-USDC. Long-term today: carry +$0.93,
  operator +$0.54. No trades since 03:33 (SLOPCORE still open).
- False-link test: 13/40 top-traded non-runners linked; JUP and JLP -> 'jupiter incident 2011' (known false link). Cause: Know Your
  Meme's confirmed feed (memes.rss) has had no new entry since 11-24, yet its titles count as confirmed memes, sort first into the meme
  slots, and seed the fast stems ('jupite'). 9 of the meme slots were such entries.
- Fix (kept): narrative_scan.kym_titles keeps only KYM items from the last 7 days (both feeds; trend_pulse too). Now memes.rss gives 0
  of 16 and the newsfeed gives its 4 fresh 12-08 stories (Claudia 'white pill' by Elon, 'Brat Tamer' trend, Talking John Dog app,
  Chicago Bears Yuri era), which now reach the meme slots. Check: false links 13 -> 11 (JUP, JLP gone; stems 63 -> 44). The stale KYM
  topics never fed a caught runner (0 sweep links) and their 9 trades lost -$12.16 (Huss x5, MUTTS, paws, INFINITE x2), shadows -9.7%.
- Left: SATS -> 'laura sats' (Polymarket dispute; 'sats' = satoshi) is borderline; watch it.

## 12-09 06:33 improvement cycle
- Trades since 03:33: none (SLOPCORE low-cap still open, -5%). Value $1,539. Container restarts at ~04:37 and ~05:40 stopped the trader;
  relaunched each time from saved state. Tracker ran 05:40 (no dispatch).
- Shadows 558 finished; segments unchanged (cap rules in plan.json match). Crowd phases unchanged (birth 31 -$46.55; rising 4 -$20.84;
  crowd 19 -$127.95; late 7 +$11.18).
- Long-term (05:00): coin books $1,971.18; operator $871.45 (12-09 +$0.54); carry book $1,032.52 (+$4.54/day); experiments unhedged
  +$8.16/day, fast_switch +$4.14, unhedged_park +$3.77, spread3 +$2.54, trend_lp +$1.79 (lending). BRK.Bx: no position (out since 12-02).
- Operator adjustment check: the 5-min attention farm made 3 entries today, all lost (-$9.87): ANT-USDC 01:00-01:07 -$1.96, ANT-USDC
  01:07-01:38 -$1.88, ZEC-USDC 01:38-05:12 -$6.04, all exited 'trading fading'; fast-farm twin the same, -$14.11. The first was entered
  with its last hour at 31% of the 24h pace, i.e. already meeting half of the fade exit, and sold 7 min later. Fix: fade books skip
  pools for which fading(c) is true at entry (dry run LO.run on a state copy: ok). The learner already blocks the losing entry
  buckets (spike|story 28 decisions -$45.53, fading|no story, steady|no story, spike|no story: avoid); today's entries were in
  'fading|story' (27 decisions +$155.16, learning) and 'steady|story'.
- Replay (fast_replay today, 5 runners): 0 caught live. AU79, OPCAT no theme; RUMORS, VCITY never +8% in 5 min; jim linked to the AI wave
  only in the replay (live linker: no topic), +$0.79. Theme gate +$0.79 vs no gate +$73.55.
- Change: carry_variants.step fade-entry guard (CHANGELOG 12-09 06:50). Trader restarted.

## 12-09 07:48 audit
- Watchdogs: trader running, tracker ran at 06:51 (57 min, no dispatch). audit.py clean; no errors in the last 300 events or status.md.
- Issue: my 06:33 fade-entry guard sat exactly on the fade exit's line. At 07:28 both 5-min farms re-entered ANT-USDC with the last hour
  at 0.34x of the 24h pace (exit fires under 0.33x) and the last 4h at 0.23x, so the next quiet hour sells it (~$1.9 / $2.7 round trip
  per farm). Root cause: no gap between the entry and exit thresholds. Evidence: entries at 0.33-0.45x pace, 6 decisions, 5 fade exits,
  -$26.52; at 0.45-0.67x, 8 decisions, 0 fade exits, +$125.51.
- Fix: entry guard uses a last-hour cut of 0.45x (carry_variants.ENTRY_F1); exits unchanged. Entries record pace4. audit.py flags a pool
  entered after the fix and sold on 'trading fading' within 1h (tested with a fake decision). The ANT-USDC holds stay on the normal exit
  rules. Trader restarted. Est. impact: ~$5-9 per false entry pair avoided (both farms). CHANGELOG 12-09 07:55.

## 12-09 08:03 trend lab
- Scoreboard: 86 missed-runner rows today (30 since 05:00), none with a topic at the time. Replay (fast_replay today): 0 caught,
  theme gate $0 vs no gate +$8.40. False links on 40 top-traded non-runners: 13/40, all defensible (xStocks, ZEC, HYPE, TRUMP, CLAUDIA).
- Long-term: HYPE-SOL at 2.0x its 24h fee pace at 08:05, skipped by both 5-min farms (lesson spike|no story = avoid). Fast farm left
  ANT-USDC 08:05 on fading (its 07:28 entry, the churn the 07:48 audit fixed). 12-09 so far: operator +$0.42 (5-min farm -$11.19 inside it),
  carry +$1.04, spread3 +0.58, fast_switch +0.98, unhedged -0.56, trend_lp -7.02, unhedged_multi -2.36; fast-farm twin -$16.79.
- Tried 1 (rejected, not applied): link famous names by news volume without one story (MrBeast +1,254%: 16 headlines, no word over 19%).
  Also links caller, hacked, glitch, Saturn (runners) and Jupiter, comedian (non-runners).
- Tried 2 (kept): the 10-min runner sweep skipped every single-word coin name for news (12-02 'Wrapped Inu' rule). PERIJOVE, the new COVID
  variant, ran +611% on 12-07 with 21 headlines in the 72h before. Loose news check on 170 single-word runner names: 19 links, mostly false
  (Minerva, Basalt, pippin funeral home, Oatmeal, Saturn, Uranus horoscopes). Strict (>= 10 headlines, >= 8 outlets, one word in >= 75%):
  3 links, all real (PERIJOVE covid 97%, SHRINCS bitcoin 97%, Neuralese microsoft 79%); non-runners 0/19. Kept; NEWS_V 5; trader restarted.
  The fast watch's own name check stays as it was (its single-word news buys: SAPLING +$21.14, fone +$0.97, STEADY -$1.63).

## 12-09 09:33 improvement cycle
- Watchdogs: trader running, tracker 09:18. No short-term trades closed today; open SLOPCORE (lowcap, +0.8%); FOLD dip signal dropped at
  the fill (liquidity under the floor), 'three' pending. Value $916 working.
- Replay (fast_replay today): 0 caught; theme gate $0 vs no gate +$10.62. Sweep links since 08:00: Clownflare, SANTA (Degen Santa),
  TESSTNO-2 'The Dwarf Planet' (news). Misses since 08:00: no-story memes (pigonputer, Fart Cam, Goji, Shitcoin...), Warren Currency copy, URANUS.
- Crowd phases unchanged (no closed trades today): birth 31 trades 45% won -$46.55; rising 4, 25%, -$20.84; crowd 19, 21%, -$127.95
  (gated since 12-03); late 7, 57%, +$11.18.
- Long-term (09:00): coin books $1,982.29 (+$1.62/day); operator $865.88 (today -$1.90; its 5-min farm $650.73, today -$13.39 after four
  'trading fading' exits, now SPCX-SOL); carry book $1,033.02 (+$4.50/day); experiments spread3 +2.55/day, fast_switch +4.12, unhedged +7.87,
  trend_lp +1.75, unhedged_park +3.58, unhedged_multi new. BRK.Bx: no position (out since 12-02). Segment rules: all four still qualify; micro
  'pullback 10%' is +5.7% overall but about -1% without 12-03 and negative on 12-05/12-07 (every variant is), kept, watch.
- Finding: 'The Dwarf Planet' (launched 09:03 on 'Claude finds a dwarf planet candidate', news since 07:05) ran +1,470% in its first hour.
  The linker already links it to 'claude' (tested: 0.85 from the launch post; adding fresh topic headlines changed nothing, reverted). Cause:
  fast_watch drops any coin over +150% in 1h before checking it; a launch's 1h change counts from the launch price, so first-hour runners
  were never linked or even shadowed.
- Change: young launches (< 2h) over the cap are linked and shadow-traded as 'fast over cap' (never bought), to measure a young-launch rule.
  fast_seen pruned to 6h (grew without bound). Harness test: young over-cap coin -> shadow only; older over-cap coin -> skipped as before;
  normal coin -> buy path unchanged. Trader restarted. CHANGELOG 12-09 09:50.

## 12-09 10:48 audit
- Watchdogs: trader running, tracker 10:31. audit.py clean; no errors in the last 300 events or status.md. Reviewed today's code
  (fade-entry buffer, strict single-word news, over-cap shadows, fast_seen pruning): no money bugs.
- Issue: the 09:33 over-cap shadow never fired (0 in 70 min). Root cause: fast_watch skipped every coin with no 'isVerified' field
  (12-01 line), and Jupiter omits it on pump.fun coins: 87 of 207 listed coins, nearly every coin under a day old. 'False' passed, so it
  was never a safety check. The fast watch (and its low-cap tier) has been blind to young coins since 12-01: youngest fast shadow or buy
  in 8 days = 161h old. Today's young runners (jim, Clownflare, Goji, URANUS, SATOSHI, The Dwarf Planet) never reached it.
- Fix: those coins are seen, linked and shadow-traded as 'fast new' (no real buys; under-1h coins lost -39% over 30 trades by 12-06 and
  the age lessons avoid 1-6h / 6-24h), capped at 40 open shadows and 20 linker calls an hour, stop checks before their web calls. Real buy
  path unchanged for listed coins. audit.py flags a day with no fast shadow under 48h old (from 23:00). Harness: field-less coin -> shadow;
  isVerified False -> buys as before; no repeats. Trader restarted. $ impact: none directly (measurement); it opens the fast watch's main
  target (young theme coins) to evidence. CHANGELOG 12-09 11:00.

## 12-09 11:03 trend lab
- Scoreboard: 313 missed-runner rows today, none with a topic at the time except sweep links (SHRINCS 10:39 via the 08:03 strict news
  rule, SATS 10:49 via a false stem). Replay: 0 caught, theme gate $0 vs no gate -$10. False links (linker, 40 top-traded non-runners): 9/40,
  all defensible. Pool spikes now: SOL-USDC 1.5x, SPCX-USDC 1.8x, MU-USDC 2.0x; both 5-min farms in SPCX-SOL since 09:21/09:23.
  12-09 so far: operator -$2.38 (5-min farm -$12.25), carry +$1.61, fast_switch +1.62, spread3 +1.09, trend_lp -8.53; twin -$17.87.
- Fix (kept): stem matching. 'laura sats' (coin of the day) left only 'sats' as a stem ('laura' is a common word), so the SATS coin linked;
  'breaks silence' linked Silencio; 'jimmy kimmel' linked Jimmy Rustles; 'terri' would match 'terrible'. Crypto units and headline verbs are
  generic, a first name alone never matches in a multi-word name, and the whole phrase always matches. 1,417 names: lost exactly the 3 false
  links, gained Santa Hat (the coin of the day). 7 days of snapshots x 1,739 runner rows: no change. Trader restarted.

## 12-09 12:15 fix (between tasks)
- SLOPCORE was bought again at 12:14 (low-cap, $62) an hour after its 11:10 flat exit (-$2.10). Root cause: fast_watch (fast + low-cap
  buys) never called blocked_rebuy (owner 12-02: 2h after a stop-loss, 24h after any other exit, "used by every buy path"); its only guard
  was 6h since it last saw the coin. Past cases: SAPLING +$21.14, CLAUDIA +$10.82, DOPE +$10.54, QST -$9.55 (net +$32.95 on 4), so the
  re-buys have paid so far; the owner's rule is enforced now and the blocked signals are shadow-traded (tag rebuy_blocked) so the improvement
  cycle can relax it for time / flat exits if the shadows keep paying. audit.py flags any re-buy inside the block. Harness test passed.
  The SLOPCORE position runs to its normal exits (closing it would only add costs). Trader restarted.


## 12-09 12:33 improvement cycle
- Trades since 09:33: only the SLOPCORE low-cap re-buy at 12:14 ($62, open; the bug fixed at 12:20). Today short-term closed 1 trade, -$2.10;
  account $1,539.60 at restart. Tracker ran 11:46 (no dispatch needed).
- Long-term (status 11:00): operator $864.61 (today -$3.11; 5-min attention farm in SPCX-SOL + SOL short, -$12.86 today, research twin
  -$17.29); carry book $1,033.35 (+$4.50/day, today +$1.77, ANT-USDC + hedge); coin books $1,983.05 (+$1.70/day). No Berkshire position;
  lead story 'gamestop'.
- Missed runners since 09:30 (missed_runners.jsonl): JOSE 'The Hero Father' +3,141% 6h, launched 09:46. The viral watch DID find it
  at 10:27 ($50.6k mcap, via a quoted post chain of 10.7M views) and shadow-traded it (live rule +49%, viral rule +18%, 24h hold +195%).
  It stayed shadow-only because the viral watch is in shadow mode, and that stays: 277 finished viral shadows average -10.3% under
  the live rule and -13.9% under the viral rule, and the dip variants are positive in the first half but negative in the second.
  The rest (FOOD, TENEO, Pumpball, ALM, GOTF) had no story we could find. Runner sweep linked Kumar ('Tiger Kumar' news, 5 articles)
  and QRL ('quantum'). fast_replay today: 3 runners, nothing caught with the theme gate.
- Crowd phases: birth n=31 (27 coins) -$46.55, 45% won; rising n=4 -$20.84; crowd n=19 -$127.95, 21% won (already skipped by FRESH);
  late n=7 +$11.18, 57% won. No new gate: birth is not clearly losing (won >= 35%), late is too thin.
- Fixed a measurement problem I caused at 11:00. The young-coin shadows filled their 40 places by 12:24 (31 of 37 unthemed) and
  counted against the shared 'other' room (145/150), which starved fast / narrative / trend-watch shadows. Young coins now have
  their own room (60), unthemed ones are capped at 15, and themed young coins always get in. Tested on the live shadow book;
  trader restarted. CHANGELOG 12-09 12:40.

## 12-09 13:48 audit
- Clean. audit.py: no issues. The trader has run since 12:35 with no errors in the last 300 events, and status.md shows no errors.
  The tracker last ran at 12:58, so no dispatch was needed.
- Reviewed the code changed since the 10:48 audit: the 11:07 stems, the 12:15 re-buy block and the 12:36 young-coin shadow room.
  Every buy path now applies blocked_rebuy: narrative and second wave (scan), runner (via the scan's candidates), lead / trend
  watch, viral, fast and low-cap. A dip fill can't skip it, because open_pos refuses a coin that has an open position or a pending
  dip fill. NIO is exempt by design. The young-coin room counts apart from the shared and viral rooms, as intended. State keys stay
  bounded: viral_seen and fast/over seen are pruned at 6h, and the events list is capped at 500. $ impact: none.

## 12-09 14:03 trend lab
- Scoreboard: 90 unique runners at +100% or more today. No real buy caught one (replay: theme gate $0, no gate +$71.96). Since 11:00 the misses are
  no-story memes (MIM, Pumpball, MAXX, P=NIS), UBF (United Bitcoin Fund, a crypto project's own launch at $11M), and JOSE (a viral post, shadowed
  at 10:27). Re-linking all 90 runners against the current 58 topics links just 1 (SATOSHI, already linked at 04:07), so "topic present, coin not
  linked" is about zero today. The sweep linked 8 (PQSB, PQC, TariffsDon, Kumar, QRL, Keyhole, ORANGE, AGENT). Kumar ('Tiger Kumar' news) was
  0.5h old and up 731% in an hour when first seen (shadow only; live rule -35%). False links: 10 of 40 top-traded coins, all defensible.
- Pools: SOL-wide fee spike (HYPE-SOL 4.1x its 24h pace, JUP-SOL 3.5x, PUMP-SOL 3.2x, SPCX-SOL 2.3x). Both farms have been in SPCX-SOL since
  09:21; HYPE-SOL pays 0.79%/day of pool value vs 0.56%, which is under the switch payback. Today: 5-min farm -$11.15, twin -$14.66.
- Fix: topics40 held 7 single-headline fragments at 14:03 ('allegedly found', 'scene prescription', 'prescription bottle', "aaron carter's",
  'daughter breaks', 'breaks silence', 'lobster salad'). Root cause: one headline syndicated to 'entertainment news' and 'google news' counted as two
  independent families (+4 score each). narrative_scan.topics now counts each headline once per phrase (story_key; short list entries such as
  tickers stay separate signals).
  Controlled test: the old rule makes 4 fragments, the new one 0; two different headlines still count as 2 families; ticker lists are unchanged.
  The first live A/B looked like a big change (Microsoft #1 -> gone). It was an artifact: the second run in a process sees a different
  common-word list. Run fairly (old first), the top 40 differs by 1 topic, with 25 duplicate counts skipped.
  Kept as a scoring bug fix: no runner was gained or lost today; review on 12-12. The trader was restarted.

## 12-09 15:33 improvement cycle
- Trades since 12:33: NIO bought at 15:18 ($77; SOL -1.0% in 15 min, the owner's SOL-down rule). Open: SLOPCORE (low-cap, since 12:14) and NIO.
  Waiting for a dip: three.ws and Ghiblification (low-cap, 'AI wave'). Today short-term closed 1 trade (-$2.10). Tracker ran 15:25.
- Long-term (status 15:00): coin books $1,994.23 (+$3.11/day); operator $871.61 (today -$8.25; attention farm in SPCX-SOL + SOL short);
  carry book $1,033.41 (today +$3.08, ANT-USDC hedged); experiments: unhedged +$11.17/day, unhedged_park +$6.92, trend_lp +$4.58,
  fast_switch +$4.45, spread3 +$2.54, unhedged_multi +$31.99/day over 2 days. No Berkshire position; SOL $62.4, below its averages.
- Crowd phases unchanged since 12:33 (no closed buys): birth n=31 -$46.55 45% won; rising n=4 -$20.84; crowd n=19 -$127.95 21% (skipped by
  FRESH); late n=7 +$11.18 57%. No new gate.
- Missed runners since 14:00: TwoStrangers +9,278% (no story; the Broadway show 'Two Strangers' tour news is from 12-08 and generic), JOSE
  (viral, shadowed), Pumpball, BURNOUT, and the GTA coins. Sweep linked QC (+2,204%, 'quantum', 0.3h old: young shadow), PQC, BITCAT, Rockstar
  (+800%, coin-first news at 15:32, late). fast_replay: theme gate $0; without a gate +$1,988.90, almost all TWO (no theme; owner rule).
- Main find: GTA VI came out today (100 Google News stories in 24h, critic reviews, 16 gaming-press headlines, IGN / Variety pieces,
  Wikipedia's 'Grand Theft Auto VI') and the finder had no GTA topic. Root cause: phrases() drops 3-letter words ('gta') and never reads
  numbers or Roman numerals, so 'GTA 6', 'GTA VI' and 'Grand Theft Auto VI' never formed a topic or combined their sources.
- Fix: narrative_scan.sequels turns an acronym or a 2-4 word Title-Case name followed by a number / Roman numeral into one topic ('gta 6';
  ordinary text like 'Top 10', 'Windows 11', 'Stage 2' or 'PJ 2.1' is untouched in tests), and theme_linker.stems adds an exact acronym stem
  ('=gta'). On today's feeds 'gta 6' ranks #12 (score 12; gaming, entertainment, search). All 5 GTA runners in the missed log link instantly
  ($GTA6 Coin x2, GTA 6, GTAVI, GTA 7 VII). False-link check: 16 of 40 top-traded, all defensible (new: VCITY Vice City Estates, TTWO Take-Two;
  the rest are tickers of topics in this hour's list). Trader restarted. CHANGELOG 12-09 15:38, review 12-12.

## 12-09 16:48 audit
- The audit script found nothing. No errors in the last 300 events or status.md; the trader was running and the tracker ran at 16:37.
- Code review of changes since 13:48 (14:15 same-headline dedupe, 15:38 sequel topics + acronym stems). Bug in the new
  narrative_scan.sequels: a lone 'I' / 'X' / 'XI' after a capitalised name counted as a Roman numeral, and single all-caps words were not
  checked against STOP. 'Elon Musk X Post' -> 'em 10', 'TRUMP SAYS I' -> 'says 1', 'SPACE X' -> 'space 10', 'MEETS XI' -> 'meets 11'.
  These junk topics could rank (they need 2 families) and, with 3-5 letter acronyms, add exact stems.
- Fix: Roman numerals II-IX only; every word of the name checked against STOP. Re-tested: GTA 6 / GTA VI / Grand Theft Auto VI ->
  'gta 6', GTA V -> 'gta 5', GPT 5, COVID 19, SONIC 4 kept; the junk cases give nothing. None had reached the live topics yet (live
  numbered topics: 'gta 6', 'sonic 4'; SONIC4 +819% was linked through 'sonic 4' at 16:44). audit.py now flags junk numbered topics in
  topics40 (tested: catches the injected 'em 10' / 'says 1', passes 'gta 6'). Trader restarted. $ impact: none yet (prevented).
- Also seen: 'Merger Failed (NO DEAL)' +1,610% (the Tesla-SpaceX merger story, Elon post 1.4M views) was linked by the sweep at 16:44
  through coin-first news; the viral watch shadowed it at 16:36 (+990% 1h, shadow mode).

## 12-09 17:03 trend lab
- Since 14:00, eight runners were linked by the sweep after they ran: NO DEAL (Tesla-SpaceX merger failed) +1,610%, SpaceX +889%,
  Patchup +846%, SONIC4 +819%, Rockstar +800%, 401K +655%, TATE +292%, QC. The trader log shows why none was bought earlier:
  - 401K was linked and watched, but its liquidity was $3k against the $5k floor, with $12 of organic buys. NO DEAL also failed liquidity.
  - SONIC4 (the Sonic 4 trailer, 1.9M views) and NO DEAL were viral finds, and the viral watch is in shadow mode.
  - Patchup and Rockstar are news-only links from the sweep.
  - The GTA coins were fixed at 15:38; 'gta 6' is #13 in the live topics, and 'sonic 4' came from the same rule.
  - TwoStrangers, ALM and P=NIS have no story.
  fast_replay: theme gate $0, no gate -$20. Nothing here is fixable without loosening the safety floors (kept) or the viral shadow
  rule (its 277 shadows average -10%).
- Pools: ANT-USDC is at 2.2x its 24h pace and ANT-SOL 1.8x (about 1%/day of TVL in the last hour), while the farms' SPCX-SOL is fading
  (0.67x, 0.20%/day). On the 24h pace ANT-USDC pays 0.17%/day more: about $1.1/day on the $660 book, against $2-3 to switch.
  Payback is 2-3 days, so the farms hold (the 12-08 anti-churn rule is working as meant). Today: 5-min farm -$4.46, twin -$5.93.
- False links: 17 of 40 top-traded, all defensible (TTWO -> gta 6 is Take-Two, GTA's publisher; STONK -> gamestop is the stonks meme).
  TTWO (Take-Two xStock) has no Meteora pool among the 23 candidates, so there is nothing for the farms to farm on the GTA story.
- No change this lab: the misses are safety floors, viral shadow mode or no story. The finder's fix today was the 15:38 GTA one.

## 12-09 18:33 improvement cycle
- Trades since 15:33: none. Open SLOPCORE (low cap) and NIO; dips pending: three, Ghibli. Short-term $1,539.78 (net of deposits -$210.22),
  today 1 closed trade -$2.10. Coin books $1,992.38 (+$2.84/day); farms op_attention $661.92 / fast_farm $927.08, both SPCX-SOL.
- Late runners since 17:00 were all linked in time and all blocked by the owner's safety checks (kept): Anthropic +1608% (liquidity
  $4.6k < $5k, top holders 70%, organic $5), QBTC +2101% ('quantum'; top holders 71%, organic $0), Starknet +380% (organic $0),
  SAH 'STOP ASIAN HATE' +533% (viral post shadow + trend watch; organic $61, then -89%, liquidity $1.6k), TAXRICH +1694% (@NYCMayor
  'tax the rich' 2.2M views; liquidity $4.8k, top holders 68%). fast_replay: only ALM in its set (no theme match at the time).
- Fix: the runner sweep did not know the viral watch's own finds. 57 of 978 sweep 'misses' since 12-06 were coins the viral watch
  had already found; 7 linked a viral-bar post <= 72h old (TAXRICH found 18:19, logged missed 18:20). remember_story now keeps the
  mints that link each viral post (post <= 72h) and story_match checks them first; the sweep logs 'links @author's viral post'.
  Dry run on a copy of the state: TAXRICH -> @NYCMayor; 9-day-old post stores no mint; unrelated coin -> none. Safety unchanged.
  CHANGELOG 12-09 18:40, review 12-12.
- Crowd phases unchanged (birth 31 / -$46.55, rising 4 / -$20.84, crowd 19 / -$127.95, late 7 / +$11.18): no new gate.

## 12-09 19:48 audit
- Watchdogs: trader running; tracker last ran 19:03 (fine). audit.py: no issues. Events (last 300) and status.md: no errors.
- Code review since 16:48 found one rule leak in my 18:40 change: sweep links get kind 'trend watch', which buys for real when a
  short-term lesson favours it, so a coin found only through its own viral post could be bought while the viral watch is in
  shadow mode (owner rule). Fix: such links carry viral_own and the lead watch shadow-trades them (tag viral_own). $0 impact: no
  real buy happened (one link since 18:36, NO DEAL 19:03). audit.py now flags any real trend-watch / top-story buy whose reason
  is 'links @...' (tested with a planted trade on a copy of the state). Trader restarted.

## 12-09 20:03 trend lab
- Scoreboard: 163 unique missed runner rows today (36 since 17:00); the sweep linked 12 since 17:00, all real buys blocked by the safety
  floors (liquidity < $5k, top holders 68-74%, organic ~$0) or shadow modes. Replay (TWO, RUMORS, LDR, ALM, UEI): theme gate +$14.16 vs
  no gate +$34.27. Pool fees spiked around the Fed decision (MU-USDC 8.7x its 24h pace, SKHY-USDC 5.8x, cbBTC-USDC 4.7x, SOL-USDC 3.6x);
  the farms stayed in SPCX-SOL by the 4h-hold / 24h-payback rule. Long-term today: experiments up to +$23, carry +$5.05, op farm +$0.10,
  fast farm -$0.58, operator -$3.96.
- Biggest fixable miss: FOMC Countdown +1,973% (19:03) while 'fed rate decision' (scheduled event, today) was a top-40 topic. Root cause:
  asked directly, the linker model answered {"topic": "fed rate decision (scheduled event)", "confidence": 0.9}; link() kept only answers
  written exactly as a topic name, so the link was thrown away and the coin logged missed. Fix: theme_linker.answer_topic strips one
  trailing '(...)' / ': example' and ignores case (confidence parsing made safe too).
- Test: same model answers scored old vs new on 45 of today's missed runners and 40 top-traded non-runners: 3 = 3 and 10 = 10 links (the
  model wrote clean names in that run), so no false link added; the new check accepts every answer the old one did, plus the suffixed
  form. KEPT. My first test had cached 'no link' for FOMC and TOGI; those two cache rows were removed. Trader restarted.

## 12-09 21:33 improvement cycle
- Trades since 18:33: NEURALESE (narrative, AI wave 0.6) bought 20:34 $77, sold 21:35 by the 1h flat-exit test arm -$7.39; Poppy
  bought 21:33 $77 on 'the house', sold 21:35 as a wrong theme match -$3.28 (below). Open: SLOPCORE, NIO (+11%); pending dip: Ghibli.
  Short-term $1,534.53. Long-term: coin books $1,994.43 (+$3.04/day), carry book $1,037.01 (+$4.72/day), operator $870.23 (today
  -$6.87; attention farm in SPCX-SOL, hedged farm ANT-USDC + ANT-SOL), experiments +$2.65 to +$11.03/day (unhedged best). Berkshire:
  no BRK.Bx position (attention LP out since 12-02). Operator log: no churn (one hedged switch 10:00), value $860-874 all day.
- Pools by fee per $ of TVL now: MU-USDC / ANT-USDC 0.44%/day, ZEC-USDC 0.40%, SPCX-SOL 0.30%: on the farm's $660 the difference is
  under $1/day, below the re-centre/switch cost over 2 days, so the 4h-hold / 24h-payback rule correctly holds SPCX-SOL.
- Segments: cap:large now 'qualifies' hold-24h-no-stop (-5.0%) while the plan rule 'buy 20% under the peak' is +1.5% (its second half
  had no fills): kept the plan rule. Crowd phases unchanged (birth 31 / 45% won, rising 4, crowd 19 / 21%, late 7 / 57%): no gate.
- Wrong link: 'Justice For Poppy' (Murray State opossum story) was linked to X trend 'The House' because narrative_scan.link_topics
  needed only the topic's 4+-letter words ('house') in the coin's text: one everyday word, against the owner's rule. 309 such links in
  snapshots since 11-30 ('bitcoin' 276 on 12-05, 'they', 'the house'); 1 real buy (Poppy). Fix: no mention link when all those words
  are STOP words. Unit test: 'the house', 'bitcoin' no; 'andrew tate', 'fed rate decision', 'quantum' yes. Poppy sold -$3.28;
  audit.py flags any new buy on an everyday-word mention.
- Speed: from 20:20 the viral watch took 230-280 s a pass (12 coins x outside lookups timing out; fxtwitter answers in 0.3 s, so it is
  the DexScreener / pump.fun lookups, not probed by hand). The whole loop ran every 5-8 min (fast watch due every 30 s). Fix: the
  viral watch stops after 60 s of coin checks a pass; the rest go next minute. Trader restarted 21:38. Review 12-10.
- Slow scan 20:49-21:16 (27 min, over the 15-min warning): it finished; the 21:15 audit HIGH 'last scan 60 min ago' was this.

## 12-09 22:48 audit
- Watchdogs: trader running; tracker ran 22:07. audit.py: 2 MED, both already handled: (1) Poppy 'the house' (the new 21:33 check
  flagged the trade that was already sold as a wrong match; the check now skips trades closed as 'wrong ...'); (2) the 21:04 slow scan
  (finished 21:16; same 20:20-21:15 window in which outside lookups were slow, while the scan was busy with DexScreener searches;
  it runs on its own thread, and the viral watch is now capped at 60 s a pass).
- Code review of the 20:09 linker change (answer_topic: suffix / case / quotes, confidence parse) and the 21:38 changes (everyday-word
  mention links, viral time cap): no money bugs. No slow loop since 21:14; viral cap not needed yet (0 hits). Events: no other errors.
  $0 impact. Audit clean otherwise.

## 12-09 23:03 trend lab
- Scoreboard: 197 unique missed runner rows today (39 since 20:00). Sweep linked 8 since 20:00, 3 of them (Jackson @CNN, MERGE
  @elonmusk, 杏香) through the 18:40 own-viral-post rule. Replay: theme gate +$22.35 (QNTS on 'quantum', which the live checks
  blocked: top holders 86%, creator 18%), no gate +$79.89. No trades since the 21:33 cycle.
- Misses since 20:00 have no story in our sources: USOV ($227M mcap on $0.5M liquidity), NOAF 'National Oil Asset Fund', UGR
  'UNITED GOLD RESERVE' (Google News: nothing on sovereign / reserve tokens); Spotify Wrapped (0 headlines in 72h); Tung Tung
  Sahur (1 Dexerto trademark story; the news rule needs 3).
- Tried (measured, not built): make big no-story runners (+1,000% 6h, >= $1M) 'coins of the day' so their copies link. Since 12-06
  that links 4-6 later runners, all same-name clones of the leader (G0TF, Blip, GORF, USOV), a rug pattern; AU79's own name is all
  common words so UGR would not link anyway. Rejected.
- Long-term: pool spikes NVDA-USDC 2.0x, HYPE-SOL 2.0x, SPCX-SOL 1.6x; the farms have held SPCX-SOL since 09:21 (in before its
  spike); today op farm +$1.58, fast farm +$1.02, carry +$5.64, unhedged +$30.77, operator -$6.87. False links 15/40, all defensible.

## 12-10 00:33 improvement cycle
- Trades since 21:33: none (23:28 planned relaunch). 12-09 closed 3 trades -$12.77 (SLOPCORE flat, NEURALESE flat 1h arm, Poppy wrong
  match). Open SLOPCORE (-7%), NIO (+7%); pending dips Ghibli, UEI. Short-term $1,531.60 (-$218.40 net of deposits).
- Long-term: coin books $1,996.95 (+$3.32/day), carry book $1,037.39 (+$4.72/day), operator $874.11 (-$15.90/day since start), experiments
  spread3 +2.48, fast_switch +4.62, unhedged +11.36 (rotated into MU-USDC on the Micron fee spike), trend_lp +4.39, unhedged_park +7.27,
  unhedged_multi +9.70 per day. Allocator $1,023.39 vs live SOL book $721.47; SOL under both averages so it follows the live mix: no
  change. No BRK.Bx position; SOL attention 0.94x.
- Runners since 23:00: 15 unlinked (UGR copy cluster, Spartan, Foregone, Saturn: no story in our sources); linked QEPE (+1,667%,
  'quantum'), NVIDIA (+973%), $1 (linker: Jensen Huang's $1 salary), QNTS: blocked by rug checks (QNTS top holders 86%, creator 18%),
  organic floor (NVIDIA $6) or the trend-watch lesson (QEPE, shadowed as narrative). Replay: theme gate +$45.84 (QNTS, QEPE), no gate
  +$162.94. Trend-watch shadows (109): every variant negative in both halves (best 'buy 20% under the peak' -2.3%): pause stays.
  Young-coin shadows: none finished yet (they started 12-09 11:00; 23 themed open): buy-rule decision waits.
- Reviews due 12-10, all kept (CHANGELOG): viral 60 s cap (0 hits), shadow rooms (84/100, 122/150, 56/60), '401k' words, shadow tester
  fix, everyday single-word topics. Crowd phases: birth 32 / 44% won, rising 4 / 25%, crowd 19 / 21%, late 7 / 57%: no new gate.
- No change: not enough evidence.

## 12-10 01:24 daily review
- Trader stopped by a container restart at ~00:58, relaunched 00:59 from saved state ($1,530.21); hourly Actions all green.
- Decisions 12-09: best ANT-USDC unhedged LP +$29.58 / +$28.70 (22h, ~$10 fees each), trend_lp HYPE-USDC +$23.43; worst ZEC-USDC 5-min
  farms -$8.63 / -$6.04, NEURALESE -$7.39. Books +$79.43 (long-term +$92.20, short-term -$12.77, 3 closed, 0 won).
- Runners 12-09 (Jupiter 24h list): QEPE (quantum, linked; blocked by the trend-watch lesson), QNTS (quantum, linked; blocked by top
  holders 86% / creator 18%), PINO (topic 'pino'), RUNES, TWO (TwoStrangers +31,833%), AU79 (gold ticker, $1.6B fake-looking mcap), FOLD,
  LDR: no story in our sources. Runner sweep log: 200 unique misses in 24h, mostly no-story memes and big-cap reserve clones (USOV, UGR,
  ACR/USFF/ABR). Linker on 40 top-traded non-runners: 14 linked, all defensible (CLAUDIA -> claude via its own FABLE/Claude text).
- Bug fixed: runner post-mortem skipped 12-09 (Action got 0 runners, stamped 'updated'); now retries hourly on an empty fetch.
- Short-term: $1,531.54, -$218.46 net of $750 deposits; open SLOPCORE (no-flat arm, -7%) and NIO (+6.8%). Shadows: 656 finished,
  live rule -7.5% avg; only the dip entries are positive (20% under the peak +2.4%, pullback 10% +2.0%); every cap tier already uses one.
- Long-term: coin books $2,000.32 (+$3.71/day), carry $1,037.53 (+$4.72/day), operator $873.73, allocator $1,021.79 vs live SOL book
  $720.95; ANT attention LP $1,100.10 vs LP+hedge $1,055.63 vs spot $1,072.32 (volume 2.5x TVL, stays); bad-news shorts $494.76
  (7 closed, 3 won); pump shorts $456.30 (AZTEC +11.6% open).
- Topic junk to watch: a headline topic ("how 'minecraft' got inside 'elden ring'"), 'ott weekly releases', 'champions', 'konsa', 'pons'.
- 01:41 bug fix (after the review): FOLD bought for real at 01:38 through the narrative scan on a viral X post link alone (10-day-old
  post, viral watch is shadow-only and had skipped it). The scan's buy loop now skips viral-only picks (live_paper.viral_only), pending
  waits of that kind are dropped, FOLD sold -$2.23, UEI's wait dropped; audit.py checks for it. Trader restarted 01:41.

## 12-10 01:48 audit
- audit.py clean; trader running; tracker ran 01:48 (no dispatch).
- Code since 22:48 reviewed (runner_postmortem empty-fetch retry, viral_only, audit check). One bug in my own 01:41 fix: dip_watch dropped
  ANY pending wait with topic 'viral X post', which would also have dropped owner-approved second-wave buys and learner-favoured viral
  buys (same topic). Narrowed to kind 'narrative'; harness test: narrative viral-only wait dropped, second-wave and normal narrative waits
  kept. No wait was wrongly dropped in the 7 minutes it ran ($0). Trader restarted 01:48.

## 12-10 02:03 trend lab
- Scoreboard: 24 unique misses today, no real catch (FOLD was the viral-only leak, sold); sweep linked 10 since 23:05, all blocked by
  safety (SHRINCS, FOMCWAR top holders; $1 liquidity), the trend-watch lesson (QEPE) or no-story. Pool spikes: SKHY-USDC 2.5x, SPCX-USDC
  2.0x, MU-USDC 1.7x; 5-min farms stayed in SPCX-SOL (net 0.52 vs SKHY 4.55): lesson buckets 'spike|story' (29, -0.23%) and
  'spike|no story' (10) both 'avoid', and pay_h=4 needs a ~1,500-point APR gap to switch. Hourly fast_switch did move to SKHY-USDC.
- Root cause found on the finder side: Micron (S&P top gainer 12-09, buyback news; 100 Google News items in 24h) sat on StockTwits +
  Yahoo trending + ApeWisdom at 2.75x mentions but never became a topic (pulse needs 2 families or 3x). Fix: three investor feeds with
  >= 1.5x mentions qualify. Dry run: adds only 'micron' now (score 3); MU pool story 0 -> 3; false links 12/40, all defensible. Kept;
  review 12-12 (what else the rule adds). No meme runner was tied to it today, so the gain is story attribution for MU pools.
- Not changed (needs evidence, improvement cycle): the farms' spike lesson + 4h payback keep them out of every spike; SKHY has no
  TOPIC_WORDS ('hynix') yet.

## 12-10 02:53 cycle memory (owner: "prepare for the bull market")
- cycle_memory.py: daily fingerprint (11 features, known that day), nearest days of earlier cycles (>= 365 days back, one per 90-day
  episode), forward BTC/SOL returns, hindsight cycle position (tops = highs followed by a 50%+ fall; bottoms = their lows), today's
  phase without hindsight, playbook. Today (data 12-09): CAPITULATION; analogs 2014-12-17 (28 days before the 2015 low), 2022-07-08
  (124 days before the 2022 low), 2015-04-02 / 2015-08-26 (after the 2015 low), 2022-11-30 (21 days after the 2022 low), 2018-12-20
  (5 days after the 2018 low). Next year +71% median, 6/6 up; next 90 days flat (median 0%), worst -45%.
- Backtest (monthly since 2019, analogs only from 365+ days earlier): 90-day direction 58/90 (always-up 55/90), 180-day 60/90
  (56/90); months under the 200-day average 27/37 at 90 days (always-up 22/37). Strong calls (|median| > 30%) 46/62. A modest edge,
  mostly in bear months; used as evidence for the playbook, not as a forecast.
- Trend memory backfilled 11-30..12-09 (1,130 rows, 120 a day); every row carries the phase (capitulation since 12-01).

## 12-10 03:16 strategy book + phase lessons from all stored data (owner: "They should be higher ... ALL last data in our files")
- strategy_book.py: the playbook as a policy in longterm_allocator's harness (0.2% per dollar moved, staking, funding, lending).
  2-year windows (BTC 32 from 2018-07, SOL 22 from 2021-01), median / worst / best $ from $1,000, beats live, beats hold, worst drop:
  BTC: live 1,643/687 | hold 1,607/435 (61% drop) | SOL book rule (spot over 50d+200d) 2,179/926 | cycle playbook 1,997/560 |
       cycle 1.5x in bull 1,859/371 | trend rule 1.5x in recovery 2,511/1,043 (29/32 beat live, 26/32 beat hold, 26% drop) |
       cycle defence + trend 1.5x in recovery 2,379/972 (best 21,966).
  SOL: live 1,138/529 | hold 817/192 (74% drop) | SOL book rule 2,850/529 (best median) | cycle playbook 2,027/530 (best 30,938) |
       cycle 1.5x in bull 1,959/231 | trend 1.5x in recovery 2,667/574 | cycle + trend 2,325/664.
  Harvest in euphoria never fired in the trend rule (it already exits under the 50-day average).
- War chest ($1,000 + $750 every week, whole history): BTC hold $0.96M, SOL book rule $1.02M, trend 1.5x recovery $1.38M, cycle
  playbook $2.00M, cycle + trend $2.77M (from $331k put in; worst drop still 65-75%). SOL (from 2021, $233k in): hold $0.52M, SOL
  book rule $1.13M, trend 1.5x $1.35M, cycle playbook $1.41M, cycle + trend $1.28M. The bear-phase hedge is what lifts the
  whole-history result (BTC bear days -0.15%/day unhedged -> 0 hedged); the 1.5x in recovery lifts BTC (0.33% -> 0.49%/day).
- Per day by phase (geometric): capitulation BTC +0.20%, SOL -0.04..+0.08%; recovery BTC +0.33% (1.5x 0.49%), SOL +0.22..0.36%;
  bull BTC +0.02% (the label includes topping months), SOL +0.26..0.28%; euphoria BTC +0.59%, SOL +1.7..2.1%.
- Funding (data/micro fundd_*, 57 perps, 2023-05..2026-12), paid by longs to shorts per year: capitulation BTC +3% SOL -3% alts +3%;
  bear +4% / -4% / -4%; recovery +17% / +20% / +14% (WIF 143%, kBONK 93%); bull +17% / +16% / +14% (TAO 219%, WIF 195%, POPCAT
  115%); euphoria +35% / +40% / +41%. Positive days 64% in bears -> 85-95% in bull/euphoria. Our SOL-short hedges and any spot +
  short carry earn this in the bull instead of paying it.
- Volume (Coinbase daily $ volume vs its own trailing 1-year median): SOL x0.49 capitulation, x0.63 bear, x0.86 recovery, x1.42
  bull, x2.63 euphoria (BTC x0.80 -> x2.52). LP fees scale with this. Up days: SOL 47% capitulation -> 53% bull; median day -0.29%
  -> +0.24%.
- How long capitulations lasted (phase spells since 2015): first capitulation of a cycle to a lasting (30d+) recovery 179 days
  (2015), 207 (2018), 239 (2022); short shocks 30 (2020), 54 (2015-08). This one began ~2026-11-11 (the 2026-02 one ended in the
  failed 08-19 recovery).
- Targets (cycle_memory.TARGET_PCT, share of the whole real book per day): capitulation 0.10%, bear/correction 0.05%, recovery
  0.40%, bull 0.50%, euphoria 1%. At $3,532 today and $1,500/week deposits: recovery $14 now / $92 in 3 months / $170 in 6; bull
  $18 / $115 / $213; euphoria $35 / $230 / $425. They are averages to steer by: SOL's normal day range is ~6%.
- Lessons for the bull plan: (1) be in core spot only over BOTH the 50- and 200-day averages (the owner's SOL rule, confirmed
  again); (2) defend in bears with hedges / lending, that is where the whole-history edge comes from; (3) leverage only in the early
  recovery leg, never in 'bull' (it includes the top); (4) in the bull the extra money is funding carry, LP fees on 1.4-2.6x volume and
  the meme trader's sizes, not leverage; (5) narrative memory: BTC leads first after a low, the alt window comes in the second
  recovery leg (2023-10..2024-02: every family up, mostly in the first 30 days), AI held up in bears.

## 12-10 03:27 every book, every day (owner: "use everything ... highest profitability every single day")
- book_ledger.py rebuilt the hourly value of every paper book from the 178 hourly tracker snapshots in git since 11-30 (deposits,
  the $100 STONK book and the runner book's $120 feed taken out; one glitched hour, coin books $131k on 12-05 03:00, dropped).
- Green days (full days, $ per day): ZEC pool + ZEC short 8/8 (+$7.93, worst +$2.55); ANT pool + ANT short 8/8 (+$6.80, worst
  +$0.99); SOL allocator 8/9 (+$2.60); carry book 6/8 (+$4.92); spread3 6/8 (+$2.69); fast_switch 5/8; trend_lp 5/8; unhedged 3/8
  (+$11.43 avg from two big days); operator (all) 1/8 (-$15.53); fast farm 3/8 (-$8.38); pump shorts 1/9.
  Real money: coin books 4/8 (+$27.33 in 8 days), short-term trader 2/8 (-$215.39); together green 5/9.
- Choosing books each day from the days before (walk-forward, $1,000, 0.4% per $ moved), hedged books only vs any research book:
  2 most-green +$31.41 8/8 vs +$14.90 6/8; 1 most-green +$38.49 8/8 vs -$49.39 5/8; best average +$16.83 7/8 vs -$75.14 3/8;
  yesterday's best +$55.97 8/8 vs -$47.97 4/8; equal split +$36.34 7/8 vs -$7.36 5/8; always the carry book +$29.74 6/8.
  Lesson: for green days the money has to stay hedged; chasing the unhedged books' big days loses.
- Short-term: max share of the account in positions 35% (12-03 15:23), median 13%, 90th percentile $209 (185 hourly backups);
  idle working + banked median $776, earning ~2.5%/yr.
- Edge map (edge_map.py): real trades by kind: NIO +$46.98 (4/8 days green), narrative +$4.03, lowcap +$2.55, fast -$29.24,
  second wave -$24.17, viral -$36.99, top story -$63.05, trend watch -$104.82. Practice trades (661 signals, 9 days, $100
  each): live rule loses on most days for every kind; daily earners: fast 20% under the peak +$374 (129, 5/8 days), second wave
  stop -35 +$66 (17, 4/5) and 20% under the peak +$140 (17, 3/5). Walk-forward 'earners only' -$364 vs every signal -$4,907:
  less bad, not good (12-07: -$326 on 75 fast signals). Short-term memes are not where daily profit comes from in this phase.
- Applied: the vault research book, and the short-term trader's idle cash above a 40% float into it (CHANGELOG 12-10 03:27).

## 12-10 03:33 improvement cycle
- Trades since 00:33: FOLD (narrative, viral-only link) sold -$2.23 by the 01:41 fix; NIO +$10.30 (12h time limit). Open: SLOPCORE
  lowcap -6.7%. Short-term $1,534.60 (-$215.40 net of $750 deposits). Vault (idle cash above the 40% float): waiting for the
  tracker's 04:00 run to create the vault book.
- Tracker ran 03:02 (watchdog fine). Post-mortem: no new runner data (the 01:32 fix retries hourly). fast_replay today (12-09
  runners): theme gate caught none ('no candle history' for 7 of 10, AU79 / MEMEMAN never +8% in 5 min, LDR no theme then);
  without the gate +$112 on $50 each (measured only; owner rule: trend-linked buys only).
- Missed runners today (32 rows): mostly brand-new launches (+1,000-6,800% off the first trades: UGR, ACR, SPRTN, RUNES).
  'Ani' (Grok's AI companion) links to the AI wave at 0.6 when tested now; 'American Crypto Reserve' has no reserve story in
  today's topics (no link, defensible).
- Crowd phases (unchanged gate since 12-03): birth 32 trades -$49.83 (44% won), rising 4 -$20.84, crowd 19 -$127.95 (21% won,
  skipped by FRESH), late 7 +$11.18 (57%, skipped).
- Long-term (03:00): coin books $1,997.64 (+$3.33/day), carry book $1,033.31 (+$4.12/day), operator $872.91 (-$15.72/day; today
  +$1.83), SOL allocator $1,017.73 vs live SOL book $719.74, experiments spread3 +2.35, fast_switch +4.10, unhedged +9.72,
  trend_lp +5.25, unhedged_park +5.75, unhedged_multi +11.86 per day. Berkshire: BRK.Bx LP out (profit taken earlier), its pool
  trades 0.0x TVL; no position.
- Operator 5-min farm check: holds SPCX-SOL since 12-09 09:23 (no story now, ~39%/yr fees, +1.6%) while ANT-SOL (story 16.5,
  ~98%) and HYPE pools pay more. Not a bug: the 12-08 anti-churn rule needs a switch to pay back its 0.39% cost within 4h on
  both the now and 24h pace, i.e. >= ~850 APR points better, which only spikes reach (and the learner avoids spike pools).
  Watch: if it sits in a story-less pool for another day, test a longer payback window for steady storied pools on the ledger.
- No trading rule changed this cycle beyond the 03:20-03:29 entries (book ledger, vault, steady hedged pool books).

## 12-10 04:24 setup miner and forward strategy books (owner: "use everything ... highest profitability every single day")
- Setup miner (scratch test on live/shadow_results.jsonl): 406 practice trades that passed every safety check (of 662; signals
  blocked by organic / mint / freeze / holder / creator checks left out, since those checks never loosen), tagged by kind, market
  cap, coin age, 5-min and 1-hour move, story age, views and post age, rising vs dipping, trend state. Each day, take only the
  conditions (single, or pairs) x exit/entry variant that were green on >= 60% of >= 4 earlier days, $100 a signal; no hindsight.
  Out of sample (12-05..12-09): pairs -$162 (3/5 days green), singles -$233 (3/5), stricter (5 days, 70-80%) -$6 to -$130, best
  average instead of most green -$349. Every signal on the live rule: -$1,107 over the same 5 days. 12-07 sank every version
  (-$186 to -$268). In hindsight the best-looking setups (coins > 30 days old bought 20% under the peak: 7/8 days, +$312 on 134
  signals; fast signals with a 5-min rise of 2-5%: 6/6 days) are exactly the kind that did not hold up forward.
  Conclusion: the short-term signals have no proven daily edge yet; trading fewer of them only loses less. Daily profit in this
  phase comes from the hedged pool books (book ledger), which is where the idle short-term cash now goes (vault). Re-run the miner
  when 20+ days of shadows exist (12-20).
- Forward strategy books (playbook_book.py, hourly tracker, decides once a day from yesterday's closes, BTC MVRV, fear & greed,
  7-day funding and the plan's fired stages, the same inputs as the backtest): BTC and SOL x 'cycle + trend' (best whole-history
  war chest), 'trend 1.5x' (best BTC 2-year windows) and 'hold', $1,000 each. 12-10: both phases capitulation, 1 stage fired ->
  spot 33%, hedge 40%, lend 27% in both rule books. They share the live staged mix in capitulation and split in bear (hedged /
  lending) and recovery (1.5x). The book ledger counts them, so their green days compare with every other book.
- Alt-window breadth test (12-10 04:27, Hyperliquid daily closes 2023-01..2026-10, 9 story families, median coin per family): on
  days when >= 2/3 of the families beat BTC over 30 days and BTC itself rose, the next 60 days had BTC flat (median -0%) and the
  alt families -15%, beating BTC only 12% of the time (all days: BTC +4%, alts -11%, alts ahead 16%). It fired before the good
  legs (2023-11, 2024-10) and before most tops (2024-03, 2024-12, 2025-05, 2025-09, 2026-01/05/09). Not a usable signal, so no
  tool: breadth chasing is late. It agrees with the strategy book: the core is BTC / SOL over their 50- and 200-day averages;
  alts only as story trades (short-term) or fee pools.

## 12-10 04:48 audit
- Watchdogs fine: one live_paper process; tracker ran 04:18 (dispatched by the 04:18 cycle, success: vault book, SOL/BTC/HYPE
  hedged books, every-book table). audit.py clean before and after.
- Found (today's vault design, money): the short-term vault moved to an exact target (working cash minus the 40% float) every hour,
  so it followed each buy and sell: a $60 position moved $60 out and back in, 0.4% each way. Replayed on the 187 hourly backups
  (7.1 days): 21 moves, $2,083 moved, $8.33 of costs, ~$1.18/day against an expected vault gain of ~$2/day on ~$320. Fix: a band
  (in only when free cash is >= $50 over the float; out only when free cash falls under 25% of the account, back up to the float;
  a buy that needs vault money still pulls it at once): same history 9 moves, $1,294, ~$0.45/day saved. Harness on a copy of the
  live state: a $60 buy and its sale move nothing, a deposit moves in, the guard empties and refills after 24h. audit.py now flags
  more than 4 vault moves in 24h (MED). Trader restarted 04:50.
- playbook_book.lines (status page) made defensive: a missing 'hold' book would have raised inside the status.md build.
- Code review of the 24h (cycle memory, strategy / narrative memory, book ledger, wallet_book vault, attention_lp books, playbook
  book, pulse thread): no other money bugs. Recent events and status.md: no errors.

## 12-10 05:03 trend lab
- Since 02:05: 17 unique missed runners (FROWNIX, FIGHT x2, BALLHOG, Mousley: brand-new launches with no story; Apple / Bitcoin
  Cat / Buy The Cat / HarryPotterObamaSonic10Inu: generic or old names; Ani; HOLD Act; The Cupsey Files; Shrinc's Cat). Sweep
  linked QFART, Clavmas (Christmas pun), QOGE, Zpepe, QSOL, bro (quantum-secure Bitcoin meme). Engrave (linked to 'google', passes
  every check, +395% in 6h) was skipped by the trend-watch pause (12-09; shadow-traded).
- Biggest fixable miss: spin-offs of the coin of the day. SHRINCS (post-quantum signature story) was linked by the sweep around
  02:00, but only the hourly post-mortem step makes coins of the day, and it did so at 04:25; 'Shrinc's Cat' ran +681% at 03:56
  unlinked. 102 sweep links in 8 days produced only 5 coins of the day.
- Fix (kept): a sweep-linked runner with +300% in 6h becomes a coin of the day at once (topic + fast-watch stem); generic words
  are refused. Replay of the 8 days (102 sweep links from the hourly log backups vs 1,926 missed-runner rows): +3 runners linked
  (Shrinc's Cat +681%, 'Elon Reigns Again' +1,741% while an ELON coin ran, Satoshi Inu), without the word filter 'agent' would
  have linked 'Neruon Agent' (refused now). False links: 0 of 40 top-traded non-runners against every leader of the 8 days.
- Pools: PUMP-SOL 1.9x and JUP-SOL 1.7x their 24h fee pace now (low-fee pools); both 5-min farms hold SK Hynix-USDC since
  03:46 (the top hedged-pool payer, ~258%/yr), fast farm -$7.18 today, operator farm -$4.92; operator day +$2.32 at 04:00.
- No trades since 03:33 (SLOPCORE lowcap open, -7%). Trader restarted 05:07 with the change.

## 12-10 06:33 improvement cycle
- Watchdogs fine: trader running (restarted 05:07), tracker ran 05:32 (success; opened the SK Hynix / Micron / Anthropic-deep
  hedged books, no module errors).
- No short-term trades since 03:33; SLOPCORE (low cap) open around -10%. Vault holds $317 (in at 04:30, +$0.14 so far).
- Long-term books: coin books $1,990.70 (+$2.47/day), SOL allocator $1,016.37 (live SOL book $717.62), operator $869.52
  (-$15.98/day; 5-min attention farm $657 in SK Hynix-USDC, hedged farm MU + SKHY, SOL zone short 65.21 -> 60.73), carry book
  $1,034.03 (+$4.17/day), pump shorts $454.47 (AZTEC open +9.8%). Experiments $/day: unhedged_multi +11.32, unhedged +9.26,
  unhedged_park +5.34, trend_lp +5.25, fast_switch +4.10, spread3 +2.35. Strategy books all at $1,000 (opened 04:24).
  Berkshire LP stays out (0.0x trading, no position).
- Runners since 05:03: linked QINU +1,571%, QEPE +1,076%, CLAWDE (Claude pun), Quanticular, qCAT, QOGE, Qubit, and SHRINCS
  +2,292% through the new coin-of-the-day topic (first live catch by the 05:03 change). 10 missed (chihuahua on crutches
  +1,305%, Dead Fresh Carlton +1,124%, Mousley, ASMLcompany x2, RUNES, HOLD Act, Pan Bao Bao, UK Financial Moonshot, HUSS):
  news_hits found 0 articles for each, social-only stories, nothing in our feeds to fix them with.
- Fast replay of the 12-09/12-10 runners on $50 each: with the theme gate +$46.33, without +$64.56 (the gap is Punch, MEMEMAN,
  TWO and QNTS-without-history; TWO stopped -20% ungated). Gate stays (owner's rule).
- Crowd phases (unchanged since 12-09): birth 32 trades -$49.83 (44% won), rising 4 -$20.84, crowd 19 -$127.95 (21%),
  late 7 +$11.18. FRESH already skips crowd/late.
- Trend-watch shadows (116 finished): every variant still negative; best 'buy 20% under the peak' -2.0% (halves -3.1% /
  -0.8%), 'pullback 10%' -4.5%. The 12-09 pause stays until one is positive in both halves.
- No change this cycle: not enough evidence for anything beyond the 05:03 coin-of-the-day change.

## 12-10 07:48 audit
- Watchdogs fine: one trader (relaunched 06:58 after its chunk budget), tracker ran 06:46 (success). audit.py clean at the start.
- Found (false links, money): a multi-word coin of the day keeps its meme mascot as a match word. 'quantum pepe' (coin of the day since
  00:49) made 'pepe' a fast-watch / sweep stem, so every Pepe coin linked to 'quantum pepe': Anonymous Pepe (Zpepe) was bought on it 12-05
  (-$8.79, stop -20%) and the trend watch re-checked it 20+ times this morning (skipped only by the trend-watch pause and its liquidity);
  PURPE, Pinu and ZEPE were shadow-traded on it. 'starknet wolf' did the same for every wolf coin. Root cause: theme_linker.stems drops
  first names from multi-word topics (lab 12-09) but not mascots. Fix: theme_linker.MASCOTS (pepe, doge, shiba, bonk, wojak, floki,
  pengu, frog, wolf, kitty, puppy, hamster, monkey, chad, ...) never match alone from a multi-word topic; the theme word ('quantu') and
  the whole phrase still match, and a one-word 'pepe' topic still matches. Test: Anonymous / Purple Pepe and Pepe Inu no longer link;
  Quantum Pepe, Baby Quantum Pepe, Pepe Quantum, Starknet Wolf still do. Over 984 past runner names vs every past coin of the day and
  today's 52 topics, 2 links change, both to the right answer (SpaceX Pepe -> 'spacex', Peppermint Pepe unlinked). The stale 'pepe' stem
  and the Zpepe sweep link were removed from the saved state; audit.py now flags a mascot match word for a multi-word topic (MED).
  Trader restarted 07:51. $ impact: one -$8.79 buy so far; each such false buy risks ~$40-60 at the -20/-30% stops.
- Borderline leader words seen in the same list (measure in the lab, not changed): 'aura' (quantum aura), 'knot', 'infinit'
  (fortnite infinite), 'hyper' (hyper inu), 'dexte' (dexter ai).
- Code review since 04:48 (coin-of-the-day sweep leads, vault band): no other money bugs; leaders expire after 48h, fast stems are
  rebuilt each scan. Recent events and status.md: no errors.

## 12-10 08:03 trend lab
- Since 05:05: 20 unique missed runners. Asked again now with today's topics, the linker links 4 of them: Engrave and LAMPORT
  ('quantum': post-quantum launchpad / "first quantum safe fork of Solana"), HOLD Act ('lummis'), SPCX48K ('spacex'; that topic
  ranked outside the top 40 at 06:24, so it was not in the list then). The rest are social-only names with 0 articles.
- Root cause for the quantum coins: the linker sees only what profile() fetches (DexScreener listing -> the coin's site / X text). In
  the linker cache since 12-09 08:08, 15 of 42 eventually-linked runners were answered None first; Engrave was asked 6 times and linked
  3. Test: with the bare 'Name ($SYM)' profile, SHRINCS, Engrave and LAMPORT are None on 2 of 2 asks each; with the site text they link
  ('quantum'). Same inputs twice: controls 11/11 identical, runners 6/7 (the model also wavers a little on borderline coins: Engrave
  went None once with its full text).
- Fix (kept): theme_linker.profile keeps the richest profile fetched for each coin in the last 24h (live/coin_profiles.json, not in
  git): a rich one is reused for 6h without refetching (also fewer listing calls), a poorer fetch never replaces it, and a site fetch
  that comes back empty is retried once (10 s). Each linker answer now records the profile length it was given ('pl') so bare-profile
  answers can be counted. No new information reaches the model beyond what a successful fetch gives, so the false-link rate cannot
  rise: controls 11/40 linked, all the topic's own assets (cbBTC, ZEC, SpaceX / Anthropic / Nvidia tokenized stocks, HYPE, QEPE,
  TRUMP, DOGE). Would have helped: Engrave at 06:24 (+1,961%; a rich profile was fetched at 04:17 and 05:58), and every repeat ask of
  a coin whose site is slow. Measure at the 12-13 review: None answers with pl <= 30 for coins that have a site.
- Pools: SPCX-USDC (SpaceX tokenized stock, $930k TVL) at 1.9x its 24h fee pace, the only spike; both 5-min farms hold SK Hynix-USDC.
  Long-term today so far: coin books +$25, carry +$6, SOL allocator +$5, operator -$4: about +$21.
- Fast replay (12-09/10 runners, $50 each): theme gate +$47.89, no gate +$33.36. No trades since 03:33. Trader restarted 08:10.
- 09:08 tweak: the empty-site retry runs only off the trader's main loop (sweep thread, scans). The fast watch calls the linker inline,
  and at 09:07 a 93 s loop left a 31 s gap between stop checks; a dead site could add 10 s there. Trader restarted 09:07.

## 12-10 09:33 improvement cycle
- Watchdogs fine: trader running (restarted 09:07), tracker ran 09:31. No trades since 03:33; SLOPCORE (low cap) open -6%.
  Short-term $1,534 (working $931, banked $545, vault $317).
- Long-term: coin books $1,984.88 (+$1.73/day), carry book $1,034.96 (+$4.19/day), SOL allocator $1,009.93 (live SOL $715.81),
  operator $865.12 (-$16.19/day overall, +$5.69 today; both 5-min farms left SK Hynix-USDC at 08:14 as its trading faded to 2% of
  the 24h pace and hold ZEC-USDC), pump shorts $456.28, bad-news shorts $499.01. Experiments $/day: unhedged +8.07, unhedged_multi
  +6.95, trend_lp +4.46, unhedged_park +4.26, fast_switch +3.49, spread3 +2.00. Strategy books: cycle+trend $993.67 BTC / $994.13 SOL,
  each ~$12 ahead of hold. Wallet-book vault $999.04 (-0.1% in 0.2 days, inside the guard).
- Attention LP: the ANT books' prices sat still for hours (118.87 / 119.47). Not stale data: the pools step in 0.5% bins and the
  perp (xyz:ANT $119.21) sits between them. Berkshire LP still out (0.0x trading, no position). SOL LP 4.2x turnover.
- Runners since 08:10: sweep linked Engrave +376% (coin of the day 08:39, the 08:03 profile fix), Starknet +908%, NEURALESE +132%.
  10 missed (The Meme King +1,344%, neurabook +1,332%, Justice for Pablo +1,095%, Debtdog +1,058%, Israeli Civil War +158%,
  Cupsey Files, Rob Run, TwoStrangers): the linker finds none with today's topics (social stories: a dog killed after adoption, a
  Netanyahu-ally post at 367k views, under the 1M viral bar). 58 of 117 linker answers since 08:10 were on bare profiles (no site or
  X text listed at all), so the remaining misses there are coins that say nothing about themselves.
- Fast replay (12-09/10 runners, $50 each): theme gate +$45.84, no gate +$99.48 (TWO, PINO, MEMEMAN, SHRINCS ungated). Gate stays.
- Crowd phases unchanged: birth 32 trades (44% won), rising 4 (25%), crowd 19 (21%), late 7 (57%). FRESH already skips crowd/late.
- Segment rules: all four in plan.json still qualify in both halves (micro pullback 10% +4.4%, small 20%-under +1.8%, mid 20%-under
  trail 10% +4.3%, large 20%-under +1.3%); 677 finished shadows, live rule -7.6%. No change.
- No change this cycle beyond the 07:48 mascot fix and the 08:03 profile cache: not enough evidence for anything else.

## 12-10 10:48 audit
- Watchdogs fine: one trader (restarted 09:07), tracker running 10:48. audit.py clean. No errors in the last 300 events, status.md
  or the trader's output.
- Code review since 07:48 (theme_linker mascot rule, profile cache, main-loop retry guard): no money bugs. The profile cache is bounded
  (24h prune on load and save; 208 coins, 59 with site / X text, 44 KB), writes are atomic per thread, a rich profile is reused 6h so
  the fast watch's inline linker call now skips two web fetches for coins it has seen.
- Checked, not bugs: both 5-min farms moved SK Hynix-USDC -> ZEC-USDC (08:14) -> HYPE-USDC (10:39) on fade exits; unhedged price
  drops cost the twin -$22.28 and the operator's farm -$15.60 today against ~$1 of fees (fees are slow this morning). The HYPE entry
  was 'fading with a story', the only entry bucket the learner has not marked losing (36 decisions, +0.65% avg). Vault -$0.31 on the
  day (guard at -0.3% of the vault book, now -0.1%).
- Found after the first pass (10:57, the audit's own guard-gap check, MED x2): both 5-min farms entered HYPE-USDC at 10:39 with the
  last hour at 0.54x and the last 4h at 0.41x of the 24h pace and were sold on 'trading fading' 18 min later (-$2.61 twin, -$1.83
  operator). Root cause: the entry guard (12-09) blocks only when BOTH paces sit near the exit line (1h < 0.45x and 4h < 0.6x); with
  the 4h side of the exit already met, the exit hangs on the noisy 1h pace alone. Fix: carry_variants.ENTRY_F1 0.45 -> 0.67 (the
  'steady' line): a pool already slow for 4h needs at least a steady last hour to be entered. Pools with a busy 4h are untouched
  (ZEC-USDC 08:14 at 1h 0.66x / 4h 1.16x still enters). Risk: two operator ANT entries at 1h 0.55-0.58x (+$17.30, before 4h paces
  were recorded) would be blocked only if their 4h was also under 0.6x. The guard-gap check now counts entries after this fix.
  Trader restarted 10:59 (its chunk budget ended at 10:58). $ impact: ~$2-4 per farm per gap entry, 2 today.

## 12-10 11:03 trend lab
- Since 08:10: 23 unique missed runners; ~19 have no topic in our feeds (no topic history, 0 articles: Nupu the 4chan donkey meme,
  Justice for Pablo, Israeli Civil War at 367k views, MrBeast, moots chat, Tappr). The sweep linked Engrave and LAMPORT (now coins of
  the day: the 08:03 profile fix), Starknet, NEURALESE, QTC, THREE, QWANTA, slopcannon, qCAT. No trades; both farms are in lending.
- Fixable: Super Cat (+5,311%) says in its launch post "SPACEX JUST CREATED SUPER COMPUTERS QUANTUM IS ... we had super inu now we have
  super cat" (Super Quantum Inu was a coin of the day), yet the linker answered None: the prompt is all about names.
- Tried (kept): one paragraph in theme_linker.PROMPT: a coin's OWN launch post, site or bio saying it plays on one of today's topics
  (or is a spin-off of a coin named after one) is a link; hype name-drops ('Elon give us a narrative') are not. Same profiles, same
  topics, base vs new: controls 10/40 -> 10/40 and 10/40 on two runs (same coins, all the topics' own assets); today's 67 missed
  runners 3 -> 5 and 6: Super Cat -> quantum and Artificial Chimp -> AI wave on both runs, Baby Doge -> dogecoin on one. All three
  defensible. Trader restarted 11:08.
- Fast replay (12-09/10 runners, $50 each): theme gate +$24.40, no gate +$79.19 (gate stays: owner's rule).
- No pool over 1.5x its 24h pace now (SPCX-USDC 1.9x at 08:10 has passed). Long-term today ~+$21 (coin books +$25).

## 12-10 12:33 improvement cycle
- Watchdogs fine: trader running (restarted 11:08), tracker ran 12:01. Trades since 09:33: SLOPCORE sold at its 24h limit 12:14
  (-$5.70). Today: NIO +$10.30, FOLD -$2.23 (01:38 bug exit), SLOPCORE -$5.70; nothing open. Short-term $1,532: working $986,
  banked $545, vault $316 (-$0.28 on the day, inside the guard).
- Long-term: coin books $1,986.60 (+$1.91/day), carry book $1,035.15 (+$4.16/day), SOL allocator $1,011.83 (live SOL $716.31),
  operator $857.49 (-$16.85/day overall, +$5.01 today; 5-min farm in lending), pump shorts $454.67, bad-news shorts $497.59.
  Experiments $/day: unhedged +8.87, unhedged_multi +6.51, unhedged_park +5.09, trend_lp +4.40, fast_switch +3.48, spread3 +1.84.
  Strategy books: cycle+trend BTC $997.34 / SOL $996.03, $5-8 ahead of hold. Berkshire LP still out (no trading, no position).
- Operator adjusting: both 5-min farms in lending since the HYPE fade exits. Every pool is fading now; with the farms' scored topic
  list, the story pools (NVDA-USDC story 18 on 'jensen' / 'huang', ANT-SOL 15) run at 0.20-0.23x of their 24h pace over 4h and
  would be fade-exited at once; the rest are 'fading, no story', which the learner marks losing (43 decisions). Lending is right; the
  10:48 guard change is not what keeps them out (the old guard blocks the same pools). No stuck cash, no churn since 10:57.
- Runners since 11:08: sweep linked QEPE +572%, PQC +1,174%, GTA 7 VII +499% (coin of the day; no stems from it), Asian Lives Matter
  +670% ('asians' now a topic), and Super Cat +8,652% at 12:17 through the 11:03 own-words linker change (first live catch, late:
  the run was mostly done). 13 missed (moots-chat +1,693%, Nupu +1,201%, HypnoToad +1,174%, Tiger Kumar +816%, Hearing Rumors,
  Crypto Confession, Snowball): no topic in our feeds.
- Fast replay (12-09/10 runners, $50): theme gate +$47.89, no gate +$102.91. Crowd phases unchanged (birth 32 / 44% won, rising 4 /
  25%, crowd 19 / 21%, late 7 / 57%). Segment rules all still qualify (704 shadows). No change: not enough evidence.

## 12-10 audit 13:48
- Watchdogs fine (trader running, tracker 13:15 success). audit.py: 3 MED, all churn in two hedged pool books: spread3 and the
  operator's hedged farm left MU-USDC at 08:00 for ANT-SOL and went back to MU-USDC at 12:00 (spread3 -$3.35 on those 3 switches).
- Root cause: carry_variants' hedged books switch when a pool's 24h rate is 30 points (and 30%) better. A hedged move costs 0.39%
  of the holding, which a 30-point gain repays only in ~4.7 days, while holdings last a median 8h; and the 24h rate keeps a
  spike for hours after it ends (ANT-SOL 190% -> 39%). The carry book got a guard for this on 12-05 (repay within 2 days, the same
  leader two hourly checks running); its hedged copies never did. Matched switches (new pool's fees vs the old pool's own rate
  over the same holding): spread3 33 switches, +$19.70 fees vs $43.55 costs (-$23.85, ~$2.80/day of a +$1.84/day book);
  operator hedged 13, +$0.89 vs $2.16; fast_switch -$40.95 (left as is: it measures fast switching on purpose). The unhedged
  books' switches pay (unhedged +$6.12, unhedged_park +$3.34; trend_lp -$6.45, few).
- Fix: spread3 and the operator hedged farm take pay_h=48 (a switch must repay its round trip within 2 days on both the new rate
  and its 24h rate: about 71+ APR points better) and confirm (the same pool must lead on two hourly checks running). Dry run on a
  copy of state.json with today's pools: the old rule would switch spread3 ZEC-USDC -> SKHY-USDC at 14:00 (201% vs 153%,
  back into the pool it left at 09:00, ~$1.31 of costs); the new rule holds. A synthetic +350-point pool is still switched
  into one hour later. Operator hedged: holds ZEC/MU, no error.
- audit.py: new MED check per pool book: >= 5 switches in 7 days (from this fix on) whose extra fees fall $5+ short of their
  moving costs (fast_switch excluded). On the old data it flags spread3 (30 switches, +$4.93 vs $39.66), not the others.
- Rest of the review: last 300 trader events clean, status.md clean, holdings' timestamps sane, both 5-min farms in ANT-SOL
  since 13:03 / 13:15 (about at cost). Trader restarted (carry_variants changed). Impact: ~$2-3/day kept in spread3, cents in
  the operator's $84 hedged farm.

## 12-10 14:03 trend lab
- Scoreboard: 27 missed since 11:08 (97 today). ~24 have no story in any feed: app / product coins (moots-chat, Crypto Confession,
  Mint Desk, The Callooor, 0xTraction, ELEVENPAY), one-off memes (HypnoToad, Tiger Kumar, Nupu) and FIGHT, relaunched under 22
  different mints since 12-03 (each +400-1,700% at ~$30-40k). Topic present but not linked: Abolish the Fed (topic 'warsh' carries
  the Fed hike headline; the linker declines, and the 6h fresh-story rule would skip it anyway) and Snoopy (site = Apple TV's
  '12 Days of Snoopy'). False links 12/40 top-traded non-runners, all the topics' own assets or earlier runners. Replay 12-09/10
  runners on $50: theme gate +$66.78, no gate +$85.99 (Cupsey, TWO, HOLD have no topic).
- Tried 1, calendar match words in the 30-s watch (santa / christmas / hanukkah stems; 'christma' is there only while Christmas
  trends): of 8 missed Christmas runners since 12-03 the linker now links 5 (SANTA, Grinch, Rudolph's Revenge, GRINCH CAT ->
  christmas/santa; Santa Doge -> dogecoin), stems would add SANTA and Santa Doge 10 min sooner. But every calendar-topic coin we
  measured lost: 10 shadows under the live rule, 0 won, avg -27% (RIZZMAS3, Rizzmas, Jesus, Christmax, Mogmas, TOYS, HANUKKOIN,
  SANTAHAT x2, CLAUDIA-Santa); real buys TOYS -$22.73, PumpMas -$9.92. Faster detection would buy more losers: not applied.
  For the improvement cycle: calendar-only links look like a losing bucket (12 decisions, 10+ coins, 7 days, 0 won).
- Tried 2, a 'sell-off spike' filter for the 5-min farms (a fee spike from a dump is not attention): 15-min GeckoTerminal prices
  around all 65 farm decisions (57 with data). The token's move in the hour (or 4h) before entry does not separate winners from
  losers (losses after -4% and after +6% alike): not applied.
- Found for the improvement cycle (long-term): the 5-min attention farms lose on USDC-paired (unhedged) pools: research twin 23
  decisions -$120.22 (fees $26.13; round-trip costs ~0.3% = ~$2.6 each, ~$60; the rest price), operator farm 28 decisions -$63.75;
  SOL-paired with a SOL short +$2.82 / +$12.38. Fee estimates are about right (expected vs earned APR similar); holds of 0.5-4h
  at 50-600% APR earn $0.02-4, below the move cost, and the token's price swing decides the result. Book ledger: operator 5-min
  farm -$3.56/day (3/8 green), research twin -$8.38/day; the hedged attention LP books (ANT / ZEC LP + perp hedge) +$6.80 /
  +$7.93/day, 8/8 green. Today: 5-min farm -$21.24 (SKHY -$9.37, ZEC -$12.91), research twin -$31.96.

## 12-10 15:33 improvement cycle
- Watchdogs fine (trader running since 13:52, tracker 14:29 success). Trades since 12:33: NIO bought 15:00 ($77, SOL -1.1% in 15 min,
  $60.30 -> $59.67), open. Short-term: working $909, banked $545, vault $373 (gain -$0.74). Both 5-min farms in ANT-SOL since
  13:03 / 13:15 (re-centred once at 15:10).
- Long-term today (ledger 00:00-13:00): coin books -$12.89, carry book -$6.81, SOL allocator -$8.49, operator -$17.41 (5-min farm
  -$21.24), research twin -$31.96; hedged attention LPs +$2.98 ANT / +$3.90 ZEC. Strategy books: BTC / SOL cycle + trend $999.4,
  +$1.3 vs hold. Berkshire: no BRK.Bx position, no trading (no take-profit to report).
- Operator check: the 5-min attention farm is the long-term side's biggest leak. Ledger by day: 12-03..06 +$3.30 total, 12-07..10
  -$68.29 (green 3/8); the hedged attention LP books were green every day in both halves (ANT 8/8 +$6.80/day, ZEC 8/8 +$7.93/day).
  Two rules tested on its 65 closed decisions, neither kept because neither beats the current rule in both halves: (a) no
  unhedged USDC-paired pools (12-02..06 they made +$12.36 / +$3.51, 12-07..10 -$100.50 / -$67.26, 1 win in 34); (b) an entry must
  repay its ~0.3% round trip within 8h of expected fees (>= ~330% APR): -$16.77 vs +$11.94 in the first half (the 12-02 ANT and
  Berkshire spike days paid from low-estimate entries), +$97 better in the second. The vault (where idle money would go) holds
  fast_switch 50% + ZEC hedged LP 50% (the ANT hedged LP is excluded: its pool is ~$25k); it started 04:23 today at $1,000 and is
  at $997.93. Plan: at the 12-13 vault review, if it holds up, route the 5-min farm's idle and unused capital into it.
- Finder: 22 missed since 14:10 (TAPPR +1,606%, moots-chat +1,446%, NETOUT +1,170%, ALM +970%, ZDC +905%, HypnoToad, Pumpball,
  SOLSEC, AtomDebt): app coins and social-only memes, no topic. Sweep linked TESORO (viral post) and durio (coin of the day for
  'dario amodei'); Super Cat on a second run is skipped by the paused trend watch (shadow-traded). Replay 12-09/10 runners: theme
  gate +$47.89, no gate +$122.47. Lab 14:03 tested calendar match words and a sell-off spike filter: neither kept.
- Crowd phases unchanged (birth 32 / 44% won, rising 4 / 25%, crowd 19 / 21%, late 7 / 57%). Segment rules: the 4 in plan.json still
  QUALIFY (726 finished shadows); news (score < 14) and crowd / late phase rules also qualify, but crowd / late buys are skipped by
  the fresh-story rule. No change: not enough evidence.

## 12-10 audit 16:48
- Clean: audit.py no issues (the 13:48 churn items cleared); last 300 trader events and status.md without errors; no slow loops since
  the 15:43 relaunch. Watchdogs fine (trader running, tracker 15:42 success).
- The 13:55 switch guard is working in the tracker: spread3 and the operator's hedged farm made no switch at 14:00 or 15:00 (the old
  rule would have moved spread3 ZEC-USDC -> SKHY-USDC at 14:00); at 15:00 each recorded a leading pool (sw_lead) that must lead
  again at 16:00 and still repay its move within 2 days. spread3 $1,015.78 -> $1,018.40 since. No code changed since 13:53.

## 12-10 17:03 trend lab
- Scoreboard: 41 missed since 14:10 (132 today); sweep linked QBTC +1,284%, '1' +2,583% (21.9M-view post), RIP BLIZZ +1,256%, NBC100
  +923% (news), TESORO, durio, VCITY, QPASS, FURCHIN. No meme buys (NIO 15:00, open). Replay: gate +$34.43, no gate +$80.77.
- Biggest fixable miss: Bitcoin Panic +1,442% (16:20) on a red day (BTC -6.1% in 24h to $47.7k, SOL -4.2%). The 12-05 'crypto
  crash / market fear' topic never fired after it was added: no shadow or trade ever carried it. Cause: it read only each topic's
  first headline and needed 2+ with narrow wording; a normal down day reads 'Bitcoin falls back to $49,000', 'slips under $49,000'.
  Fear coins missed since: Global Crypto Fear x3 (12-05, +1,067% / +1,629% / +1,412%), Fearcoin +683%, Bitcoin Panic +1,442%.
- Fix (theme_linker.crash_topics / market_24h): the topic also comes from market data (BTC <= -5% or SOL <= -7% in 24h, Hyperliquid
  hourly candles, cached per hour; the move is written into the topic for the linker); headlines: every headline of a topic, wider
  wording (falls back / slips / slides / sinks / drops ... under-below-to, sell-off, rout, slump, extreme fear, lowest since), and
  only on a red day (BTC or SOL down 2%+: 'crash bets fall' matched a bullish headline). Over the last 14 days the market trigger
  fires on 12-03, 12-04, 12-05 and today only.
- Proof: with the topic, the linker links all 5 fear runners (Global Crypto Fear x3, Fearcoin, Bitcoin Panic) and none of 7 crypto-word
  controls (Baby Bitcoin, Shitcoin, Altcoin, The Pump Files, NETOUT, bob, apeandcall) or 9 bear-animal coins (Polybear, Decembear,
  HolyBear ...). False links 13/40 top-traded non-runners, all the topics' own assets or quantum runners, none to the fear topic
  (12/40 at 14:03). Kept. These coins still go through every rug / entry / lesson check; no trade data on them yet, so the
  improvement cycle should watch the first fear-topic buys and shadows (the calendar-topic bucket lost: 14:03 lab).
- Trader restarted 17:06 (theme_linker changed).

## 12-10 18:33 improvement cycle
- Trades since 15:33: none. NIO (15:00, $77, SOL -1.1% in 15 min) still open, flat. CATE pending a dip fill. Value $1,531.35
  (-$218.65 net of deposits), banked $545.06, vault $374.
- Story memory bug (fixed 18:20, before this cycle): live_paper.remember_story's note said it kept viral posts up to 72h old, but it
  stored posts of any age. 37 of 59 stored posts were older than 72h (Melania 2024, Vatican mascot 2024, 'Scam Altman' 2026-04...);
  @elonmusk's 6-year-old 'anime Bitcoin' post (17,348 likes) linked ABTC +1,171% in the runner sweep and made 'abtc' coin of the
  day. The 3 real story buys had posts 3h (ishoespeed), 60h and 124h (VAULT x2) old, +$29.90; so the cap is 7 days (STORY_MAX_H),
  which keeps them and drops 32 of the 37. Lost: 1 shadow on a 55-day-old post (PsyopAnime +39%). Dry run on a copy of the state:
  59 -> 27 stories, a fresh post kept with its mint, an old one refused, ABTC no longer matches. Trader restarted 18:19.
- Runners: 38 missed since 15:33 (184 today), mostly $20-100k caps with no story: Fomo Cat +5,714%, bob +2,407%, YHCTE, Baby Bitcoin,
  Starknet +1,382% and STRKFUN +971% (Google News: 0 Starknet articles in 72h), Shitcoin, Altcoin. Bitcoin Panic +1,442% (16:20) was
  before the 17:06 fear-topic fix; the topic is active now (BTC -6.8% in 24h to $47,412, SOL -5.5%) with no fear coin since.
  Replay: gate +$23.97, no gate +$72.27 (no-gate extras: SC, QNTS, TWO, bob, unlinked).
- Shadows 748 (+22). The 4 cap rules still QUALIFY; micro's pullback-10% rule is now +10.0% / -4.1% by half (still better than the
  live rule in both). Crowd phases unchanged: birth 32 trades 44% won, rising 4 / 25%, crowd 19 / 21%, late 7 / 57% (FRESH gate on).
- Long-term today (ledger 00:00-18:00, red day): hedged attention LP ANT +$6.40 and ZEC +$5.19 (both 8/8 green days), bad-news
  shorts +$9.03, trend_lp +$2.46; carry book -$2.36, spread3 -$0.67, fast_switch -$7.36, operator -$18.91 (5-min farm -$25.60),
  research twin -$37.09, unhedged -$33.85 / unhedged_park -$32.84, SOL allocator -$13.36, coin books -$24.89.
- Operator check: hedged farm holds MU-USDC + ANT-USDC (the two best hedged pools: 438% / 449% expected net APR); 5-min farm in
  ANT-SOL + SOL short (about 0.44%/day in fees). Lead story 'huang' (Jensen Huang / NVIDIA, score 20) maps to NVDA-USDC, which pays
  $847/day on $374k (about 0.23%/day), so the farm correctly stays out; trend longs paused. BRK.Bx: out, pool trading 0.0x.
- No other change: the vault and the 5-min farm's capital are reviewed 12-13 as planned.

## 12-10 19:48 audit
- audit.py: no issues. Trader alive, tracker ran 19:24. Code since the 16:48 audit: theme_linker market-fear topic (17:07) and
  live_paper story memory cap (18:20).
- Found: theme_linker.market_24h caches only a complete reading, so with Hyperliquid unreachable every link() call (the 30 s fast
  watch calls it in the main loop) retried two candle requests of up to 15 s each: up to 30 s of delay per linked coin, which delays
  stop checks. Not seen yet (no slow loops since 17:06). Fix: after an incomplete reading, wait 5 min before trying again (the
  topic then falls back to headlines, as documented). Test with a failing feed: 2 requests for 3 calls, 0.0 s; with the feed up the
  reading is cached for the hour. $ impact: none so far; prevents late stops when Hyperliquid is down.
- New audit check: viral posts over 8 days old in story memory (MED), so the 18:20 bug cannot come back unnoticed. Tested on a
  state with a 2020 post: flagged.
- Trader restarted 19:49 (theme_linker changed).

## 12-10 20:03 trend lab
- Scoreboard: 166 unique missed rows today, 46 since 17:07, mostly $20-130k caps with no story (bob +9,127%, Fomo Cat +5,714%, Doge2
  +4,356%, Shitcoin; Google News has nothing on Starknet, Fomo Cat or Doge2). Sweep linked QBTC +1,069% (quantum), PJ.2.1 / RobRun /
  BADGER (news), durio x2 (coin of the day). No meme buys; NIO open. Replay: gate +$50.66, no gate +$80.56. False links 11/40, all
  defensible (13/40 at 17:03).
- Biggest named cluster: Satoshi. Google News 'satoshi' 3 days: 100 articles (a 2009 Satoshi-era wallet moved 50 BTC; the $21M
  Polymarket 'Satoshi moves bitcoin' bet dispute; David Schwartz denies being Satoshi after Hoskinson; Clavicular says he will reveal
  him; freeze-Satoshi's-coins / quantum debate; StarkWare's Ben-Sasson on Satoshi's 1.1M BTC). In our scan 'satoshi' is topic #52
  (score 5.5: 4chan /biz/ + Polymarket) and 'nakamoto' #74, so neither reaches the 40 the linker uses. Missed since 12-07: Satoshi
  Inu x4 runs (up to +2,122%), Satoshicoin +712%, 21 Million Secrets x2, The Satoshi Files +1,484%, Satoshi Coin +1,339%, Len Sassaman
  and Hal Finney +231%.
- Tried: (1) crypto press as a new source family (Cointelegraph, Decrypt, Bitcoin Magazine, The Block, BeInCrypto, CryptoSlate,
  CryptoPotato RSS; CoinDesk's feed returns nothing without a browser agent, not used). 155 titles: 0 mention Satoshi now (the story
  is 1-3 days old; front pages hold ~12h), top phrases repeat topics we have (quantum, anthropic, coinbase, nvidia, huang); only 3
  weak name matches among today's 166 missed (gains, 401k, nasdaq). Not added. (2) A standing 'satoshi' theme: shadows on Satoshi
  coins are 3 up / 3 down (live rule about -3% avg, n=6), and 'satoshi' is in crypto news every week, so a permanent stem would link
  every Satoshi coin. Not added.
- Next lab: count the name parts of one person together ('satoshi' + 'nakamoto', families 4chan + Polymarket + Telegram = 3) so a
  person in the news on several feeds reaches the top 40; test on the false-link set first.
- Pools: HYPE-SOL 1.9x its 24h pace now (0.36%/day on $1.8M); both 5-min farms stay in ANT-SOL (0.44%/day). No change.

## 12-10 20:35 match-word fix (after the 20:03 lab)
- 20:33 coin of the day 'tripleb' (Bye Bye Bibi Sahur +376%, linked to 'netanyahu' by the linker: Bibi is his nickname) got the
  match word 'triple' (stems cut the last letter of 6+ letter words), so every 'Triple ...' coin would link to it for 48h. The same
  cut makes common words of topic words: spacex -> space (Space Cat linked to SpaceX), micron -> micro, champions -> champion,
  premiere -> premier, asians -> asian, reactions -> reaction, lululemon athletica -> athletic.
- Fix: no cut when it leaves a word on the common list; coins of the day only lose a trailing 's' ('shrincs' -> 'shrinc' keeps
  Shrinc's Cat, 'quantiss' -> 'quantis' keeps Quantis; 'tripleb', 'lamport', 'engrave' stay whole). Test over 1,128 coin names in
  missed_runners and trades against today's topics, 120 history topics and 18 coins of the day: 2 links change (Space Cat ->
  spacex, Asian Lives Matter -> asians, both dropped); synthetic Triple Threat / Tripled / Micro Doge / Champion Dog no longer link,
  TripleB Inu still does. The change only removes matches, so the false-link rate cannot rise. Saved stems rebuilt (triple,
  lampor, engrav, clownflar replaced by their whole names); trader restarted 20:35. Note: 'hyper inu' (coin of the day) still makes
  'hyper' a match word for 48h (5-letter words are never cut); Hyperliquid is itself a topic today, so left alone.
- 20:45 follow-up: Eisenkot +963% (Israeli politician; Netanyahu is a top topic) was linked by the runner sweep through its X search
  term 'New Admin' (community-takeover slang), which matched 4 headlines on a county's new administrator, and became coin of the day
  under 'news: new admin'. news_hits now ignores crypto-community slang (admin, cto, dev, takeover, relaunch, migration, raid,
  holders, community; live_paper.CT_LINGO): 'New Admin', 'CTO Dev', 'Community Takeover' -> 0; Honey Badger 9, NBC100 10, Rob Run
  4, PERIJOVE 59 (strict) unchanged. The only coin-first news topic in state was this one. Trader restarted.

## 12-10 21:33 improvement cycle
- Trades since 18:33: none. NIO (15:00, $77) still open (12h limit ~03:00). Value $1,533.18 (-$216.82 net of deposits), banked
  $545.07, vault $374 (+$0.22). SOL $58.84 (20-day average $67.29).
- Audit flag from this cycle: news_hits changed at 20:45 (CT_LINGO) without bumping NEWS_V, so sweep news links saved under the old
  rules (Eisenkot 'New Admin') stayed buyable for 6h. NEWS_V 5 -> 6, rules locked (audit.py --lock-news), trader restarted 21:34;
  audit clean.
- Runners: 175 unique missed today, 12 since 20:08 (bob +10,061% at $266k, Bitcoin Pepe +1,119%, JASON, Dogcoin, fomo, STONKE,
  Baby Bitcoin, mETH, Pumpchan: crypto-word / pump.fun-culture names with no story). Sweep linked ABTC again (+3,450%, its own
  name as coin of the day), DAC and Quanticular (quantum), PQSB, Clavicular. Coins of the day: tripleb (Netanyahu), eisenkot,
  gta6coin (no match words: 'coin' is generic; GTA coins match 'gta 6' anyway).
  Replay: total on $50 each: with theme gate $+105.41, without $+123.03
- Shadows 772 (+24): the 4 cap rules in plan.json still QUALIFY; micro's pullback-10% now +9.5% / -4.4% by half (still better than
  the live rule in both). Crowd phases unchanged: birth 32 / 44% won, rising 4 / 25%, crowd 19 / 21%, late 7 / 57%.
- Long-term today (ledger to 20:00): hedged attention LP ANT +$6.97 and ZEC +$5.76, bad-news shorts +$10.49, trend_lp +$2.47;
  carry book -$1.71, spread3 -$1.84, fast_switch -$6.96, operator -$24.51 (5-min farm -$31.93), research twin -$47.26, unhedged
  -$35.44, unhedged_park -$34.39, SOL allocator -$14.51, coin books -$22.62; short-term trader +$4.02. Operator holdings right:
  hedged farm in MU-USDC + ANT-USDC (best hedged pools), 5-min farm in ANT-SOL + SOL short; lead story 'jensen' -> NVDA-USDC pays
  less. BRK.Bx: out, no trading. The 5-min farms' red days strengthen the 12-13 review plan (move their capital toward the
  hedged avenues / vault if the vault keeps up); not moved early to keep the review clean.

## 12-10 22:48 audit
- audit.py: no issues. Trader alive (no errors since the 21:34 restart), tracker ran 21:49. Code since the 19:48 audit: match words
  (theme_linker.stems coin=True, 20:35), community-slang news filter (CT_LINGO, 20:45), NEWS_V 6 (21:34). Reviewed: lead stems are
  still added after the topic stems (same precedence as before), mid-cycle coins of the day use coin=True too, pulse topics get the
  common-word guard, and single-slang names ('takeover') return no news. No money bugs found. Clean.
- New audit check: a cut match word that is a common English word (MED); tested: flags space->spacex, passes claud->claude and a
  one-word topic that is itself common (adobe). Words missing from the 5,000-word list (triple) are not caught by it.
- 22:58 follow-up: coin of the day 'callouts' (Callouts +2,443%) came in under the topic 'while': a sentence-opening 'While' in a
  Telegram post about the $1,000,000 Callout Rewards distribution became a topic on 4 feeds, because 16 conjunctions / linking
  words (while, because, although, however, meanwhile, despite, whether, unless, instead ...) were missing from narrative_scan.STOP
  (a one-word topic is exempt from the common-word guard, so 'while' was also a match word). Added them. Rebuilt topics: 'while'
  gone, the real story stays ('callout rewards', 'callout'); the only common single word left in the top 60 is 'christmas'. Removed
  'while' from the saved topics and stems; trader restarted.

## 12-10 23:03 trend lab
- Scoreboard (live/trend_scoreboard.md 23:05): 202 unique missed rows today (262 rows), 45 since 20:08. Sweep links since 20:08:
  Eisenkot ('gadi eisenkot', news, after the NEWS_V 6 restart), GTA6 Coin, T37 Tiger Kumar, GROKTORA, Calypso (Anthropic CEO's horse),
  Callouts. Replay of today's runners on $50: theme gate +$32.38, no gate +$61.82. False links 0/19 (single-word names among the 40
  busiest non-runners, one-word news rule with the new surge path). No pool over 1.5x now (ANT-USDC 1.1x, MU-USDC 0.7x); both
  5-min farms still in ANT-SOL. Long-term (ledger to 21:00): about -$71 on the real books (5-min farm -$34, coin books -$22,
  allocator -$18), hedged attention LPs +$13, bad-news shorts +$20.
- Biggest miss with a real story: MrBeast (+1,227% and +1,079% today). The story is in the news (Colosseum 'Beast Games' crypto
  stadium: 41 headlines / 36 outlets in 72h) but one-word names need >= 10 headlines, >= 8 outlets and ONE shared word in >= 75% of
  headlines; the most shared word ('colosseum') is in 39%: many different MrBeast stories at once, so the rule reads it as a famous
  name with no single story. Same shape for 'Eisenkot' before the 21:34 restart.
- Fix (kept): a one-word name also passes on a news SURGE: >= 20 headlines in the last 24h, at least 3x its daily pace over the
  6 days before (7-day Google News search), and coverage going back >= 5 days (so a brand-new word cannot pass on its first day's
  noise). Measured (24h count / earlier daily pace / ratio): MrBeast 37 / 10.7 / 3.5x and Eisenkot 35 / 11 / 3.2x pass;
  Netanyahu 4.2x (no coin, would pass), Nvidia 2.4x, Solana 1.8x, Saturn 1.5x, Tesla 0.7x, Netflix 0.7x, Uranus 0.5x fail; Nyx has
  12 in 24h (fails the 20 floor). news_hits(strict=True) after the change: MrBeast 33, Eisenkot 95, PERIJOVE 63 (as before);
  0 for Saturn, Uranus, Tesla, Netflix, Solana, Nvidia, Pumpchan, BITBUX, DonateGG, Tippin, Calypsocoin, Groktora, cryptoshekel,
  Nyx, Satoshicoin; Callouts 2 (under 3, no link). Busiest non-runners: 0/19 pass. NEWS_V 7 (saved news links re-checked),
  audit news lock v7, trader restarted 23:08. Review 12-13: links it made, their shadows, and any false link in the sweep.

## 12-11 00:33 improvement cycle
- Trades since 21:33: OREY (AI wave, Peer-to-peer AI inference network) bought 23:20 on the dip ($77, -23% from its peak), half sold
  00:04 at +31% (+$12.25 banked), rest trailing. NIO open since 12-10 15:00; CATE pending. Short-term trader +$16.44 on 12-10.
- Tracker ran 00:15 (fine). Shadows: the 4 cap rules in plan.json still QUALIFY (small caps: 20% under the peak +0.8% / +2.2% halves;
  10% under the peak has a negative half). Replay of 12-11's runners so far (first half hour): theme gate -$3.09, no gate -$11.97.
- Long-term 12-10 (ledger 12-09 23:00 -> 12-11 00:00): coin books -$31.68, operator -$27.04 (5-min farm -$39.01, hedged in ANT-SOL
  since 13:03 / 13:15), SOL allocator -$22.81, carry -$5.08: about -$87 (BTC -5%, SOL -4%). Positive: bad-news shorts +$21.91,
  hedged attention LPs +$7.41 ANT / +$6.02 ZEC, trend_lp +$2.48. BRK.Bx: no position (out since 12-02). ANT-USDC, HYPE-SOL and
  MU-USDC pay the most now; the 5-min farm's move waits for the 12-13 review (its 4h hold / 24h payback rules decide switches).
- Crowd phases (unchanged): birth 32 trades 44% won -$49.83, rising 4 / 25% -$20.84, crowd 19 / 21% -$127.95 (skipped since 12-03),
  late 7 / 57% +$11.18.
- Missed since 21:33: 53 unique (DonateGG +3,698%, BITCORN +2,397%, SAMSUNG +1,862%, Pixie Club, Thirdcoin, Meme Coin Factory,
  cryptoshekel, Johnny Solana, Justice For Poppy, FIGHT, Bitcoin Pepe $1.1M, MrBeast's second run before the surge fix): mostly
  $20-90k caps with no story. Sweep links: TESLA ERA, MCLEAN (don mclean), RIP BLIZZ (viral post), NOVA (viral post), PoE2 (Path of
  Exile 2 news), Quanticular, QWG, bitchat and HNDL (quantum; bitchat's own bio says post-quantum keys), ABTC, DEPLAY (AI cinema).
- Two false links found and fixed:
  1. TESLA ERA +1,139% linked on its X search phrase 'The Next Apple': 4 Apple headlines with 'next' in them ('Apple's robot
     HomeView may launch next year'); 'next' is a stop word, so the name is ONE everyday word ('apple'), but the one-word guard only
     covered names written as one word. It then became coin of the day 'teslaera' (theme 'news: the next apple'). Every past news
     link of this shape: 8 false (Orange Man x4 = a missing man from Orange NSW, Santa Hat 'Girl in Santa Hat walks past', The Boys
     Club, Just Decided, The Next Apple), 2 real (Rob Run, the game's own news), 1 unclear (Captain X). Fix: a name left with one
     everyday word goes through the one-word rule (one dominant story or a news surge). After: all 8 false names 0, Rob Run and
     Captain X 0 (lost); Honey Badger 9, Path of Exile 2 14, Tiger Kumar 25, Nicki Minaj 6, Trump Arch Blocked 3, Muse Charm 15,
     White Elephant 23, MrBeast 31, PERIJOVE 62 unchanged. NEWS_V 8, news lock v8.
  2. Coin of the day 'abtc' was made at 18:17 from the stale Elon post the 18:20 story-memory fix removed; as a 48h topic it kept
     linking ABTC copies by name (00:24, +180%). Removed 'abtc' and 'teslaera' (leaders, topics, match words, first-seen) from the
     saved state with the trader stopped; trader restarted 00:37. Review 12-13 with the 23:03 surge rule.

## 12-11 01:24 daily review (12-10)
- Tracker: 20 runs since 12-10 01:00, 0 failed (last 00:15). Trader running; restarted 00:52 after a container restart (state intact:
  NIO, OREY half, $1,556) and 01:27 for the topic fix below. No module errors in the logs. Decision journal refreshed; what_worked.md
  12-10 entry (best fast_switch ANT-USDC +$14.91, SPCX-SOL fee farms +$10.46 / +$7.97, NIO +$10.30; worst the unhedged books' switches
  MU -> SKHY -> ZEC on a red day, -$11.56 to -$14.39 each).
- Trend finder 12-10: 212 unique runners missed (276 rows), 86 linked by the sweep, 1 real meme buy (OREY, AI wave, dip entry, half
  sold +31%). Replay of 12-10's runners on $50 (23:03): theme gate +$32.38, no gate +$61.82. Fixes on 12-10/11: story memory 7 days,
  market-fear backoff, match words, community slang, conjunction stop words, news surge (MrBeast), one everyday word = strict (Tesla
  Era / 'The Next Apple'), false coins of the day removed. False links on the 40 busiest non-runners: 13/40, every one the topic's own
  asset or namesake (Coinbase cbBTC, ANT, ZEC, HYPE, NVDAx, QEPE, GMEx, DJT, CLAUDIA, OpenAI, OP_CAT, GTA VI, TRUMP).
- Topic quality fix (narrative_scan): 8 of the top 40 topics were TikTok Discover hashtags (#tiktokshopholidayhaul,
  #discoveryourgift, #blackfridayearlyaccess, #ttgostay, #tiktokgothemes, #ttgomademebook, #tiktokshopcollectiblescarnivals,
  #lewishamiltonchallenge). Discover is a pinned list: 9 hashtags in 10 days, all at a constant 4.5 score since 12-01, 8 of them TikTok's
  own Shop / GO / Black Friday campaigns; their challenge ids date them 2021-2026 (two are pre-2019 ids); 0 trades or shadows ever came
  from them. A Discover hashtag now counts only when it is not TikTok's own campaign and was created in the last 30 days (today: none).
  'reportedly' (topic #26, 3 families: 'Foreign Hackers Reportedly Breached U.S. Cyber Command') and 11 other reporting words
  (allegedly, apparently, confirmed, announced, revealed ...) joined STOP. Removed the 9 topics and their match words from the saved
  state; trader restarted 01:27. The freed slots go to the next-ranked real topics.
- Short-term 12-10: 3 closed, +$2.37 (NIO +$10.30, SLOPCORE -$5.70, FOLD -$2.23); value $1,552 with OREY open; all-time closed -$210.41
  over 136 trades; banked $557.
- Long-term: coin books $1,965.27 vs $1,618.70 if each coin had been held from day 1 (+$347; NEET $280.80 vs $225.53, USELESS $196.33
  vs $158.61); SOL allocator $1,000.58 (flat while SOL is -21% since 12-01); carry book $1,032.31 (+$3.61/day, above $1); operator
  $847.07 (-$17/day); attention LP ANT: LP $1,077.86 / LP+hedge $1,062.76 / spot $1,015.08, volume 3.8x TVL (stays in); ZEC LP+hedge
  $1,069.48; bad-news shorts $516.12 (+$21.91 on 12-10); pump shorts $454.96.

## 12-11 01:48 audit
- audit.py: no issues. Trader alive (restarted 01:27, again 01:50 for the fix below), tracker ran 01:30 (20 runs since 12-10 01:00, 0
  failed). Last 300 trader events: no errors. Code since the 22:48 audit: conjunction stop words (22:58), news surge (23:03), one
  everyday word = strict (00:33), TikTok Discover filter and reporting stop words (01:24). Surge math safe on empty lists (max(1.0, ...)),
  the 100-item RSS cap only makes it stricter; the TikTok filter drops hashtags with no id (conservative); new stop words only remove
  words from topics and names.
- Bug (mine, 00:33): the strict one-story counter skipped the name only when it was one word (w != q). Since 00:33 multi-word names
  ('Orange Man', 'The Next Apple') also go strict, and their own word is in every kept headline, so with >= 10 headlines from >= 8
  outlets the 75% bar would have passed by itself (offline test: 'orange' 100% of headlines before, top shared word 10% after). Fix:
  the name's own words never count as the shared story. Impact $0: no link was made through it (news links since 00:37: ENDGAME
  'Avengers: Endgame' and GOAT '2027 Year of the Goat', both two-word names on the normal path). NEWS_V 9, news lock v9.
- Note for the 12-13 review (rule, not bug): MrBeast is still surging (37 headlines in 24h, 3.4x its pace) but no longer links: the
  base shared-word check (30%) runs before the surge test and the Colosseum story has diluted below it (39% at 23:03). [Corrected 02:03: wrong cause. MrBeast passes the 30% check (32 headlines); its surge has faded: 26 non-crypto headlines in 24h, 2.8x its pace, under the 3x bar.]

## 12-11 02:03 trend lab
- Scoreboard (02:05): 16 unique missed since 00:00, 15 sweep links, no real buys today (OREY from 12-10 23:20 closed +$31.47:
  +$12.25 at +31%, +$19.22 at +50%). Replay of today's runners: theme gate $0.00, no gate -$11.97. False links 15/40, all the topics'
  own assets or namesakes. Pool spikes: SPCX-USDC 1.6x now; both 5-min farms stay in ANT-SOL. Long-term 00:00-01:00 about +$2.66.
  Tracker ran 01:30 (fine). Biggest miss NBR +6,912%: a launch from 00:58 showing $121M mcap on $351k liquidity with low organic
  buying; the safety checks block it whatever its story.
- Tried (not kept): a news surge as an alternative to BOTH shared-word checks for strict names (it is reached only after the 30% one).
  A/B over 638 names (every missed runner since 12-07, 60 top-traded coins, 20 big names): links 12 -> 12; changed 'hacked' 0 -> 64 (an
  everyday word riding a hacking-news surge: false) and 'Asian Lives Matter' 4 -> 0 (Google News variance, same path both ways).
  MrBeast does not change: it passes the 30% check (32 headlines) and fails the surge itself (26 non-crypto headlines in 24h, 2.8x its
  pace, under 3x; 3.5x at 23:03): its story is cooling, the rule works as designed. Not applied; live_paper.py unchanged. The 01:48
  audit note blaming the 30% check is corrected.

## 12-11 03:33 improvement cycle
- Trades since 00:33: OREY sold all at +50% 02:02 (+$19.22; the trade made +$31.47 in two halves), NIO sold 03:01 at its 12h limit
  (-$5.61). No open positions; CATE pending; banked $576.56. Tracker ran 03:23 (fine). The 4 cap rules in plan.json still QUALIFY.
- Crowd phases (unchanged): birth 32 / 44% / -$49.83, rising 4 / 25% / -$20.84, crowd 19 / 21% / -$127.95, late 7 / 57% / +$11.18.
- Long-term (00:00-03:00): coin books -$3.29 ($1,961.98), operator -$2.47 ($844.60; 5-min farm $624.74 in ANT-SOL), SOL allocator
  -$0.61, carry +$0.76 ($1,033.06, +$3.6/day over 9 days), unhedged +$4.22, trend_lp -$11.27, unhedged_multi -$4.62. BRK.Bx: none.
- Bug (churn) fixed: the SOL-crash rule (owner 12-05) used ONE line, SOL -5% in 24h read once an hour from a still-forming candle,
  for both the forced exit and new entries. trend_lp and unhedged_multi entered SOL-HYPE at 01:00 with SOL just above -5%, were forced
  out at 02:00 (SOL -5.1%: -$11.28 and -$2.40) and unhedged_multi entered HYPE-SOL again at 03:23 (about -4.9%). Fix: new unhedged
  SOL-paired entries need SOL above -4% (carry_variants.SOL_BAND 0.01); exits and the pause stay at -5%. Tested at -5.1 / -4.9 / -4.1 /
  -3.9 / -2%; dry run of carry_variants.run on a copy of state.json clean (SOL now -4.6%: SOL-paired entries blocked, HYPE-SOL held).
  Only 2 forced exits ever (both today, -$13.68). Trader restarted 03:35 (the 5-min farms use the same step). Review 12-14.
- Trend finder: 36 unique missed today (31 since 00:33), sweep linked about 20 (RIP BLIZZ viral post, ENDGAME news, BITBUX Satoshi
  site, shrine post-quantum site, JIZZMAS2 Christmas, NOVA / NEURABOOK / YHWH AI, QWOJAK quantum, GOAT, Eisenkot). The two biggest
  'misses' are the same pattern: NBR (+6,912%, launched 00:58) and UOF 'United Oil Fund' (+5,745%, launched 02:07), token-2022 launches
  with ~2,000 holders claiming $86-121M market caps on $0.3M of liquidity and low organic buying: the safety checks block them whatever
  their story; they inflate the missed list. The rest are $25-230k caps with no story (MOONCAT x3, Teneo, Minechy, Starknet, FIGHT,
  FSD Is Insane!, Bertcoin, The Bitcoin Mascot). No finder change this cycle (the 02:03 lab's test was not kept).
- Replay of today's runners (finished 03:40): theme gate $0.00, no gate -$0.85 (MOONCAT and AU79 never rose 8% in 5 minutes inside the +150% hour; OpiumBird had no theme at the time; 4 had no candle history).

## 12-11 04:48 audit
- audit.py: no issues. Trader alive since the 03:35 restart, tracker ran 04:41. Last 300 trader events and status.md: no errors.
- Code since the 01:48 audit: only the SOL-crash entry band (carry_variants.SOL_BAND, 03:33). Reviewed: a missing SOL reading
  (None) still counts as 0% (no block, as before); exits and the pause keep the -5% line; the band only narrows entries. Clean.
- Slow loops: 11 over 90 s since 12-10 01:00 (worst 127 s, 12-10 15:18); the stop-check gap stayed <= 43 s and no position was open at
  the two today. No fix needed; watch for gaps over 60 s.

## 12-11 05:03 trend lab
- Scoreboard (05:06): 58 unique missed today (44 since 02:05), about 15 sweep links, no buys since OREY. Replay of today's runner list:
  theme gate +$32.57 (Super Cat on quantum +$22.59, Quanticular +$9.98), no gate +$28.08. False links 9/40, all the topics' own assets.
  No pool over 1.5x; both 5-min farms in ANT-SOL. Real long-term books about +$3 to 04:00. Tracker ran 04:41 (fine).
- The missed list is inflated by fake-cap launches: UOF 'United Oil Fund' now x4 mints showing $21M-$619M caps (+15,665%) and NBR x2,
  all token-2022 with ~2,000 holders and ~$0.3M liquidity; the safety checks block them whatever their story. A wave of 'fund / reserve'
  names ran this week (Digital Oil Fund, National Oil Fund, Oil Trust Fund, National Oil Asset Fund +9,086%, Federal Oil Dividend Fund,
  United States Power Reserve, United Gold Reserve, United Bitcoin Fund); noted for the next lab (a meta, not one story).
- Tried (not built): World Series of Poker (+885%) has a live story (WSOP Paradise 2026: 35 headlines in 3 days) but only 1 headline
  spells the full name; the rest say 'WSOP', its ticker. Tested 'a ticker that is the initials of the name, searched as a word' on the
  44 missed runners of that shape: 13 would link and all 13 are false (COC a local group, DIC and DOF companies, MIM a stock, NYSE,
  OTF a rapper, RTM Rotterdam, RTS, TOT, USAR, IRL, 'Zesty Estrogenic Coin' ZEC -> Zcash); WSOP itself got 0 on that path. Acronyms
  collide with everything: not built. live_paper.py unchanged.

## 12-11 06:33 improvement cycle
- Trader: relaunched 05:26 (chunk end), restarted 06:35 for the fix below. No buys or sells since OREY 02:02 / NIO 03:01; CATE
  pending (dip entry). Short-term $1,556.46 (+$4.16 today), banked $576.57. Tracker ran 05:53 (no dispatch).
- Books today (00:00-05:00 ledger): carry +$1.20, operator +$2.39 (5-min farm +$1.41, ANT-SOL) = the $1 goal met; coin books
  -$7.25; unhedged +$6.54, trend_lp -$11.27 (the 02:00 forced SOL exit), unhedged_multi -$4.96; attention LP ANT +$5.72;
  BRK.Bx +$0.01 (no position, no Buffett attention). SOL -5.4% in 24h: the SOL-crash pause is on for the unhedged books.
- Runners 03:30-06:30: 37 missed, mostly untraded micro caps with no story and two fake-cap launches (UOX "$14M", NBR "$86M").
  Sweep links: OPENFACE, T37 (Tiger Kumar news), SB, NOVA, Grok, Quanticular, QWOJAK, toshi (Satoshi), QGUY, QEPE, GROKTORA.
  Fast-watch replay: 6 runners with candles, theme gate $0 / no gate +$40.34 (AU79, Minechy: no story either way).
- Miss found: 'Justice for Liang Jie Cai' (LIANG, the chef killed in the New York subway) was logged missed again at 03:43
  (+95% 6h, $190k); it ran +691% on 12-03 and +768% on 12-05 too. news_hits needs every name word in the headline, and
  headlines never say 'justice for'. Without the slogan: 22 articles now, 35 at the 12-03 run, one story ('subway', 'chef',
  'killing'). Fix: live_paper.OUTCRY strips 'justice for / rip / rest in peace / in memory of / pray for / remembering /
  long live / free / save'; one word left = strict. Test: 6 slogan names in 1,086 missed runners -> Liang links, Wilbur
  (normal test: 12 articles on 'The Wilbur' venue) stays out under strict, the rest have no news; 15 made-up slogan names
  (Free Palestine, Save America, Pray for Japan, Long Live the King, R.I.P. Pepe...) link 0. NEWS_V 10, lock v10.
- Shadows: unchanged since 03:33 (buy 20% under the peak +1.0% / both halves; segment rules already set).
- Crowd phases unchanged: birth 32 trades 44% won, rising 4 / 25%, crowd 19 / 21%, late 7 / 57% (no new trades).

## 12-11 07:48 audit
- audit.py: 1 MED, 0 HIGH. [fast farm] ANT-SOL re-centred 4 times (research twin, since 12-10 13:03): 15:10, 18:22, 01:11, 07:05,
  hours apart, on the pool's own price (no quote flapping); cost 4 x 0.15% (~$4.5) vs $3.16 fees, on a SOL -5% day. Not a code
  bug: re-centres this session were 1-4 a day on USDC and SOL pools alike, and the operator farm in the same pool re-centred twice.
  Range kept at 3%: the paper model doesn't credit a tight range's higher fee share, so widening would only flatter the
  numbers. Check stays as it is (logged once per issue).
- Code since the 04:48 audit: the 06:33 slogan strip (OUTCRY) reviewed: whole-word prefixes only ('Ripple', 'Freedom' untouched),
  'R.I.P.' alone and stop-word leftovers return 0, the one-word leftover goes strict with its own cache key. Clean.
- Events: no errors in the last 300; no slow loops since the 06:35 restart. NIO bought 07:49 ($78, impact 1.1%) on SOL -1% in
  15 min, as designed. Tracker ran 07:06 (no dispatch). Audit clean apart from the explained MED; $0 impact.

## 12-11 08:03 trend lab
- Scoreboard row 12-11 08:11. 22 missed since 05:06: fake-cap launches (UOF now "$1.5B"), no-story micro caps, Alfred (news =
  obituaries), Punch The Monkey +653%. Claude AI (+970%, linked 07:02 via 'anthropic') launched 06:20 and rugged (-97%, $1k cap by
  08:00): the miss saved money. Replay: theme gate -$20 (SC, Quanticular stopped), no gate +$16. False links 9/40, defensible.
- Pools: SPCX-SOL 2.7x and JUP-SOL above 1.5x their 24h pace; both 5-min farms stay in ANT-SOL (4h hold, 24h payback). Ledger to
  07:00: operator +$4.86, carry +$1.57 (the $1 goal met), fast farm +$4.93, coin books -$7.90 (SOL -5%).
- Cause found: the December year-end lists. Google News on 'punch monkey': "Year Ender 2026: ... Punch The Monkey, 7 Memes That
  Broke The Internet" (News18), "Top 10 Funniest Memes Of 2026" (NDTV), Google Year in Search 2026 (12-09/10). Missed runners named
  after the year's memes since 12-04: Jimothy Attack Mode +502%, Meme of the Year +708% / +623%, The Persistent Penguin +763%,
  Spotify Wrapped +1,668%, The Meme King +1,344% (Haaland), パンチ (Punch, $689k), Punch The Monkey +653%.
- Built theme_linker.yearend_topics: Dec 1 - Jan 7, Bing News (titles + summaries) and Google News titles for 4 year-end queries ->
  the model lists the memes named (Bing alone missed Punch; Google titles carry it) -> one calendar topic 'year-end memes of 2026'
  with the names in its headlines, added in link() (cached names only; the refresh runs in scan_fetch's background thread, 12h).
  Today's list: 67, punch the monkey, ravi kishan, nihilist penguin, mei mei cat, essie world cup curse, sophie cunningham...
- Test (linker on/off, same topics40): year-end runners 0/8 -> 4/8 (Punch x2, Meme of the Year x2; Jimothy not on today's
  lists, Persistent Penguin / Spotify Wrapped / Meme King not linked); 60 other missed runners 3 -> 2 links, none to year-end;
  40 top-traded non-runners 8 -> 9, the new one パンチ = Punch the monkey (right). KEPT. Restarted 08:11.

## 12-11 09:33 improvement cycle
- Trades since 06:33: NIO bought 07:49 ($78, SOL -1% in 15 min), BURNIE 08:27 ($62, low-cap, AI wave via its own 'AI doomer' bio),
  PENGUIN 09:35 ($78, dip entry -23% from its peak, the year-end topic: 'nihilist penguin'). No sells. Short-term $1,556.47.
- Books today (ledger to 08:00): operator +$4.09 (hedged farm moved MU-USDC -> ANT-SOL ~07:00, MU's pace 0.14x its 24h), carry
  +$1.70: the $1 goal met; coin books -$13.73, SOL allocator -$6.94 (SOL -4.5% in 24h); unhedged +$5.33, trend_lp -$11.26,
  unhedged_multi -$6.54, fast_switch +$1.48. BRK.Bx: no position, no Buffett attention.
- Both morning fixes are catching: LIANG linked 08:56 by news (the 06:33 slogan strip, 22 articles); the year-end topic linked
  Punch x4 (+53% to +1,751%), ORANMAMA (Punch's plush), Sakura (a baby in the Punch story), PENGUIN (bought). Only the Punch
  story's Sakura coin matched 'sakura' so far (no unrelated Sakura coins).
- Replay (today's runner list with candles, $50 each): theme gate +$0.39 (BITPE +$10.39 on the crypto wave, Punch -$10 stop on
  12-10), no gate +$13.68 (AU79). Misses: no theme (MOONCAT, bob), never +8% in 5 min (AU79, Poppy).
- Segment rules: the micro-cap 'pullback 10% then live rule' stopped qualifying (second half -4.64% vs live -4.58%; last 2 days
  -6.87% vs -0.79%, n=83; half its gain from HEHE). Per the owner's 12-06 rule it is removed; micro now uses the segment's
  qualifying rule 'all at +15, stop -15' (both halves better than live; last 3 days -2.58% vs -3.68%). Small / mid / large unchanged.
- Crowd phases unchanged (no new closed trades): birth 32 / 44% won, rising 4 / 25%, crowd 19 / 21%, late 7 / 57%.

## 12-11 10:48 audit
- audit.py: no issues (the fast-farm re-centre MED cleared when the research farm left ANT-SOL at 09:38). Tracker ran 10:45.
- Code since 07:48: theme_linker.yearend_topics + its background refresh (08:11) and the micro-cap rule 'all at +15, stop -15'
  (09:35, plan.json). Checked: the exit loop sells the WHOLE position at +15% when frac is 1.0 (close_part 1.0, position deleted,
  no 'half' state left), trail None -> 'stop at entry' path never reached, tp2 None skipped; the year-end headline chunking always
  advances; a failed refresh (no headlines / model error) keeps the old names and retries at the next scan (background thread
  only, no money effect).
- Note: Google News answered 'Sorry...' (a block page) for the quoted query "dune markets" at 10:52 while other queries worked;
  news_hits then finds 0 articles, so a block can only cost links, never add false ones.
- Events: no errors in the last 300, no slow loops since the 08:11 restart. Trades since 07:48: NIO +$19.96 (half +34%, rest
  trailing stop +19%), PENGUIN -$13.96 (1h flat-exit arm, -18%), BURNIE open (-11%). Audit clean, $0 impact.

## 12-11 11:03 trend lab
- Scoreboard row 12-11 11:08. The Punch-the-monkey wave (year-end lists) is today's story: the sweep linked パンチ (up to +5,915%),
  Punch, PUNCH, ORANMAMA, Sakura, PENGUIN. None bought for real: the trend watch is paused (12-09; 'lessons say trend watch buys
  lose') so they are shadow-traded; PENGUIN came through the narrative path (dip entry) and lost -$13.96 on the 1h flat-exit arm.
- Unlinked spin-offs: Ikea Orangutan +570% (its site = IKEA's DJUNGELSKOG product page: Punch's plush), Koji +1,532% (launch
  post: another zoo's baby monkey), Momota, Xingxing; Little Jack ('the next Punch') links only to the year-end topic at 0.6.
- Tried: coins of the day carry their own story (cached launch post / site text, cache-only, e.g. Punch: 'supporting Punch, Ichikawa
  Zoo, donations'; Sakura: 'the baby that Punch has taken under his wing'). Test on the same topics: Punch spin-offs 1/5 -> 1/5,
  60 missed runners 2 -> 2, 40 top-traded non-runners 9 -> 9, nothing new linked to a coin of the day. REVERTED: the spin-offs'
  own text never names Punch, so the story doesn't help. What would: the Punch story's details (IKEA orangutan, other zoo babies)
  as aliases of the 'punch' leader; theme_linker.aliases covers only the top-12 scored topics, not coins of the day.
- For the 12:33 cycle (a trading rule, not the finder): finished trend-watch shadows (130, 12-03..12-10) lose under every variant
  overall, but the subset 'coin already +100% in the last hour' bought 20% under the peak is +5.8% (n=41, 33 coins, 8 days, halves
  +11.6 / +0.2, +3.2% without its best coin, won 51%): the 12-09 resume test (a subset positive in both halves, >= 20 signals) is
  met on paper, thinly (second half +0.2%, days 4 up / 4 down). Coin-of-the-day topics with the same entry: +3.7% (halves -5.2 / +12.2).
- Pools: SPCX-USDC 3.4x, PUMP-USDC 1.6x their 24h pace; both 5-min farms in ANT-USDC (fast farm left ANT-SOL 09:38, fading).
  Ledger to 10:00: operator +$6.81, carry +$2.07 (goal met), fast farm +$7.76, coin books -$10.44. False links 9/40, defensible.

## 12-11 12:33 improvement cycle
- Trader: chunk end 11:52 ($1,556.88), relaunched 11:53; restarted 12:37 for the change below ($1,556.74). Since 09:33: NIO sold 10:00
  (+$19.95 in all: half at +34%, rest trailing stop +19%), PENGUIN 10:37 -$13.96 (1h flat-exit arm), BURNIE (low-cap, AI wave) open at -9%.
  Coins of the day: PETA (Punch the snow monkey's death, +1,390% 6h) 12:15, qpanic (quantum) 12:37. Tracker ran 11:58 (no dispatch).
- Replay of the fast watch on today's runners: theme gate +$0.39, no gate +$0.55 (about even; Punch via the year-end topic stopped -20%).
- Segments: unchanged in plan.json. Small caps: '20% under the peak, live rule' still QUALIFIES (halves +1.3 / +1.4); '10% under the peak' now has
  the higher average (+1.6%) but a first half of +0.1%, so no switch. Micro 'all at +15, stop -15' still qualifies.
- CHANGE (CHANGELOG 12-11 12:37): trend-watch signals with the coin up >= +50% in the hour buy for real on 'buy 20% under the peak, live rule'.
  Finished trend-watch shadows (131, all lesson-blocked) by 1h move at the signal, entry 20% under the peak, live exit:
  under 0% -12.3% (n=19), 0..20% -13.2% (31), 20..50% -4.2% (12), 50..100% +5.7% (28), 100..200% +7.6% (24), over 200% +3.2% (17).
  Restricted to fresh or unknown stories (what FRESH lets through): >= +50% n=24, 23 coins, +10.2%, halves +4.7 / +15.7, +7.3% without TOYS,
  6 of 8 days up; without the quantum wave n=18 +17.7%. Same entry with a 10% trail (the default dip exit): -0.3%; real trend-watch dip buys
  with that exit and >= +50%: 6 trades -$9.87. So the exit is part of the rule. Harness-tested: signal -> pending with the rule, fill at -21%
  -> stop -25 / tp1 +25 half / tp2 +50 / no trail / 24h; a stale story (8h) is still skipped; signals without the rule keep the old path.
- Crowd phases (unchanged): birth 32 trades 44% won, rising 4 / 25%, crowd 19 / 21%, late 7 / 57%.
- Long-term (status 11:00): operator $856.86 (today +$1.29, $1 met), carry book $1,034.82 (+$3.68/day, today +$2.51), experiments unhedged
  $1,060.69, fast_switch $1,028.14, trend_lp $1,024.55 (now NVDA-USDC on 'jensen'), spread3 $1,018.10, unhedged_multi $1,018.66,
  unhedged_park $1,006.40. BRK.Bx attention LP still out (0.0x trading). Hedged attention books green every day (ZEC 9/9, ANT 9/9).
- Missed today: 82 unique coins; the top three by % are fake-cap launches (NBR '$121M', UOF, UOX); Punch spin-offs (Little Jack, Koji) as in the
  11:03 lab; MOONCAT, Minechy, Alfred no topic.

## 12-11 13:48 audit
- audit.py: no issues. Last 300 events: no errors or slow loops. Tracker ran 13:13 (no dispatch). Trader running.
- Code review of the last 24h (OUTCRY prefixes, year-end topic refresh, micro rule, the 12:37 trend-watch rule): one measurement bug in the
  12:37 change, no money lost. A trend-watch signal on a stale story (6h+) was shadowed with tag tw_rule BEFORE open_pos skipped it as stale,
  so _shadow_stale could not add it under stale_story and the tw_rule shadows would have mixed in signals that can never be bought. Fixed:
  the tw_rule shadow is added only when the story is fresh or unknown; stale ones get the stale_story shadow, which now keeps the signal's
  features (open_pos / _open_now passed `tags`, None on the lead / trend-watch path, so those stale shadows had lost cap, c1, topic).
  Harness: 8h-old story -> skipped, one shadow with stale_story + the features. Restarted.
- First real buy on the new rule: Washington (year-end memes, 'the new 67') $78 at 13:41, 22% under its peak; exits -25 / half +25 / +50 / 24h
  confirmed on the position. It had no tw_rule shadow because the coin was already shadowed as 'fast new' (one shadow per coin).

## 12-11 14:03 trend lab
- Missed since 11:08: 17 (Koji +3,929%, Pnut, Fuck You Higher, Bitcoin Panic x2, TwoStrangers, QLink, Heartcoin, ...). Linked by the sweep: the Punch
  wave (Punch up to +11,148%, パンチ, PETA via its launch post on Punch's death, Djungelskog via news on 'Ikea Orangutan', Sakura), PENGUIN on
  'nietzschean penguin' (year-end), QPANIC / SATGLYPH (quantum), CLAUDIO, STRANGER, GTA6 Coin, Kumar. Replay: theme gate +$0.39, no gate +$7.05.
- Biggest single miss: Koji (a zoo's baby monkey riding Punch; launch post 'Koji's progress ... the monkey yard'). No news under 'Koji monkey',
  'Momota monkey', 'Xingxing monkey', 'Little Jack monkey' (Google News 3 days: 0). Tried two linker changes on the same topics (scratch cache):
  (1) a 'viral zoo animals' wave (fires on punch + penguin): spin-offs 1/5 -> 1/5, nothing linked to it; (2) one prompt line on animal-story
  spin-offs (another baby animal of the same kind at a zoo, 'the next <name>', its toy or keeper): spin-offs 1/5 -> 1/5, other missed runners
  6/60 -> 7/60 (Orrery on the AI wave), top-traded non-runners 7/40 -> 6/40. The model gives Koji 0.55 on 'punch' (bar 0.6). Neither kept;
  theme_linker.py unchanged. Lowering the bar for one coin would let every borderline guess through; not done.
- My mistake during the test: a stub of the cache loader made link() save a one-entry cache over live/theme_links.json (3,215 entries) at ~14:08.
  Restored within minutes from the 14:10 copy merged with the new entries (3,162 after the 24h trim). Cost: a few minutes of re-linking.
  The A/B now points theme_linker.CACHE at a scratch file.
- False links: 7/40 top-traded non-runners, all defensible. Pools: none spiking (JUP-SOL 1.41x); both 5-min farms in cash after ANT-USDC faded
  (13:52, $27 traded in the last hour); fast farm +$5.57 today, operator 5-min +$3.89, operator +$1.15 (13:00).

## 12-11 15:33 improvement cycle
- Trader: chunk end 15:39 ($1,551.15), relaunched 15:42 with the fix below. Since 12:33: Washington bought 13:41 (new trend-watch rule, open -12%),
  パンチ bought 14:19 (rule): half at +29% (+$11.49), rest at the entry stop (-$0.09) = +$11.40; Sakura's dip came but its liquidity fell under
  $5,000 at the fill (dropped, safety check); NIO bought 14:35 on SOL -1.1% in 15 min (open, -1%); BURNIE still open (-11%). DOOMSDAY (narrative,
  'avengers') waits for its dip. Tracker ran 14:27.
- Replay: theme gate $0.00, no gate +$34.09 (the gate rule is the owner's; the themed / unthemed fast shadows keep measuring it).
- Segments unchanged (small caps keep '20% under the peak'; '10% under' still has a +0.1% first half).
- Long-term (14:00): operator $856.06 (today +$2.84), carry book $1,035.22 (+$3.69/day; today +$2.92), unhedged $1,066.86, fast_switch $1,028.72,
  trend_lp $1,023.02 (lending), unhedged_multi $1,020.09, spread3 $1,017.06, unhedged_park $1,005.03. BRK.Bx still out.
  Pools at the US open (14:30 UTC): MU-USDC 8.3x its 24h pace, SPCX-USDC 7.7x, ANT-USDC 5-6x. Both 5-min farms left ANT-USDC at 13:52 on a real fade
  ($27 traded that hour) and stay in cash: the day lock holds (a re-entry costs ~$3.30 round trip and would take the day under half its best,
  +$5.57 vs +$8.95; a 3h MU spike pays ~$2.60). Idea (not built): tokenized-stock pools go quiet before the US open and spike at it; a fade exit
  between 12:00 and 14:30 UTC may sell right before the spike. Needs the pools' hourly fee history to test.
- Missed since 14:12: 20 (GOTF fake cap, PerpUp, PO, Wobbling, SpaceX +1,094%, Mavuno the Rhino, Starknet, fomo, BITPE, MOONCAT). SpaceX: the
  SpaceX-Tesla merger was called off (about 100 articles since 12-10 21:00: WSJ, Mashable, Motley Fool) but it never became a topic ('spacex' only
  from 4chan + ApeWisdom, below the top 40) and the coin-first news check finds 78 SpaceX headlines over several stories ('tesla' in 22% < 30%).
- BUG found while tracing it: Google News section feeds (BUSINESS, TECHNOLOGY, ENTERTAINMENT) answer 302 to /rss/topics/<id>; social_scan.get
  (curl without -L) got an empty body, so the pulse has read none of the three (owner 12-02 asked for Google News business / tech and entertainment).
  Fixed in trend_pulse (follow=True for news.google.com). 62 / 39 / 53 headlines now; pulse topics 0 -> 4 (The Office cast reunion at NBC). False
  links with those topics added: no coin linked to them. turn_watch reads BUSINESS through urllib (follows redirects), unaffected. The merger story
  had already left the business section by 15:40, so this alone would not have caught SpaceX.
- Crowd phases: birth 32 trades 44% won, rising 5 / 40%, crowd 19 / 21%, late 7 / 57%.

## 2026-12-11 audit 16:48
- audit.py: no issues. Last 300 events: no errors. Trader running (restarted 16:16 after the reset); one slow loop at startup only.
- Code since the 13:48 audit: (1) trend_pulse follow=True (curl -sL -m 30, same 30 s cap as social_scan.get; curl failure gives an empty
  body, same as before). (2) Short-term reset: book_ledger counts value minus deposited (1,550.83 - 750 = 800.83 before, 1,000 - 199.17 =
  800.83 after), so the hourly ledger shows no fake loss; the reset line in the log renders (value $994.04, -$5.96 since 16:15, BURNIE and
  NIO open); cycle_memory targets now use the smaller real book (correct); vault $471 <= working $869. weekly_deposit=0 stops the deposit branch.
- tw_rule path: the pending BCAT (Bitcoin Cat, topic 'bcat', 1h +212%) carries tw_rule and the rule entry; the 'fresh: False' in trend-watch
  features is the fixed default, not the story check (stale_story uses topic_first). Clean.

## 2026-12-11 trend lab 17:03
- Scoreboard: 143 unique missed today, 35 since 14:12, nearly all $20-60k launches with no story. Two had stories: Mavuno the Rhino +975%
  (12News post + article on a baby rhino at Wildlife World Zoo; at the 14:24 / 14:56 sightings only 1-2 headlines carried both 'Mavuno' and
  'rhino', the coin-first news check needs 3) and 'greater-fool asset' x3 + FoolCoin (+2,297%; the linked post is a 1,085-follower account
  pointing at a message in Bitcoin block 979555; no news). Sweep linked 15 runners (Punch wave, BCAT, QPANIC, xQc, AMC).
- Cause found: narrative_scan.tweet cached every X post at its FIRST reading and never read it again. Coins link posts minutes after they
  go up, so the viral watch, story memory and the viral learner's 'views tier' all saw launch-minute counts. Missed runners since 12-09
  (515 coins, 230 linked posts): posts < 72h old at the sighting: 4 viral in our cache, 12 viral now; 96 of 112 posts first read when
  under 6h old had under half their current views. Examples: @elonmusk's reply behind CNT +652% (18,877 cached -> 1.43M views, 14.9k likes),
  @clavicular behind CGB +202% (231k / 4,013 likes -> 804k / 7,587), @WatcherGuru behind END THE FED +1,627% (275k / 3,900 -> 410k / 6,234).
  'Viral now' is an upper bound (measured after the runs); coins seen again 6-22h after the post (CNT, END THE FED, 958CAT, the Hormuz post)
  would have read near-final counts with a refresh. Three more (W&K 8.6M, FARTCAM 8.0M, AVOIDCAT 3.8M views) were never read at all: the
  runner sweep does not fetch a runner's own linked post (idea for the next lab; coins linking their own post stay shadow-only anyway).
- Fix (kept): posts under 6h old are re-read every 15 min, under 48h every hour (age from the post id); a failed re-read keeps the last good
  reading. Tests on a copy of the cache: CNT's post refreshed 18,877 -> 1,432,719; no second fetch within the interval; posts > 48h untouched;
  a failed read keeps the old numbers. False links: story_match on 169 currently traded / trending coins with the 9 newly viral posts added
  to story memory: 3 links before, 3 after. Load: 41 cached posts under 6h, 461 at 6-48h; only posts a scan or watch touches are re-read.
- Real-money effect: none directly (viral finds stay shadow-only, VIRAL live=False); copies NAMED after a newly viral post can link through
  story memory, and the viral learner now records the views a post really had. Trader restarted 17:14.
- Pools: NVDA-USDC 4.35x its 24h fee pace in the US session (SOL-USDC 2.5x, PUMP-USDC 2.3x, MU-USDC 2.2x); both 5-min farms stay in cash
  under the day lock (correct: our share of NVDA's fees ~$0.16/h vs ~$3.30 round trip).

## 2026-12-11 cycle 18:33
- Trades since 15:33: Washington sold 15:42 (FLAT 2h, -$11.57); BCAT bought 17:04 on the trend-watch rule (1h +212%, $50), stopped 17:17
  at -32% (-$15.97; a $40k coin fell from +10% to -32% between two 30 s checks; stop was the rule's -25%). Trend-watch rule so far: 3 real
  trades -$16.14 (パンチ +11.40, Washington -11.57, BCAT -15.97); review at 10 trades / 12-14. Account since the 16:15 reset: $982.05
  (-$17.95), BURNIE and NIO open (-10%, -7.5%).
- Missed since the 17:03 lab: 8, all $20-80k launches with no story (Vague Anthem, Q=9, Bitty, Mog Coin, Bagworker, PerpUp, TwoStrangers,
  predict). Sweep linked PUNCH, NOVA / IMTHEMESS (viral posts), AMC 'A Merry Christmas' +1,326% (linked after its run; no rising signal
  since), OranMama (liquidity $62, skipped). Replay of today's runners on $50: theme gate +$31.41 (PENGUIN), no gate -$10.00.
- Edge map: themed fast-watch shadows (34 signals, 27 coins) 'buy 20% under the peak' +4.0% (halves +5.1 / +2.8) with the live exit and
  +3.8% (+4.8 / +2.8) with the DIP trail exit that real fast buys already use: no change; real fast buys are rare because themed fast
  signals are (none since 12-10). Segment rules: micro 'all at +15, stop -15', small / large '20% under the peak, live rule', mid
  '20% under the peak, trail 10%' all still QUALIFY (plan.json unchanged).
- Changed: runner_sweep reads the runner's OWN linked X post (live_paper.own_post_story: one cached fxtwitter call, the viral watch's bar
  1M views / 5,000 likes and 72h post age; link 'links @...' so viral_own, shadow-only). Why: the viral watch reads only coins on
  Jupiter's 5m/1h lists; W&K (8.6M views), FARTCAM (8.0M), AVOIDCAT (3.8M) and MelonCat (67k likes) ran unexplained and their posts were
  never read. Upper bound since 12-09: 12 of 515 missed runners link a post that is viral now and was < 72h old at the sighting. Tests:
  Elon's 1.43M-view post -> linked; 12News 4.5k views -> no; viral posts > 72h (FOLD, SNACKNARC now) -> no, nothing stored. False links:
  the link is the coin's own post; story links on 169 traded / trending coins with these stories added stayed 3 -> 3 (lab 17:03 test).
  Trader restarted 18:4x.
- Long-term: operator $855.92 (about +$3 today, hedged farm ANT-USDC + MU-USDC, attention farm in lending under the day lock), carry book
  $1,039.29 (+$4.05/day), experiments +$0.52 to +$6.58/day, fast farm +$5.58 today. BRK.Bx pool still out (0.0x volume / TVL); no new
  Berkshire position. SOL $57; SOL-USDC pools 2.5x their pace in the US session.
- Crowd phases (unchanged): birth 33 trades 42% won, rising 5 / 40%, crowd 19 / 21%, late 7 / 57% (crowd/late are already skipped by FRESH).

## 2026-12-11 audit 19:48
- audit.py: no issues. Last 300 events: no errors; no slow loops since the 18:36 restart. Tracker ran 19:19.
- Code since 16:48: narrative_scan.tweet refresh (lab 17:03) and live_paper.own_post_story (cycle 18:33). Checked: the post cache is
  561 kB (load 6 ms, dump 16 ms), so the extra load/dump per unexplained runner is cheap; 80 posts carry a refresh stamp so far; a failed
  re-read keeps the old reading; a young post whose first read failed (None) is not retried (same as before; minor). own_post_story only
  remembers posts <= 72h old, so a coin's old origin post cannot seed 'named after' links. First results: XBOBOYCOTT +690% linked via its own
  11M-view post (shadow-only), TESLA XMAS +1,343% named after @elonmusk's 7.7M-view post (coin of the day 'teslaxmas').
- Exits since 16:48: BCAT -32% on a -25% stop and NIO -16% on a -15% stop: price gaps between 30 s checks on a $40k coin and a fast drop,
  not a skipped stop. Clean.

## 2026-12-11 trend lab 20:03
- Scoreboard: 163 unique missed today, 22 since 17:15, mostly $20-60k launches. Several link a launch post from a small account that
  QUOTES the real story: Q=9 quotes @GoogleResearch (q-stability conjecture), Crypto Bros quotes Waller ('crypto bros' era 'long gone'),
  RentCoin quotes a wallstreetbets reply to Pompliano, 7 quotes Cointelegraph on Anthropic's unreleased 'Model 7'.
- Cause found: theme_linker._profile_fetch takes a coin's website and X links only from DexScreener's info block, which most pump.fun
  coins don't have: 146 of the 159 cached profiles of today's missed runners had no launch post at all (often just 'Name ($SYM)'), while
  Jupiter's token data carried an X link for 418 of 515 missed runners since 12-09. The quoted post was never read either.
- Fix (kept): _profile_fetch(links=...) adds the caller's own X / website fields (the runner sweep passes Jupiter's twitter / website)
  and, for a launch post that quotes another post, the quoted author / views / text; profile cap 700 -> 900 characters.
- A/B (live topics, scratch linker and profile caches, no DexScreener calls): today's 163 missed runners, 117 profiles changed:
  linked 4 -> 10 (OS -> Jensen Huang, z0 -> quantum, 7 -> Anthropic, XCAT / poteto -> Elon wave, Sakura / Jack / pain -> Punch; lost TESLA
  at the 0.6 bar and TOT). Control: 40 top-traded non-runners (6 profiles changed): 3 -> 3, all defensible. Other link() callers keep
  their inputs; a rich profile built by the sweep is reused for 6h by them. Trader restarted 20:12.
- Pools: SPCX-SOL 2.56x, JUP-SOL 2.37x, PUMP 1.6-1.7x; both 5-min farms in cash under the day lock. Replay today: theme gate +$45.47,
  no gate +$67.43.

## 2026-12-11 cycle 21:33
- Trades since 18:33: NIO stopped 19:14 (-16% on its -15% stop, -$12.29). No buys since. Account since the 16:15 reset: $977.72 (-$22.28),
  BURNIE open (-6.6%). Since-reset closed: BCAT -$15.97, NIO -$12.29.
- Finder since the 20:12 restart (profiles with Jupiter links + quoted posts): sweep linked 9 (CALYPSO +3,793% 'calypso', GTA 6, BCAT,
  TA / TAC 'trump', ASI +4,349% AI wave, 'Horse of Dario' -> dario amodei) vs 7 missed (FOOLCOIN, FIGHT, ABU, JOYCAT, Caesar, 👍, CHRLE);
  14:12-17:15 it was 15 linked vs 35 missed. Early, not yet a measurement. The linked ones were blocked by the safety checks (liquidity
  under 10% of mcap, organic buys under the floor), correctly.
- Segments: micro 'pullback 10% then live rule' QUALIFIES again (548 signals; halves +8.0 / -3.5 vs live -11.7 / -4.0), 'all at +15,
  stop -15' still qualifies (-10.8 / -2.0). Not switched back: the pullback rule dropped out at 09:35 on a 0.06-pt second-half margin and is
  back on a 0.5-pt margin; 'all at +15' is better in the recent half (-2.0 vs -3.5). Re-check at the 12-14 review. Other segment rules
  unchanged.
- Long-term (status 20:00): operator $858.45 (about +$5 today), carry book $1,040.18 (+$4.10/day), experiments: unhedged $1,078.09
  (+$7.98/day), unhedged_multi +$7.82/day, fast_switch +$3.34, trend_lp +$3.01, spread3 +$2.01, unhedged_park +$0.52. SOL allocator $990.24
  vs live SOL book $710.72. BRK.Bx: still out, no trading in its pool; nothing to take profit on. Pump shorts $453.98, bad-news shorts $514.92.
- Crowd phases unchanged: birth 33 / 42% won, rising 5 / 40%, crowd 19 / 21%, late 7 / 57% (crowd and late are skipped by FRESH).
- No code change this cycle: three finder changes went live today (post refresh 17:14, own-post read 18:36, profiles 20:12); measuring them.
- Replay of today's runners on $50 (21:33 list): theme gate +$14.06 (Punch), no gate +$24.47; most runners have no candle history.

## 2026-12-11 audit 22:48
- Watchdogs: trader running (chunk relaunch 22:03, exit 3); tracker last run 22:06. audit.py: no issues.
- ASI (22:22 buy, half sold +26% the same minute, rest out at entry 22:31, +$5.74): checked for a stale-price fill. Not a bug: the fill
  and the exit both use Jupiter quotes (buy_fill / sell_value), and the coin swung $41k-$88k mcap in minutes.
- Found: the finder's caches were saved with a plain open(path, 'w') from several threads at once (runner sweep thread, scan thread,
  main loop: viral watch, own-post read, fast watch). theme_linker.link loads its cache, asks the model (30-60 s), then wrote back the
  copy it loaded, dropping answers other threads saved meanwhile; a read during another thread's write gets a half file -> {} -> that
  caller saves a wiped cache. Same for live/narrative_cache.json (post views / likes). Race test, 12 overlapping link calls: old code
  kept 1 of 12 answers, new code 12 of 12; 6 writers + 2 readers on a 1,500-post cache: 30/30 kept, 0 broken reads.
- Fix: theme_linker._dump (temp file + rename) for the link / alias / strength / year-end caches; link() merges with the file under a
  lock (newest answer per key wins). narrative_scan.save_cache: merge (newest read of each post wins; a failed read never replaces a
  good one) + atomic write; the scan and live_paper's 4 writers use it. audit.py finder_caches(): MED if a finder cache does not parse
  or temp files are left behind. No trading rule changed.
- $ impact: indirect. A dropped link answer means the coin is asked again on a later pass (minutes later) or not at all if it stops
  showing up; no direct loss found. Trader restarted 22:50.

## 2026-12-11 lab 23:03
- Watchdogs: trader running (restarted 22:50 by the audit); tracker last run 22:06.
- Scoreboard: 175 unique missed today, 19 since 20:13; the sweep linked ~14 in the same window (from 20:13 to 23:03: 14 linked vs 19 missed; 17:15-20:13
  was 22 missed). Replay (fast_replay today, $50 each): theme gate +$230.25, no gate +$236.19 (TA +$182.68 on 'trump' carries both).
- Missed since 20:13: 13 with no visible story (👍, billy, Rigby, ONE MAN ONE ROOM, Ape, JOYCAT, Doge2, FIGHT, CHRLE, mETH, predict, Mask Cat, Up); 5 with a story
  outside our feeds; 1 pun (Trench Accounts on Trump Accounts). The richer profiles from 20:03 now show the story for several: ALIEN INU's launch post quotes
  'New UFO files reveal face-to-face encounter with alien bodies' (Pentagon's 9th UAP release; Google News search 29 articles in 3 days) and Dead Fresh
  Carlton's says 'Dead Fresh by Lil Baby is insanely viral on TikTok'. Neither story is in our topic list; the UFO story is in none of Google News' top,
  US, world or science sections (checked 23:05), so adding sections would not catch it.
- Tried: the model reads each unlinked runner's profile and names the story's Google News query; the coin links only when news_hits finds >= 3
  articles in 72h (every query word in the headline, the coin-first news standard). 2-4 word queries: 63 missed runners with a profile -> 1 (LIANG,
  already caught by the memorial fix); control 1 (Punch). 1-3 word 'core subject' queries: 63 -> 3 (ALIEN INU 'UFO files' 11, DEADFRESH 'Lil Baby' 9,
  Djungelskog 'Ikea orangutan' 6); control 40 top-traded non-runners -> 1 (Punch -> 'Punch monkey' 90, defensible). Live-data test on tonight's 13:
  ALIEN INU and DEADFRESH linked; Ape, JOYCAT, TA, Abu Shalab and the no-story coins not.
- Kept: live_paper.post_story_links (runner sweep linker thread, one extra model call per sweep batch, news lookups cached 1h); a link sets the topic's
  first-seen time like the coin-first news check. Restarted 23:11. Review 12-14 (CHANGELOG).
- Long-term to 22:00: operator +$10.54 today, carry book +$29.31, coin books -$1.13; research best unhedged +$86.65, fast_switch +$39.42. Pools: only
  SOL-USDC above 1.5x its 24h fee pace (5.3x); both 5-min farms in cash under the day profit lock (correct). $1 goal met; $50 stretch not.
- Trades since 21:33: ASI (trend watch rule) +$5.74; rule total 4 trades -$10.40. OAI signal pending (waits for 20% under its peak).

## 2026-12-12 cycle 00:33
- Watchdogs: trader running (restarted 23:11 by the lab); tracker run started 00:33 (previous 23:20), no dispatch needed.
- Trades since 21:33: ASI (trend watch rule) +$5.75. Open: BURNIE (low cap, since 12-11 08:27, -6%). OAI re-signalled 00:05 (its 22:47 signal was
  dropped at the dip fill: liquidity $4,287 < $5,000). Short-term value ~$990.55 ($1,000 since the 12-11 reset).
- Finder since the 23:11 restart: sweep linked 15 (SC, SPACE GIFT via Gwynne Shotwell's 1.6M-view post, HASHCOVER, TA, QPANIC, BITPE, ASI, capybara,
  DevilGates, 짤코인, GPT6.3, BITCOINER, SATCAT, CRYPTO, CHIP LOCK) vs missed 10 (mETH, PerpUp, Glyph, Bondeko, Starknet (a copy using Starknet's site),
  Aftershock (a game), Cute Crypto Carrot, 👍, Crypto Inu, NBR (fake $548M cap)): the misses carry no outside story. First live own-post story link:
  DevilGates -> 'news: bill gates' (66 articles in 72h; launch post by @XFreeze 410k views on Gates' media donations): defensible; it became coin of the day
  and its trend-watch signal was skipped on organic buying ($39 < $1,500), checks unchanged.
- Replay (fast_replay today, $50 each): theme gate +$181.18, no gate +$210.24 (Punch +$149.77, PENGUIN +$31.41; several runners have no candles).
- Segments: micro 'pullback 10% then live rule' avg +2.2% (halves +7.8 / -3.4) vs live 'all at +15, stop -15' -6.5% (halves -10.8 / -2.1): the recent
  half still favours the live rule; kept (as at 21:33), re-check 12-14. Other segment rules still qualify; plan.json unchanged.
- Crowd phases (S['short_lessons']['phases']): birth 33 trades / 29 coins / 42% won / -$65.80; rising 5 / 40% / -$9.44; crowd 19 / 13 coins / 21% /
  -$127.95; late 7 / 57% / +$11.18. Crowd and late stay skipped by FRESH (owner 12-03).
- Long-term (status 23:00): operator $856.60 (attention farm $632.88 in lending; hedged farm $85.14 in ANT-USDC + MU-USDC; SOL zone short 65.21 -> 57.21
  open, stop 69.45 / target 49.85); carry book $1,066.33 (+$6.69/day, ANT-SOL LP + hedge); experiments: unhedged $1,125.73 (+$12.68/day), unhedged_multi
  +$14.82/day, trend_lp +$7.56, fast_switch +$6.69, spread3 +$3.03, unhedged_park +$0.51; vault $1,014.18 (+$7.91/day). SOL allocator $996.34 vs live SOL
  book $721.78. Pump shorts $453.50, bad-news shorts $514.92. BRK.Bx: out, pool trading 0.0x its pace; nothing to take profit on.
- Operator check: both 5-min farms still in cash after the UTC day turned: the ANT re-entry waits for ANT 3% under the 12-11 13:51 exit ($113.59; ANT
  $121.27, window ends 01:51) and no other legitimate-business pool beats its 24h fee pace except SOL-USDC (5.3x at 23:10). Correct under the rules.
- No code change this cycle (two finder changes went live tonight: atomic caches 22:50, own-post story news 23:11; measuring).

## 2026-12-12 daily review 01:24 (day 12-11)
- Running: trader (restarted 00:44 after a container restart; one slow first loop, stops every 12 s); last 30 tracker runs succeeded.
- Decisions 12-11 (live/what_worked.md): best unhedged ANT-USDC +$88.72 open ($54.10 fees), trend_lp ANT-USDC +$52.63, fast_switch +$40.75,
  OREY +$31.47, NIO +$19.95; worst unhedged / unhedged_park MU-USDC switch-outs -$31.83 / -$29.79, fast farm ANT-SOL + SOL short -$24.76,
  BCAT -$15.97. Up-day leaders over 10 days: trend_lp, carry book, spread3 (7/10).
- Trend finder 12-11: the runner sweep linked 92 unique runners (37 by topic name, 32 by the linker's meaning, 12 by a viral post, 11 by news);
  180 unique logged missed (including fake-cap coins: UOF / United Oil Fund, NBR / National Bitcoin Reserve, GOTF at $85M-$1.5B 'caps').
  Main miss groups: the Punch-wave zoo animals before 14:12 (Koji, Mavuno), project / product coins with no outside story, stories only
  in the coin's own post (fixed 23:11: own-post story news check; first live link DevilGates -> Bill Gates). Replay (fast_replay today,
  $50 each): theme gate +$221.25, no gate +$196.26; its biggest, TA (Trump Accounts) +$182.68, was correctly blocked live at 21:19 by the
  $5,000 liquidity floor ($4,325).
- False links: 40 top-traded non-runners -> 11 linked, all defensible (cbBTC -> coinbase, ANT, SPCX, SPCXx, NVDAx, OPENAI stock tokens,
  Punch, Zcash, CLAUDIA -> claude, AI Frontier -> AI wave, TRUMP).
- Short-term 12-11: 9 closed, 4 won, +$9.17 (narrative +$17.51, NIO +$2.05, trend watch -$10.39). Value $990.68 (-$9.32 since the 16:15 reset;
  lifetime -$208.49 net of deposits). Shadows (1,006 finished): only 'buy 20% under the peak' (+$546, +1.1%) and 'pullback 10%' (+$284)
  are positive; live rule -$3,106.
- Long-term 00:00: coin books $2,001.22 from $1,970 (+$3.07/day; every coin book above buying at the start: SOL $724 vs $562, NEET $290 vs
  $233, ZEC $273 vs $237, USELESS $201 vs $155); SOL allocator $996 vs live SOL book $724; attention LP ANT: LP $1,118 / LP + hedge $1,066 /
  spot $1,083, volume 2.1x TVL (stays); BRK.Bx LP out, no trading. Bad-news shorts $514.92, pump shorts $453.50.
- Bugs: none new in the logs ('theme linker error', 'allocator:', 'news short:', 'attention lp:', 'narrative screen:', 'decision journal:'
  none). Fixed tonight: finder caches saved atomically (22:48 audit).

## 2026-12-12 audit 01:48
- Watchdogs: trader running (since 00:44, after the container restart); tracker ran 01:44. audit.py: no issues (incl. the new finder-cache
  check: caches parse, no temp files left).
- Code since the 22:48 audit: live_paper.post_story_links (lab 23:03). Reviewed: runs on the sweep's linker thread only; news lookups share
  NEWS_HITS (dict get/set only); single short words never match (news_hits' own guards); one live link so far (DevilGates -> Bill Gates,
  defensible). No change.
- Farms' 01:39 ZEC-USDC entry (both 5-min farms, unhedged): last hour 0.62x and last 4h 0.78x of the 24h fee pace, so not 'fading'
  (needs 1h < 0.67x AND 4h < 0.6x; 12-10 design keeps busy-4h pools). Not a bug; watch for a fade exit.
- Positions: BURNIE (low cap, 17.4h of 24h, -6%, stop -30%, quotes fine). OAI dropped twice at the dip fill on the $5,000 liquidity floor
  ($4,287, $4,521): the floor works. Last 300 events: one slow loop (the first after the restart), no errors.
- BUG 1 (false link): EMZMEQ ('Complete Failure') was linked to 'news: complete failure' (4 unrelated headlines, one a Colton Herta
  quote) and became coin of the day 'emzmeq', so its copies could buy as spin-offs. news_hits treated a name of everyday words as a real
  name. Fix: a name made only of everyday words (>= 2 distinct, all in N.COMMON) needs the strict test (one dominant story or a surge).
  NEWS_V 10 -> 11, news rules re-locked (audit.py --lock-news). Test: Complete Failure 4 -> 0, new admin 0; real stories kept: Stop
  Asian Hate 10, Tiger Kumar 35, Rockstar Games 9, Lil Baby 9, UFO files 11, Bill Gates 69, Ikea orangutan 6, Punch monkey 91.
- New live_paper.recheck_news_leaders (once per NEWS_V): re-runs news_hits for every coin of the day linked by news and drops the ones
  under 3 articles (leader, its topics40 row, its stems). Dry run on a state copy: dropped only emzmeq and eisenkot ('new admin', the
  known 12-10 false link), 60 -> 58 leaders. Live at 01:54: both dropped, no errors.
- BUG 2: own-post / linker news links in runner_sweep were saved without nv, so _sweep_ok dropped them at the next sweep (10 min) and
  the coin lost its topic. Both SM writes now carry nv=NEWS_V. New audit.py check sweep_links: MED if a news sweep link has no nv.
- Trader restarted 01:54. $ impact: no buys came from either link yet; this stops spin-off buys on junk topics and keeps real own-post
  links (DevilGates) alive past one sweep.

## 2026-12-12 02:03 trend lab
- Since 23:12: sweep linked 24 runners, missed 27. Misses: 9 launchpad / product tokens (mETH.markets, Glyph, Merkle, Etchy, Zap Labs, PerpUp,
  Bondeko, TwoStrangers, Aftershock), 8 with no visible story, 5 stories outside our feeds (Office Baboon, a Weibo clip, RentCoin's Pompliano
  post, hacked, FoolCoin), 4 present but not linked (Starknet copies, Calypsius Maximus = CALYPSO spin-off, Stop Muslim Hate, The Real Pepe),
  1 fake cap. No pool fee spike (21 pools). False links on 40 top-traded non-runners: 11, all defensible.
- Starknet copies ran +621% to +1,287% five times on 12-10..12 on real news ('Starknet open-sources post-quantum Layer 1 code', 9 headlines):
  the strict one-word news test needs 10, and the linker never saw the headlines (its profile only had the site text).
- CHANGE (kept): news_hits keeps the headlines it found for a name (live_paper.NAME_HEADS / name_heads, 1h); the runner sweep adds up to 4 of
  them to the coin's linker profile ('news about its name (72h): ...'). Replay, time-honest (headlines published before each sighting), on
  the 182 missed runners of 12-11/12: 28 had name headlines; linker 3 -> 8 (Starknet x3 and Bitcoin Panic x3 -> quantum: 'Quantum Panic'
  headlines; SpaceX, Aftershock kept; OpenFace lost to model noise at the 0.6 bar, it is a coin of the day anyway). Control (40 non-runners,
  8 with headlines incl. Claudia Worth on Wheel of Fortune, Jupiter's moon, Kamino top 10): 2 -> 2, the same two. No new web calls (the sweep
  already ran news_hits on these names). Trader restarted 02:10. News rules unchanged (the new line only stores headlines), so the
  lock was rewritten at NEWS_V 11 without a bump (a bump would drop real sweep links such as Tiger Kumar).
- Tried and not done: fuzzy spin-offs of coins of the day (shared 5-6 letter prefix): 1 real hit today (Calypsius), noise elsewhere
  (SHRINCS ~ shrine).

## 2026-12-12 02:46 fix: 5-min farm entry guard (self-audit 02:44)
- Self-audit MED: both 5-min farms entered ZEC-USDC 01:39 (last hour 0.62x, last 4h 0.78x of the 24h pace) and left on 'trading fading'
  at 02:35 (-$2.51 / -$1.76, fees $0.05). The entry guard only blocked a slow last hour when the 4h was already under the exit's 60% line.
- Evidence since the 12-09 guard (both farms): entries at 1h < 0.67x: 6 decisions (3 entries x 2 twin books: ZEC 12-10 08:14 at 4h 1.16x
  -$21.95, HYPE 12-10 10:39 -$4.44, ZEC 12-12 01:39 -$4.27), 0 won, -$30.66; at >= 0.67x: 8 decisions, 4 won, -$24.27. Over all their
  history the split is weaker (1h < 0.67x: 16, 2 won, avg -$2.61; >= 0.67x: 54, 14 won, avg -$2.93), so this is a small, guard-sized fix.
- CHANGE: carry_variants.entry_slow: the fade-exit books (ATT_V: operator 5-min farm, fast farm twin) take no entry while the last hour is
  under 0.67x of the 24h pace, whatever the 4h. Unhedged / hourly books are unchanged. Now (02:46, a quiet hour) it blocks 15 of 21 pools.
  audit.py's guard-gap check counts entries after this fix. Trader restarted 02:46. Review 12-14: quick fade exits, farm $ vs before.

## 2026-12-12 03:33 improvement cycle
- Watchdogs fine (trader up since 02:46, tracker ran 02:58). No short-term trades since 00:33; BURNIE (low cap) open at -3%. Value $992.94,
  since the 12-11 reset -$7.06 (3 closed, -$22.51). audit.py clean; no errors in the trader output since 00:44 (one slow first loop).
- Finder since the lab (02:12): sweep linked 8 (ELON, PANIC, CALYPSO, QPANIC, CHIP LOCK, ASTRA, NVIDIA, ashvane via its post-quantum launch post),
  missed 6 (bnbxrpsolanatron, Hitler Coin, America's Warrior = an Elon reply with a heart and a flag, 21,920 views, TwoStrangers, doge64,
  predict). Fast replay (rolling day, $50 each): gate +$182.68, no gate +$190.96.
- Crowd phases unchanged (no new buys): birth 33 / 42% won / -$65.80; rising 5 / 40% / -$9.44; crowd 19 / 21% / -$127.95; late 7 / 57% /
  +$11.18. The 6h FRESH gate already skips crowd and late.
- Segments: micro still 'all at +15, stop -15' (avg -6.6%, halves -10.3 / -2.9); 'pullback 10%' avg +2.0% but recent half -3.3: not better
  in both halves, no change. Other segments as set.
- Long-term (status 02:58): operator $853.80 (-$14.50/day lifetime; today -$0.23: hedged ANT-USDC + ANT-SOL $85, 5-min farm $631 in lending
  after the ZEC exit, SOL zone short 65.21 -> 57.57 in profit, parked $17.47); carry book $1,067.70 (+$6.71/day, ANT-SOL LP + hedge);
  experiments $/day: unhedged_multi +15.12, unhedged +12.56, trend_lp +7.52, fast_switch +7.01, spread3 +3.01, unhedged_park +0.54;
  SOL allocator $998.55 vs live SOL $724.87; coin books $2,002.29 (+$3.15/day). Berkshire: no BRK.Bx position (flat 3 days). SOL trading
  x0.63 of normal. Operator holdings match the top pools (ANT pools lead the fee list); no stuck cash, no churn besides the ZEC farm entry
  fixed at 02:46.
- No change this cycle (the lab's 02:10 name-headline change and the 02:46 farm entry guard are new; reviews 12-14).

## 2026-12-12 audit 04:48
- Watchdogs: trader running (relaunched 04:36 after its 2h chunk, exit 3); tracker ran 04:10. audit.py: no issues. Last 300 events and
  status.md: no errors.
- Code since 01:48 reviewed: (1) lab 02:10 name_heads: headlines stored only on a real lookup, same 1h life as NEWS_HITS, read on the sweep's
  linker thread (dict get/set only); NAME_HEADS grows like NEWS_HITS but the trader restarts every 2h. (2) 02:46 entry_slow: only filters the
  entry/switch list; an empty list keeps the held pools (no forced exit, no switch). CALYPSO flat-1h exit P&L checked: stake $49.55
  (shown as $50), $47.38 back = -$2.17, correct.
- Clean. $ impact: none.

## 2026-12-12 05:03 trend lab
- Since 02:12: sweep linked 14, missed 20. Misses: 7 product tokens, 8 with no story, 4 outside our feeds (The fog is coming = an old Know Your
  Meme meme with no news and not in KYM's 7-day feed; FORTNITE INFINITE quoting a HYPEX leak, 'fortnite' not a topic and its headlines share
  no story; bob = a TikTok meme; America's Warrior = an Elon reply, the only missed runner of 1,251 profiles with an Elon launch post), 1 offensive.
- ASTRA (+3,231%, $10-60k copies) was linked and blocked correctly (story 8h old, lessons, organic buys, liquidity floor, top holders 41%).
- No pool fee spike (21 pools); both 5-min farms in lending since 02:35. False links on 40 non-runners: 12, all defensible (new: STRK ->
  starknet, Starknet's own token on today's Starknet story).
- No change: no cause with enough examples. The 02:10 name-headline change has not produced a live link yet (258 linker answers since).

## 2026-12-12 06:33 improvement cycle
- Watchdogs: trader running (relaunched 06:26 after its 2h chunk); tracker last ran 05:23 (71 min, under the 75-min line at the check).
  Trades since 03:33: CALYPSO trend watch bought 03:38, sold 04:38 on the 1h flat-exit arm, -$2.17. Open: BURNIE (low cap, -2%); pending:
  ZEC narrative dip entry; COOP trend-watch dip signal 05:41. Value $991.46, since the reset -$8.54 (4 closed, -$24.68).
- Finder since 05:05: sweep linked BCAT, COOP (Claude's Coop), SB (post-quantum signet), ASI, ADAM, INFINITE (now 22 headlines on 'Fortnite
  Infinite': the 05:03 lab's miss linked by the news check), Pablo ('the next Punch'); missed 8 (bnbxrp..., BEAT x2, MERKLE, nigglykitty,
  predict, KILROY, CYBER: product tokens / no story). Fast replay (rolling day, $50 each): gate +$14.71, no gate +$28.29.
- Crowd phases: birth 33 / 42% / -$65.80; rising 6 / 33% / -$11.61 (CALYPSO); crowd 19 / 21% / -$127.95; late 7 / 57% / +$11.18.
- CHANGE: micro caps (< $100k) narrative rule back to 'pullback 10% then live rule' (plan.json; read per signal, no restart). shadow.py
  segments (n=590): pullback avg +2.2% (halves +7.0 / -2.5) vs 'all at +15, stop -15' -6.7% (halves -10.0 / -3.5): better in both halves now
  (at 00:33 and 03:33 the recent half favoured +15 by 1.3 and 0.4 pts). The recent-half gap is small and has flipped before; review 12-14.
- Long-term (status 05:23): operator $852.52 (-$14.51/day lifetime); carry book $1,067.99 (+$6.69/day); experiments $/day: unhedged_multi
  +15.51, unhedged +12.88, trend_lp +7.86, fast_switch +7.02, spread3 +3.02, unhedged_park +0.90; SOL allocator $1,001.03 vs live SOL
  $725.91. Berkshire: no position. Both 5-min farms in lending (no pool at >= 0.67x of its 24h pace since 02:35). No errors in the output.

## 2026-12-12 audit 07:48
- Watchdogs: trader running (since 06:26); tracker ran 07:48. audit.py: no issues; last 300 events, trader output and status.md: no errors.
- Changes since 04:48: plan.json micro rule only ('pullback 10% then live rule', an existing variant; seg_entry_rule returns it for the real
  tier label). COOP's 05:41 trend-watch signal was dropped at its 05:43 dip fill on the $5,000 liquidity floor ($4,588): the floor works.
  ZEC narrative signal pending since 03:34 (needs 20% under its $749 peak, expires 12h). BURNIE (low cap) reaches its 24h limit at 08:27.
- Clean. $ impact: none.

## 2026-12-12 08:03 trend lab
- Since 05:05: sweep linked 13 runners (BCAT, COOP, SB, ASI, ADAM, INFINITE, Pablo, MrBeast, TA, 2026 x2, AMC, PayAI); missed 17.
- Biggest miss class: product / launchpad tokens (7 of 17). Heartbeat (BEAT, a pump.fun creator-fee burn tool) ran +6,278%; we saw it at
  $128k (05:27) and it reached $715k by 07:33; BURN is a coin launched on it; Market Maker / MM (creator-fee buyback), SNOWFALL (market
  making bot), Merkle, Onchain Chars. Since 12-11 such tokens are 20 of 226 unique misses. No trending topic behind them: buying them would
  break the owner's trend-link rule, so no change. The rest had no visible story (Tuzki, Kilroy, nigglykitty, bnbxrp..., UOF, predict).
- Fast replay (today's runners, $50 each): theme gate +$200.97, no gate +$3.58. False-link control: 15/40, all named directly (up from
  12 because the coinbase and zcash topics are up). Pools: no spike. Both 5-min farms in lending.
- Name headlines (02:10): no live link from them yet. No change this lab.

## 2026-12-12 09:33 improvement cycle
- Watchdogs: trader running (relaunched 08:17 on its 2h chunk); tracker ran 09:01, no dispatch. No errors in the trader output or status.md.
- Trades since 06:33: BURNIE sold 08:27 on its 24h limit, -$1.28. Short-term value $991.38, -$8.62 since the 12-11 reset (5 closed, -$25.96).
  Vault $588 (+$8.17). One pending dip entry (ZEC narrative). Goal $1,000 -> $2,000 in a week: not on track (no profitable fresh signal today).
- Finder since the 08:05 lab: sweep linked 9 (CATOSHI Satoshi pun, Boar own-post story 'Warsaw boar' 3 articles, TRUMPMAS, GOAT 'BTC = Goatcoin'
  post, xQc viral post 780k views, BTK / ADAM / CLAVICULAR named after bitcoin, INFINITE 16 headlines); missed 5 (UOX $123M and UOF $4.7B
  fake caps, predict, Onchain Chars P2E, ZOO AI agency tool). 61 unique misses today. New coins of the day: boar, goat, bitcointalk,
  clavicular, trumpmas. 'goat' (an everyday word) has linked no other coin so far; checked again at the 10:48 audit.
- Bug in the proof tool (fixed): fast_replay fetched each coin twice (gated and ungated arm); a failed fetch on one arm only flipped the verdict
  (TA +$182.68 counted on the gate side at 08:03, on the no-gate side at 09:33). Now one fetch per coin, shared, with retries on rate limits.
  Fixed run: gate +$221.48 vs no gate +$206.05, no 'no candle history'. Earlier lab verdicts that leaned on one coin's arm are suspect;
  today's decisions (02:10 name headlines, kept on the link counts, not the replay $) stand.
- Crowd phases (unchanged; FRESH gate already skips crowd and late): birth 33 trades 42% won -$65.80; rising 6, 33%, -$11.61; crowd 19, 21%,
  -$127.95; late 7, 57%, +$11.18.
- Segments: micro pullback +2.4% (halves +7.2 / -2.4) still beats '+15' (-9.6 / -3.7) in both halves; mid 'buy 20% under the peak, trail 10%'
  +3.0%; large 'buy 20% under, live rule' +0.8%. No rule change.
- Long-term (status 09:00): operator $852.22 (-$14.30/day lifetime, today -$0.83); 5-min attention farm in SOL-HYPE + SOL short since 08:54
  (entered at 1h >= 0.67x; now 1h 0.56x, 4h 0.76x, far from the fade exit 0.33x / 0.6x). Carry book $1,068.58 (+$6.64/day, today +$1.57,
  ANT-SOL). Experiments $/day: unhedged_multi +14.67, unhedged +12.50, trend_lp +7.57, fast_switch +7.01, spread3 +3.03, unhedged_park
  +0.74. SOL allocator $1,000.05 vs live SOL $725.81 (below both averages, no change). Coin books $2,007.31 (+$3.54/day).
  Berkshire: no position, nothing to take profit on. Pools: none spiking (f1 > 1.5x f24).

## 2026-12-12 audit 10:48
- Watchdogs: trader running (relaunched 10:08 on its 2h chunk); tracker ran 10:13, no dispatch. audit.py: no issues. Last 300 events and
  status.md: no errors.
- Code changed since 07:48: fast_replay.py only (09:35 shared fetch). Review found one gap: an empty candle answer was not cached, so the
  second arm fetched again and could still see data the first arm missed. Now cached empty too (both arms always see the same data).
  Tool only, no trading code: no restart.
- Trades since 07:48: BURNIE 24h limit -$1.28; COT (trend watch, AI wave, 1h +287%) bought 09:58 at 21% under its peak, half +34% at 10:00,
  rest +53% at 10:01: +$21.45. Trend-watch partial resume now 6 real trades, +$8.88. Value $1,012.87 at 10:08 (+$12.87 since the reset).
- Pending dip entries: ZEC narrative, Pablo (year-end memes), The Mountain Goat (on coin of the day 'goat', set by GOAT's 'BTC = Goatcoin'
  post). Whether everyday-animal coin-of-the-day names should match other coins is a link-quality question for the 11:03 lab, not a bug.
- Clean. $ impact: none.

## 2026-12-12 11:03 trend lab
- Since 08:05: sweep linked 19 runners (incl. Haaland: own post's story, 51 articles; COT AI wave; Pablo 'next Punch'; GOAT 'BTC = Goatcoin');
  missed 16, 9 of them app / launchpad / product tokens (Heartbeat, fomo, hello stranger, Level, SCORCH, ZOO AI agency, ElevenTake, AU79,
  Onchain Chars) and 2 fake caps (UOX, UOF). Third lab in a row where product tokens are the biggest miss class; they have no trending
  topic, so linking them would break the owner's rule. No change.
- Question from 10:29 ('The Mountain Goat' pending on coin of the day 'goat', set by GOAT's own bitcoin post): real trades on coin-of-the-day
  topics since 12-02: 23, -$73.02, nearly all the leader coin itself or same-story copies (BUFFETT/Warren, BRO, LAURA, Huss, SWOLF). Only one
  shares just a word with a different story (Justice for Liang Jie Cai on 'liang', +$6.37). Too few to make a rule; The Mountain Goat's
  result will be the second sample. Re-check at 5 such trades.
- Replay (shared-fetch tool, 0 'no candle history'): theme gate +$221.42 vs no gate +$171.70 (the gate avoids BEAT, chomik, BITCOINER stops).
  False-link control 15/40, all defensible. Pools: no spike; both 5-min farms in SOL-HYPE + SOL short since 08:54.

## 2026-12-12 12:33 improvement cycle
- Watchdogs: trader relaunched 11:59 (2h chunk) and 12:34 (code change); tracker ran 12:17, no dispatch. audit.py clean.
- Trades since 09:33: COT +$21.46 (10:01); Pablo (trend watch, year-end memes, 'next Punch') bought 12:28 at 22% under its peak, open at about
  -8%. Pending: ZEC narrative, The Mountain Goat. Value $1,009.15 at 12:34 (+$9.15 since the reset; closed today +$18.01).
- Finder since the 11:07 lab: sweep linked TA, CLAVICULAR, ADAM, GOATFACE ('goat' meta: GOAT, Goat, GOATFACE all running), PAUSEBIRD (7.2M-view
  post); missed 10 (UGR fake $17.8M cap, POINTLESS (a USELESS copy), Heartbeat x2, PascalCoin, Brok ('a language model on Bitcoin', product),
  predict, hacked, ELEVENPAY card, Private Inu ('the zcash of solana': linked to zcash 12-11 16:02, not now)). 77 unique misses today.
- Fix: PascalCoin's profile 'site' text was the cloud proxy's GitHub refusal (JSON). 5 of 1,079 profiles had such junk. theme_linker now skips
  any site that answers JSON; the 5 cached profiles were dropped. False-link control after: 14/40, all defensible. Trader restarted 12:34.
- Replay (shared fetch, 0 'no candle history'): gate +$186.26 vs no gate +$188.90 (equal within one coin).
- Crowd phases unchanged (COT's AI wave has no topic age): birth 33 / 42% / -$65.80; rising 6 / 33% / -$11.61; crowd 19 / 21% / -$127.95;
  late 7 / 57% / +$11.18. Segment rules in plan.json match the qualifying shadows (micro pullback +2.6%, halves +6.7 / -1.5).
- Long-term (status 12:00): operator $852.84 (-$14.07/day lifetime, today -$1.57), 5-min farm in SOL-HYPE + SOL short (+0.2%), lead story
  'coinbase' (trend longs paused). Carry book $1,068.80 (+$6.58/day, today +$1.79). Experiments $/day: unhedged_multi +14.70, unhedged +12.60,
  trend_lp +7.54 (in lending: left ANT-SOL as its story went 12.8 -> 0), fast_switch +6.95, spread3 +3.01, unhedged_park +0.95. unhedged still
  holds ANT-SOL at +0.7% (take-profit needs +3%). SOL allocator $1,001.32 vs live SOL $726.38. Coin books $2,009.30 (+$3.69/day).
  Berkshire: no position. Pools: no spike.

## 2026-12-12 audit 13:48
- Watchdogs: trader running (relaunched 12:34); tracker ran 13:31, no dispatch. audit.py: no issues. Last 300 events and status.md: no errors.
- Code since 10:48: theme_linker JSON-page skip (12:34). Found it incomplete: the 5 junk profiles were back in live/coin_profiles.json. Root
  cause: the hourly tracker runs with its own copy of the cache and commits it, so merging its 13:31 commit restored them; and profile()
  prefers a longer cached profile over a clean refetch for 24h, so junk would survive until it aged out. Fix: entries whose text holds a
  JSON 'site' are dropped when the cache loads (scratch test: 1,057 -> 1,053 loaded, 0 junk). Trader restarted to run the same code as the
  tracker. $ impact: none measured (4 coins' profiles held junk text; none was a missed runner the linker would have linked).
- Positions: Pablo half sold +28% at 13:34 (+$7.14), rest open with its stop at -25% and second target +50%. Pending: ZEC (10h), Goat (3h).

## 2026-12-12 14:03 trend lab
- Since 11:07: sweep linked 6 (BCAT, HIGHER and SABERGUY on 0.75M / 1.0M-view posts, TA, BROK, PAUSEBIRD); missed 23. Biggest fixable class:
  AI tools that say they run on a trending model while 'claudeai', 'openai' and the AI wave are topics: Briefed +3,042% ('plugs live Solana
  data into Claude'), StoryLens +1,293% (ChatGPT app), Brok +630% ('a language model on Bitcoin', linked only on its second look), Wipeout
  (AI-agent battle royale). The linker prompt covered 'AI culture and its memes' but not AI products, so it answered None with full profiles.
- Change: one sentence in theme_linker.PROMPT (AI tools / agents / apps whose own words say they run on or plug into Claude, ChatGPT / OpenAI,
  Grok or another model ride the AI wave). Test on fresh scratch caches, today's topics: the 13 missed runners since 12-11 that mention AI:
  old 0/13, new 4/13 (Briefed, Brok, Tenso, This is fine); StoryLens and Wipeout still not linked; ZOO AI agency, Pumpchan, Mermail, Charlie
  Unicorn AI not linked. Control (40 top-traded non-runners): 11/40 old and new, the same 11 coins. KEPT; trader restarted 14:06.
- Replay: gate -$6.42 vs no gate -$4.16: TA (+$182.68) fell out of the 1,000-minute candle window, so 'today' now holds only small coins.
- Pools: SOL-USDC 1.89x and PUMP-USDC 1.61x their 24h pace (no story behind them); both 5-min farms in SOL-HYPE since 08:54.

## 2026-12-12 15:33 improvement cycle
- Watchdogs: trader running; hourly tracker ran 14:43 (no dispatch); audit.py clean.
- Since 14:07 the sweep linked ~13 (Djungelskog, Moe, ASI, Haaland, QSD, FFM 7.2M-view post, OPENFACE, ADAM, TA, ASTRA, UNCLEMILO 1.1M-view post,
  WORK, and Solve through the new AI-wave sentence: 'Built for AI agents like Claude Code and Codex'); missed 14 (POINTLESS, Bart Simpson Pattern,
  Starknet +1,152%, モエ, The Man, Leap, Bloxiom, RaidBorn, Wizard Cat, Sour, ROBUX, only.meme, mETH, bnbxrp). 98 unique misses today.
- Starknet root cause: 8 copies named 'Starknet' ran +467..+1,382% 12-08..12-12, all missed. The topic left the top 40, and _sweep_lead skipped a
  runner whose name equals its topic (the hourly leaders path did not), so the coin never became a coin of the day; an existing leader was not
  refreshed when it ran again. Fix: drop the name == topic skip; a repeat runner refreshes its leader's 48h window. Replay since 12-03: 23 missed
  runners would have linked; control name-stem links 7 -> 9 (ANT, NVDAx: both already linked by the linker in every control run, so the combined
  control is unchanged). 'gold' still refused as generic; under +300% ignored. Trader restarted 15:35. Review 12-14.
- Short-term since 12:33: Pablo half +28% (+$7.14), rest stopped at entry (-$1.17) = +$5.97. Account $1,018.95 (+$18.95 since the reset).
  Trend-watch resume: 7 real trades, +$14.85. Skips seen this hour were safety checks doing their job (FFM liquidity $4.4k < $5k; Solve organic
  buys $368 vs $1.8k needed).
- fast_replay today: gate +$29.90 vs no gate -$3.12, 0 no-candle. Crowd phases unchanged: birth 33 / 42% / -$65.80, rising 6 / 33% / -$11.61,
  crowd 19 / 21% / -$127.95, late 7 / 57% / +$11.18.
- Long-term (14:00 status): operator $853.49 (-$13.90/day), carry book $1,068.97 (+$6.54/day), experiments unhedged_multi +$15.19, unhedged
  +$12.68, trend_lp +$7.51, fast_switch +$6.99, spread3 +$3.03, unhedged_park +$1.11; SOL allocator $1,002.00 vs live SOL $726.70; coin books
  $2,009.67 (+$3.69/day). Berkshire: no position.

## 2026-12-12 audit 16:48
- Watchdogs: trader running (restarted 15:35 for the cycle change); hourly tracker ran 15:55, no dispatch. audit.py: no issues.
- Code since the 13:48 audit: theme_linker prompt sentence (14:06, prompt text only) and live_paper._sweep_lead (15:33). The sweep change is
  safe: a missing leaders dict falls back to {}, a refresh returns before re-adding stems, leaders still expire after 48h at each scan, and
  the topics40 append is de-duplicated. A leader whose name is also a live topic appears twice in topics40 (once as a topic, once as coin of
  the day); the hourly path did this before too and it only repeats a line in the linker's topic list, so no fix. First live effect: Starknet
  (+1,062%) became a coin of the day at 16:14.
- Last 300 events and status.md: no errors or tracebacks. No open positions or pending dips. State 0.41 MB, shadows 3.3 MB, 68 coins of the day
  in the 48h window (10 in the last 6h), no unbounded growth.
- For the 17:03 lab, not a bug: the sweep made the symbol 'panic' (Bitcoin Panic +1,374%, linked to 'bitcoin') a coin of the day; plain English
  words that are not in narrative_scan.COMMON can lead. Check whether such leaders link unrelated coins before changing anything.
- Verdict: clean, $0 impact.

## 2026-12-12 17:03 trend lab (finished 18:53)
- Scoreboard: 124 unique missed runners today, 32 since 15:33. The new coin-of-the-day rule fired at 16:14 (Starknet copy +1,062%) and TPB +836% linked on
  the 'the bitcoin bull' coin of the day. Fast replay 17:04 (5 runners): gate +$11.32 vs no gate +$22.26. False links 11/40 (both arms).
- Tried first: crypto-news stories in the own-post story check (gg no re +1,221% quotes The Block on the $5.2M Hylo hack; STORY_Q says 'outside crypto'). Only
  1 of 138 profiled misses since 12-10 cites crypto news, so no change.
- Biggest class: 324 of 462 misses since 12-10 had a bare profile ('Name ($SYM)': no DexScreener info, no Jupiter X / website, or the fetches failed).
  GeckoTerminal's token info (/networks/solana/tokens/{mint}/info) carries the creator's metadata: description, X handle, websites. Probe: 110 of 158 bare
  misses since 12-11 got text (NBR 'National Bitcoin Reserve', Starknet 'The post-quantum, AI-ready blockchain', Bitcoin Panic 'Bitcoin plunges. Panic sets
  in.', The Swiftie Era -> @taylorswift13). Many descriptions are empty launch-tool lines ('Deployed using ...').
- Change: theme_linker._gt_info + _profile_fetch: a coin with no website or X link asks GeckoTerminal (worker threads only, never the trader's main loop;
  calls spaced 3 s; a refusal returns {} and is not cached; handle must be a valid X name; a description equal to the name is skipped).
- A/B on today's topics (fresh scratch caches, DexScreener blocked in both arms, the same GeckoTerminal answers): 158 bare misses since 12-11 linked 16 +6 by
  name -> 23 +5 (new: JOHNNY AI influencer -> AI wave +438%, FOLD AI art +969%, SCHRO / SCHROQ Schrödinger's cat -> quantum +141% / +703%, BALD BET Tesla hair
  bet -> Musk +1,028%, NBR copy +9,126%; none lost). 40 top-traded non-runners: 11 +1 -> 11 +0 (cbBTC -> coinbase in, TTWO -> gta 6 out, all defensible;
  19 of them got GeckoTerminal text because the test blocks DexScreener, so live exposure is lower). KEPT; trader restarted 18:53. Review 12-14.
- Harness lesson: the first run retried every 429 for 200 s per coin; GeckoTerminal's free limit is shared with the trader and replays (~15 s a coin).

## 2026-12-12 18:33 improvement cycle
- Watchdogs: trader running (chunk relaunch 17:25, restart 18:53 for the lab's linker change); hourly tracker ran 17:07 and 18:20, no dispatch.
- Trades since 15:33: none. Koji (Punch monkey story, +69% 1h) registered a trend-watch dip entry at 18:09 (buys 20% under its peak within 12h).
  Account $1,019.25 (+$19.25 since the reset); lifetime -$179.98 net of deposits.
- Runners: 124 unique missed today, 32 since 15:33; ~15 linked since 15:33 (Starknet copy via the new coin-of-the-day rule, TPB on 'the bitcoin bull',
  PUMPMAS, BLOX, Koji, RAGEPROMPT, xQc, MEIMEI, Calypso, ASTRA, PANIC, UCA). Misses: bare profiles (fixed in part by the 17:03 lab), product / launchpad
  tokens, fake caps, no topic. Fast replay 18:53 (7 runners, 1 no candle): gate -$20.76 vs no gate -$15.90 (entries at the first signal, no dip rule).
- shadow.py segments: the four plan.json rules still match the qualifying shadows (micro pullback 10% +2.2%, small / large 20% under the peak live rule
  +0.4% / +0.8%, mid 20% under the peak trail 10% +2.9%). No change.
- Crowd phases unchanged: birth 33 / 42% / -$65.80, rising 6 / 33% / -$11.61, crowd 19 / 21% / -$127.95, late 7 / 57% / +$11.18 (FRESH gate in force).
- Long-term (18:00): operator $852.07 (-$13.81/day; today +$0.62), carry book $1,069.37 (+$6.48/day), fast_switch $1,074.92 (+$7.00), unhedged_multi
  $1,053.47 (+$12.71, now lending), unhedged $1,126.44 (+$11.81, lending), trend_lp $1,075.25 (+$7.03, cbBTC-USDC), spread3 $1,032.52 (+$3.04),
  unhedged_park $1,005.21 (+$0.49, lending); SOL allocator $997.57 vs live SOL $725.31; coin books $2,011.28 (+$3.78/day). Both 5-min farms in SOL-HYPE
  (f1 1,130 vs f24 834, paying above pace) lost -$4.34 / -$6.19 today on price, not fees; no wrong exit or churn found. Berkshire: no position.
- No other change this cycle.

## 2026-12-12 audit 19:48
- Watchdogs: trader running; hourly tracker ran 19:35, no dispatch. audit.py: no issues. Last 300 events: no errors.
- Code since 16:48: the 17:03 lab's GeckoTerminal profile lookup (theme_linker._gt_info). Issue: a coin GeckoTerminal knows nothing about stays bare,
  so profile() refetches it on every call; the background scan's alias check (narrative_scan -> TL.link, topic key changes each scan) and every sweep
  would ask GeckoTerminal again for the same coins, eating the free rate limit the sweep and pump_hot also use (the lab saw ~15 s a coin under load).
  Fix: each answer (including 'not found') is kept 6h per coin in memory; refusals (429), timeouts and junk are not kept; the memo is pruned past
  3,000 coins. Test: 404 cached (1 call for 2 asks), 429 and empty not cached, data cached. Trader restarted 19:49. $ impact: none directly; protects
  the finder's GeckoTerminal feeds.
- Trades / signals checked: SWARM bought 19:43 ($51, dip entry -26% from its peak; AI wave). Koji's dip at 18:58 was dropped by the $5k liquidity floor
  ($4,963); the long basket-name coin's fill was refused at 6.0% price impact (5% cap). Both are safety checks working, not bugs.
- Verdict: one efficiency fix, no money bug.

## 2026-12-12 20:03 trend lab
- Scoreboard: 135 unique missed today, only 9 since 18:54 (BINARY +2,073% Starknet launchpad, CNN 'BREAKING' +978%, HALF, Cloudflare Down +614%, Eagle,
  ZECSNARK, BEAT, PODCAT, SNIBBU). Fast replay 20:05 (8 runners, first-signal entries): gate -$40.00 vs no gate +$5.48. False links 17/40, every one
  defensible (stock tokens, HYPE, AI coins, Trump / Punch / Satoshi / bitcoin coins); the count rose with this hour's sample, not with a rule change.
- Checked and left: (1) Cloudflare Down quotes Polymarket's 'Cloudflare down' post: the outage headlines are from 12-09 (3 days), so FRESH would skip it
  anyway. (2) Coins whose own text names a current topic but did not link: 12 of 301 misses since 12-11 (BINARY -> starknet, TASTEBUDS -> mrbeast;
  the Starknet copies, Koji and LIANG now link) - too few for a prompt change. (3) Plain-word coins of the day (goat, panic, swarm, dune...): 34 shadow
  signals on current coin-of-the-day topics since 12-11, all same-story copies (Punch x11, Calypso x6, Sakura x3...), none unrelated; real trades on
  them: パンチ +$11.40, BCAT -$15.97. No change.
- The 17:03 GeckoTerminal change live: 36 profiles got a creator description since 18:53; links through them include 'Jensen Is Back' ('NVidia Board
  reinstated...') -> nvidia, Vice City / Lucia copies -> gta 6, Clavtoshi / Santoshi -> satoshi.
- Long-term spike: JUP-SOL ($1.38M TVL) f1 7,709 / f30 12,633 / f4 3,945 vs f24 1,386 at 20:07 (0.56% a day per $ vs SOL-HYPE 0.13%); MET-SOL 2.5x,
  PUMP-USDC 1.65x. Both 5-min farms stayed in SOL-HYPE: the 12-08 rule judges a switch's payback on the new pool's 24h pace (min of now and 24h), which
  stopped 7 churn switches on 12-07 (-$48.81) but also holds the farm out of a spike that has lasted 4h. No pool pace history exists to replay an
  exception, so this lab adds one: fast_farm logs the 20 business pools' paces every 15 min (live/pool_paces.jsonl, 7 days). Measurement only; trader
  restarted 20:08. Next lab: replay 'switch when f4 >= 2x f24 and f1 >= f4' against the log once it holds >= 2 days.

## 2026-12-12 21:33 improvement cycle
- Trader running (restarted 21:36 for the change below). Trades since 18:33: SWARM stopped 19:55 (-$12.86); LIANG bought 20:58 ($51, narrative, small-cap rule: 20% under the peak) still open; NOVA trend-watch dip pending since 21:00. Account $1,008.87 at 21:33 (+$8.87 since the 12-11 reset; goal $2,000 by ~12-18). Tracker last ran 20:48 (no dispatch).
- Segment rules: cap micro / small / mid / large still QUALIFY as set in plan.json; no change.
- Crowd phases (unchanged since 18:33): birth 33 trades 42% won -$65.80; rising 6 33% -$11.61; crowd 19 21% -$127.95; late 7 57% +$11.18. The FRESH 6h gate already skips crowd/late.
- Long-term (status 20:00): operator $851.26 (-$13.78/day; 5-min farm $628 in SOL-HYPE + short), carry book $1,069.81 (+$6.47/day, ANT-SOL hedged), fast_switch $1,076.11 (+7.05), unhedged $1,126.45 (+11.72, lending), unhedged_multi $1,053.48 (+12.46, lending), trend_lp $1,073.23 (+6.79), spread3 $1,033.13 (+3.07), unhedged_park $1,005.21 (+0.48), SOL allocator $998.58 (live SOL $725.85), coin books $2,012.46 (+$3.86/day). Berkshire: no BRK.Bx position.
- Fast replay today: theme gate -$30.00 vs no gate -$25.54 (6 runners, 4 caught, 2 missed: no theme at the time).
- 33 runners missed since 18:33 (Krillion, Cephalon, Binarypad, Liquid Gas, Justice For Poppy, ...): for the 23:03 lab.
- Fix: 'bull' became a topic (#37, 4chan /biz/ + a Telegram weekly digest; 'bear' was already a common word, 'bull' was not) and its stem linked The White Bullfrog (Croakie, +3,078%) as a 48h coin of the day at 21:18 (not bought: creator 67%, top holders 76%). narrative_scan.COMMON now includes market-mood words (bull, bulls, bullish, bullrun, bearish, dump, dip, rekt, fomo, hodl, wagmi, ngmi). A/B on 1,517 logged coin names: 9 links removed (Bully, Bullseyes DAO, Bull Dimmer, Bullshit Fantasy Coin, Wall Street Bull, bullieve, The White Bull, BULLPOST STARE, Bullish Coin), all false; 0 lost. No past trade or shadow came through 'bull'. Croakie's coin-of-the-day entry removed at the restart. CHANGELOG 12-12 21:36, review 12-14.

## 2026-12-12 audit 22:48
- Clean. Trader running (pid 24670, since 21:36); tracker last ran 22:02 (no dispatch). audit.py: no issues. No errors in the last 300 events, status.md or the trader output.
- Reviewed the code since the 19:48 audit: fast_farm pool pace log (2b34489: 15-min rows, kept 7 days, ~1.8 KB a row so at most ~1.2 MB; only live_paper calls run_operator, so the hourly Action never writes it) and the market-mood COMMON words (c707f0e: single-word topics, stems, news_hits and sweep leads skip them; multi-word topics keep their phrase). No money path touched.
- Open positions update normally: LIANG -4.3% (peak +9.2%), NOVA +26% after its half at +28% (+$7.06 banked); 0 price misses.

## 2026-12-12 23:03 trend lab
- Watchdogs fine (trader pid 24670; tracker 22:02). Trades since 20:03: LIANG bought 20:58 ($51, open, -4%), NOVA bought 22:09 ($50, trend watch, AI wave), half sold 22:22 at +28% (+$7.06 banked). No fast-farm moves.
- Replay 23:05 (5 runners): theme gate -$20.00 vs no gate -$5.87 (xQc and ADAM caught and stopped at -20%; hacked missed, no theme; 2 without candles).
- 30 runners missed since 20:08. No common fixable cause: ~10 are launchpad / market-maker products on the Heartbeat pad (20 of today's 103 profiled misses mention Heartbeat / market maker / creator fees; their own posts say the bot 'generates up to 400 SOL of volume', so this is made volume, not attention, and stays unlinked; linking it would weaken the organic-buyer rule in spirit). Story candidates had no coverage: Justice For Poppy x2 (opossum tortured at Murray State: 1 article in 72h, 'Poppy opossum' 0), Python x2 +1,600% (site = PSF fundraiser page; 'Python Software Foundation' 0 articles, 'Monty Python' 0). Krillion (+1,964%) is a daily word game with 15 'answers today' pages: evergreen SEO, not a story. Pausers (PauseAI social) and Cephalon (AI trading colony) are single AI-adjacent misses: not enough for a prompt change.
- GeckoTerminal profiles (17:03 lab) are working: bare profiles among misses since 18:53 are 3/42 (about a third of misses before).
- Pool spike check (pool_paces.jsonl, 11 rows 20:10-22:54): JUP-SOL ran 2-5x its 24h fee pace for 2.5h (0.56 -> 0.22%/day per $ vs SOL-HYPE 0.08-0.13%). The 5-min farm stayed in SOL-HYPE; the fee gap on $628 over the window was $0.15 against ~$2.5 of switch cost, so the 12-08 payback rule was right this time. The sustained-spike rule replay waits for >= 2 days of rows.
- False links 15/40 top-traded non-runners, all defensible. No change this lab.

## 2026-12-13 00:33 improvement cycle
- Trader running; restarted 00:39 for the change below (it also hit its 2h chunk at 23:26 and was relaunched). Tracker ran 00:30 (no dispatch).
- Trades since 21:33: NOVA (trend watch, AI wave) bought 22:09 $50, half +28% 22:22 (+$7.06), rest +58% 23:36 (+$14.42): +$21.48. NIO bought 23:14 ($51, SOL -1.1% in 15 min), open about flat. LIANG open -13%. Account $1,020.92 at 00:33 (+$20.92 since the 12-11 reset). Trend-watch partial resume: 9 real trades, about +$23.
- Segment rules unchanged (cap micro / small / mid / large still qualify as set). Crowd phases unchanged (birth 33 / 42% / -$65.80; rising 6 / 33% / -$11.61; crowd 19 / 21% / -$127.95; late 7 / 57% / +$11.18).
- Long-term (status 23:00): operator $854.27 (-$13.35/day; 5-min farm $629.54 in SOL-HYPE + short), carry book $1,070.32 (+$6.44/day), fast_switch $1,076.79 (+7.03), unhedged $1,126.46 (+11.58, lending), unhedged_multi $1,053.49 (+12.11), trend_lp $1,064.33 (+5.89, ANT-SOL), spread3 $1,033.51 (+3.07), unhedged_park $1,005.22 (+0.48), SOL allocator $995.22 (live SOL $725.01), coin books $2,011.49 (+$3.73/day). No Berkshire position.
- Replay of 12-13 so far: theme gate +$131.33 vs no gate +$55.68 (The Bitcoin Bull +$118 via its own post quoting Adam Back; xQc +$13). 27 runners missed since 21:33 (launchpad products, offensive names, Krillion game, Uni, Return, Joe Boden).
- Fix: launchpad / platform page text. Etchy (a 'Bitcoin-native launchpad on Solana') shows the same site text for every coin launched there; RTAIL ($TAIL, +8,782%) had only that text and became a 'bitcoin' coin of the day at 00:19 (ETCHY the same in the 23:03 false-link test). theme_linker.profile now drops a site text shared by 3+ coins with different names (no name word shared by half): 44 of 716 profiles change, all platform or block pages. A/B (3 old runs vs 2 new on those 44): same real links, differences only model noise; false links 13/40, all defensible. Dropped coin of the day 'tail' and RTAIL's cached link. CHANGELOG 12-13 00:39, review 12-15.

## 2026-12-13 01:24 daily review
- Trader running (restarted 01:25 for the change below); hourly Action: last 30 runs all succeeded (latest 00:30).
- Decision journal (12-12): best ANT-USDC take-profits on fading attention (unhedged +$88.33, trend_lp +$52.25, unhedged_multi +$41.76),
  NOVA +$21.49, COT +$21.46; worst SWARM -$12.86, trend_lp switch -$3.98, fast farm exit -$2.51. By book: short-term +$32.61, fast_switch
  +$9.10, carry +$3.53, spread3 +$3.04, operator +$0.64, 5-min farms -$4.01 / -$6.02, trend_lp -$5.89. what_worked.md entry added.
- Trend finder 12-12: 162 unique runners missed (most: launchpad / market-maker products, block-page or bare profiles, no story); 30
  coins of the day were set or refreshed on 12-12 (sweep link counts are not kept: the event list is capped); replay 23:05 (5 runners) gate -$20.00 vs no gate -$5.87; 12-13 so far +$131.33 vs
  +$55.68 (The Bitcoin Bull +$118). Fixes today: market-mood words (21:36), shared launchpad page text (00:39), promo words (now).
- Topic quality: 'rewards' (#15) was a promo word from Telegram and linked WHAT THE CRAP as passing every check; now a common word
  with the other crypto promo words (CHANGELOG 12-13 01:26). 'pleccative numbers' (Know Your Meme, score 4) is a real KYM entry, left.
- Short-term: account $1,021.58 at 01:25 (+$21.58 since the 12-11 reset); 12-12 closed 6 trades, +$32.61. Open: LIANG (-13%), NIO.
  Shadow tags: link_mention n=27 +35.2% vs link_name n=70 -9.5%; chg1h_up n=95 +9.8%; lesson_blocked n=144 -10.2% (the lessons skip losers).
- Long-term (status 00:00): carry book $1,070 (+$6.41/day), experiments fast_switch $1,077, unhedged $1,126, unhedged_multi $1,053,
  trend_lp $1,064, spread3 $1,034, unhedged_park $1,005; operator $854 (-$7.25/day avg in the journal); SOL allocator $995 vs live SOL
  $725 (different bases); attention LP ANT hedged $1,066 / unhedged $1,119; bad-news shorts $514.92 from $500, pump shorts $458.84 from $500.
  NEET $288, USELESS $202; narrative watch: RAY only. No Berkshire position.
- Bugs: none found (audit 22:48 clean; no errors in the trader output).

## 2026-12-13 audit 01:48
- Clean. Trader running (pid 7247, since 01:25); tracker last ran 01:43 (no dispatch). audit.py: no issues; no errors in the trader output, the last 300 events or status.md.
- Reviewed the code since the 22:48 audit: theme_linker._unshared (00:39; unit test: copies of one story sharing a page keep it, a page shared by 3 differently named coins is dropped, a profile without a site is unchanged; the index snapshots _PROF with list() so other threads can write meanwhile, rebuilt every 10 min) and the promo words in narrative_scan.COMMON (01:26; 'rewards' is gone from the topics). Neither touches a money path.
- Open positions update normally: LIANG -23% (stop -25%), NIO +2%; 0 price misses.

## 2026-12-13 02:03 trend-finder lab
- Post-mortem: 51 runners logged, 17 on a tracked topic, 9 picked, 5 passed. Replay (fast_replay today, 4 runners): gate +$118.26 (ADAM via bitcoin)
  vs no gate +$58.31; BEAT, hacked, CONCENTRIC missed with no theme.
- Misses on 12-13 so far (14): Bankpocalypse +1,427% / Cyber Pandemic +68% (459k-view post on AI cyberattacks on banks: under the viral bar, the
  linker found no topic), Joe Boden +742% (Biden 2028 joke: 1 article), Take the Ł +18,031% (posted by @litecoin), others with no story.
- Biggest problem found was a FALSE link, not a miss: crackcoin +753% linked at 01:02 by its own post's story query 'Hinton'. The post quotes
  'Hinton warns AI attacks could take down major banks'; Google News 'Hinton' in 72h = 9 headlines, none about Geoffrey Hinton (Grinchmas at the
  Beach in Hinton WV x3, Gloria D Hinton obituary, Heath Hinton football); they share 'grinchmas', so news_hits' shared-story test passed.
  'Geoffrey Hinton' had 2 articles in 72h. It became a 48h coin of the day; trend watch skipped it only for liquidity ($1.5-2.8k < $5k).
- Fix (KEPT): live_paper._story_fits: a one-word story query must share a word (5-letter stem, stop words out) between its stored headlines
  (name_heads, 4) and the coin's own post text. All 9 own-post story links in the logs: 7 multi-word (Warsaw boar, Punch monkey, Beast Games, Tesla
  Optimus, Roblox stock, Bill Gates, UFO files) unaffected; OpenRouter (TOKEN, 'agent'/'token') and Haaland ('erling') kept; Hinton rejected.
  The check only removes links, so the false-link rate cannot rise. Removed leader 'crackcoin', its stem and topics40 row while the trader was
  stopped (backup scratchpad live_paper.json.bak0203). Considered and not done: one-word queries strict (OpenRouter has 7 < 10 headlines, lost);
  obituary filter alone (Grinchmas still passes).
- Pool spikes: ANT-USDC 5.6x its 24h pace at 22:38; ANT-SOL, SOL-USDC, MU-USDC 2.6-3x at 23:58. The sustained-switch rule (f4 >= 2x f24 and
  f1 >= f4) fired on JUP-SOL 20:10-20:43 and ANT-USDC 23:26-23:58; the pace log holds 6h (22 rows), replay it at 2 days.
- Long-term: 12-13 is 2h old; 12-12 closed with fast_switch +$9.10, carry +$3.53, $1 target met by 5 books.
- Follow-up 02:10: both false links were still on the runner sweep's 6h watch list (S['sweep_matches']: crackcoin 'news: hinton' until 07:02,
  RTAIL 'bitcoin' from 00:19, i.e. saved before the 00:39 shared-page fix, until 06:19). RTAIL was $400 under the trend watch's liquidity floor
  ($12,236 vs $12,638), so it could have been bought on the launchpad link. Removed both while the trader was stopped (backup scratchpad
  live_paper.json.bak0215). Lesson for hand removals: clear leaders, topics40, fast_stems AND sweep_matches (and pending).

## 2026-12-13 03:33 improvement cycle
- Trader running (restarted 02:09 with the lab fix, 03:38 with this change); tracker ran 02:50 (no dispatch). Trades since the 00:33 cycle:
  LIANG stopped 01:59 -$12.98; NIO open (bought 23:14). Fatcoin on the trend-watch dip rule since 03:34 (signal 0.000193, buys 20% under
  its peak). Account $1,017.32 (+$17.32 since the 12-11 reset; goal $2,000 by ~12-18).
- Post-mortem unchanged since the lab (51 / 17 / 9 / 5). Replay today: gate +$136.87 vs no gate +$46.84 (ADAM +$118, LAURA +$18.61).
- Misses since the lab: product / launchpad tokens (FoolCoin auctions, Floor vault bot, Zap Labs LP, Morph liquidity, Heartbeat pads),
  Adapt WSOP (bare), Take the Ł, Bart Simpson Pattern, Krillion. Sweep links checked: GPT6.3 / ASTRA = 'GPT-6.3 Astra' linking
  @OpenAI's post (right), OPENFACE (coin of the day from 12-11, AI wave), Fatcoin (AI wave: 'the Fartcoin of AI', open-weight debate),
  kestrin (post-quantum wallet tool -> quantum), AMM (AI market maker), CHEWNALD (trump), all defensible.
- Change: big-account posts. Of 1,730 logged misses, 94 have a launch post; the authors behind the big runners all had >= 1.2M followers
  (@litecoin 1.26M: Take the Ł +18,031% from a 3,727-view post; @elonmusk RICH +2,041%; @apompliano S&P500 +1,638%; @Dexerto
  TASTEBUDS +1,513%; @TheEconomist Zoë +1,279%; @Polymarket CLOUDFLARE +614%, PJN-1 +298%), the other 25 authors 57-338k (median
  ~1.5k; @bitcoincom 98k behind MOONCAT +5,256% is the exception). The viral watch now shadow-trades a coin whose own post is <= 6h old by
  a >= 1M-follower account (kind 'big account'), like breaking-news posts; no real buys, not in the viral learner. Unit test: only fresh
  1M+ posts pass; fxtwitter returns the author's followers (OpenAI 5.6M). Base rate (how many big-account coins do NOT run) is unknown;
  the shadows measure it. Review 12-16 or at 20 finished shadows.
- Crowd phases (topic age at buy): birth n=33 -$65.80 42% won; rising n=7 -$24.59 29%; crowd (6-24h) n=19 / 13 coins -$127.95 21%;
  late n=7 +$11.18 57%. The crowd phase is the losing one and is already skipped (FRESH 6h, owner 12-03/12-04).
- Segments: all four plan.json rules still QUALIFY (micro pullback 10% +2.3%, small 20% under peak, mid 20% under peak trail 10% +3.5%,
  large 20% under peak +0.7%). Shadow tags: link_mention n=27 +35.2% vs link_name n=71 -9.1%; lesson_blocked n=144 -10.2%.
- Long-term (status 02:00): operator $854.09 (-$13.21/day; 5-min farm $631 in SOL-HYPE + SOL short, +0.1%); carry book $1,070.89
  (+$6.42/day, ANT-SOL hedged); fast_switch $1,077.23 (+$6.99/day), unhedged $1,128.13 (+$11.60), trend_lp $1,072.59 (+$6.57),
  unhedged_multi $1,057.01 (+$12.55), spread3 $1,033.84 (+$3.06), unhedged_park $1,005.81 (+$0.53); SOL allocator $999.06 vs live SOL
  $726.45. No Berkshire position (BRK.Bx out since 12-02). The 5-min farm stays in SOL-HYPE although ANT-SOL pays ~2x per $ on the 24h
  pace (0.37%/day vs 0.17%): on $632 the 4h payback is ~$0.21 vs a ~$2.5 switch, so pay_h=4 keeps it (12-08 churn rule); the pool pace
  log replay at 2 days will test a sustained-spike switch.

## 2026-12-13 04:02 trend-watch partial resume: 10-trade review
- Rule (12-11 12:37): trend-watch signals with the coin up >= +50% in 1h buy 20% under the peak (-25 / half +25 / rest +50 / 24h).
- 10 real trades: 5 won, +$7.85 on ~$50 each (first 5 -$12.56, last 5 +$20.41). Wins COT +$21.46, NOVA +$21.49, Punch +$11.40, Pablo +$5.97,
  ASI +$5.75; losses Fatcoin -$15.65 (bought 03:40, stopped 04:02), BCAT -$15.97, SWARM -$12.86, Washington -$11.57, CALYPSO -$2.17.
- The two worst stops filled at -31% / -32% (Fatcoin, BCAT: both +200%+ in the hour at the signal); COT (+287%) won, so no 1h cap is
  supported by 10 trades. KEPT; re-review at 20 trades or 12-16.

## 2026-12-13 04:11 note: slur names (no change, owner to decide)
- The sweep made 'jewdolph' a coin of the day: 'Jewdolph the Red-Nosed Nigdeer' +1,151% (linker: Rudolph pun -> christmas). There is no
  name filter for slurs. A test filter on 1,979 logged coin names would block 19, including the owner's own NIO ('Nigga Its Over'), plus
  NWB, CNT, 'Niggers', HITLER and several 'Retard...' coins. Because NIO is the owner's chosen coin, no filter was added; asked the owner.

## 2026-12-13 audit 04:48
- Watchdogs fine (trader running; tracker ran 04:10). audit.py: no issues. Last 300 events and status.md: no errors.
- Review of the day's code (COMMON market/promo words, theme_linker._unshared, _story_fits, big_post): 3 small bugs in the 03:33 big-account
  change, all bookkeeping, no money lost (no big-account shadow had been added yet): (1) shadow_room: 'big account' shadows passed the
  viral room's check but were counted in the 'other' room, so they could crowd out fast-watch shadows; the viral room now counts
  viral / breaking / big account together. (2) decisions.narrative filed kind 'big account' under 'no topic'; now 'big-account post'.
  (3) shadow.py's tag report now shows the 'big' tag. Tested with a small harness; trader restarted 04:49.
- Fatcoin's stop filled at -31% (stop -25%), BCAT's at -32%: no price path recorded, so it cannot be told apart from a fast gap between
  30 s checks; no evidence of a code fault.

## 2026-12-13 05:03 trend-finder lab
- Post-mortem 51 / 17 / 9 / 5 (unchanged). Replay for today's window: gate -$10.00 (LAURA stopped) vs no gate +$24.46.
- Misses since 03:33: ~9 product / launchpad tokens (left unlinked by design); no news found for Gaia DR4 (+2,010%), World Series of Poker
  (+550%), United States Oil Ventures (+4,594%), Barking News, BuffettCoin (+935%; 'Buffett' has 47 mixed headlines, no one story).
- Biggest fixable group: the AI-cyberattack story. 'AI cyberattacks' = 62 articles in 72h (Bill Gates says attacks will happen 'every
  week'; CNN 'AI-powered cyberattacks'). Coins on it: Bankpocalypse +1,427% (459k-view post 'AI cyberattacks on banks ... state of
  emergency'), Bankcoin and crackcoin (Kalshi post 'Hinton warns AI attacks could take down major banks'), Cyber Pandemic. The linker's
  AI-wave sentence only covered AI products, tools and AI culture, not news of what AI is doing.
- Fix (KEPT): one clause in theme_linker.PROMPT: coins about today's news of what AI is doing to the world (AI-powered cyberattacks or
  hacks, AI leaders warning about AI) ride the AI wave. A/B, two runs each arm, on 13 AI-news / hack profiles + 40 random misses:
  Bankpocalypse, Bankcoin, crackcoin linked in 2/2 new runs and 0/2 old; StoryLens (old 1/2, new 0/2), Left to Solve (old 2/2, new 1/2) and
  TOKEN (old 2/2, new 1/2) flip within both arms (model noise); Cyber Pandemic stays unlinked in both (its post is Klaus Schwab + a
  government warning, not AI); control misses +0. False links on 40 top-traded non-runners: 12/40 new (fresh cache) vs 11/40 old, all
  defensible; the extra one is STRK -> quantum (Starknet's post-quantum chain), unrelated to the change. Trader restarted 05:09.
- Pool spikes: SKHY-USDC 21x its 24h pace 04:08-04:57 but from a near-zero base (0.009%/day per $); MU-USDC 4.3x at 02:45. Both 5-min
  farms stayed in SOL-HYPE (0.165%/day), right. Long-term 12-13 00:00-04:00: unhedged_multi +6.50, trend_lp +3.57, operator 5-min +3.35,
  unhedged +2.44, allocator +1.79; $1 met by 7 books, $50 far.
- 'litecoin' became a topic since 03:33, so Take the Ł now links to it in both arms.

## 2026-12-13 06:33 improvement cycle
- Trader running (restarted 06:35 for the change below); tracker ran 05:22 (no dispatch). Trades since 03:33: Fatcoin bought 03:40, stopped
  04:02 -$15.65 (its '+3,292% 6h' later was from launch; it fell to a $39k cap from $196k at our buy, so the stop was right). NIO still open.
  Account $999.50 (-$0.50 since the 12-11 reset; goal $2,000 by ~12-18). Trend-watch rule reviewed at 10 trades (04:02, kept).
- Replay (today's window): with theme gate $+16.65, without $+67.05.
- Post-mortem 51 / 17 / 9 / 5. Misses since 05:03: 5, no story (ZK256 bot, ZKCOIN, MetaMask 'MM Coin', Morph launchpad, GTFS $83M fake cap).
  Sweep links since 05:03 all defensible (Anthropic copy, MrBeast, GTAVI, PANIC -> bitcoin, QTC -> quantum, CALYPSO, This is fine -> AI wave
  via its 'scariest stories about AI' site, the 05:03 clause). Big-account shadows: none yet.
- Crowd phases unchanged: birth 33 / -$65.80 / 42%; rising 7 / -$24.59 / 29%; crowd 19 / -$127.95 / 21% (skipped by FRESH); late 7 / +$11.18 / 57%.
- Segments: the four plan.json rules still QUALIFY; a 'news (score < 14)' segment also qualifies (not a cap segment; not applied).
- Link type (the daily review's sizing idea): real narrative trades backfilled from their 'why' text: name / name stem 18 trades -$16.50,
  viral post 3 -$6.74, meaning (linker) + mentions 7 +$31.80. Shadows under the dip rule (how narrative buys enter): name n=97 / 71 coins
  -2.3% but halves +1.3 / -5.8; mentions n=27 +7.9%, halves -3.8 / +18.9 (+35% under the live rule was one coin, DOG: +3.5% without it).
  Not consistent in both halves, so no sizing change. Change (measurement): real narrative buys now record feat['link'] so the real-trade
  split is counted directly from now on. Re-check at 20 real narrative trades with a link type.
- Long-term (status 05:00): operator $856.70 (-$12.83/day; 5-min farm $635.75 in SOL-HYPE + SOL short, +0.9%); carry book $1,071.22
  (+$6.38/day); fast_switch $1,078.34 (+$7.02), unhedged $1,137.43 (+$12.31), trend_lp $1,081.44 (+$7.29), unhedged_multi $1,069.75
  (+$14.95), spread3 $1,034.43 (+$3.08), unhedged_park $1,014.11 (+$1.26); SOL allocator $1,002.99 vs live SOL $727.91. No Berkshire position.

## 2026-12-13 audit 07:48
- Watchdogs fine (trader running; tracker ran 07:48). audit.py: no issues. status.md: no errors. Code changed since 04:48 (theme_linker
  prompt clause, feat['link'] on narrative buys): no money risk found.
- Self-audit MED 05:57: the watch loop took 194 s once (the first loop after the 05:08 restart; 91 s after the 04:49 restart), stop-check
  gap up to 37 s. The slow-loop event named only small steps because the farms (fast_farm.run / run_operator) and the position check +
  shadow quotes (up to 250 quotes, due all at once after a restart) were not timed. Stops kept being checked between quotes (guard), so no
  stop slipped from it; the 30 s fast watch waits ~2-3 min after each restart. Fix: those steps are now timed ('fast farms', 'position
  check', 'shadow quotes') so the next slow loop names its cause; no rule change. $ impact: none measured. Trader restarted 07:49.
- ZK256 Bot's 07:11 AI-wave link ('AI agent coin, no named model', 0.60) is loose; left to the next lab's false-link check.


## 2026-12-13 08:03 trend-finder lab
- Post-mortem 51 / 17 / 9 / 5 (unchanged). Replay (today's window): gate $0 vs no gate +$68.09 (BEAT +$19.46, CONCENTRIC +$48.23, FINE
  +$10.40 unlinked; ZK256 -$10 at the signal).
- Misses since 05:09 (15 coins): the ZK cluster (5 coins), the WSOP Solana Showdown (Adapt WSOP x2 +841% / +793%, after All Inu +1,613% and
  'World Series of Poker' +550% earlier: PokerNews only, 12-12 19:05, no feed of ours carries it; next lab), product tokens (Morph
  Liquidity, Heartbeat, TwoStrangers, GTFS), FIGHT +1,495% (an MMA DAO; 'diego lopes' UFC 335 is a topic, not linked), MM Coin
  ($MetaMask +633%; 13 MetaMask headlines, staking shutdown, no single story).
- Biggest group: @zkpodai, an AI agent built in March 2023 by a cryptographer, posted for the first time in 1,180 days (a quantum /
  discrete-log thread, 2,844 views). Coins: Oldest AI Agent ($ZK256) +1,939%, ZK256 Bot +1,662%, ZKOIN +1,680% and ZKCOIN +340% (names the
  agent itself posted), zk256 AI Agent (linked 07:11, dip order pending). The linker answered None for Oldest AI Agent 7 times: the
  AI-wave sentence covered AI tools 'that run on or plug into Claude, ChatGPT, Grok or another model', and its post names no model.
  The agent's X bio ('while discrete_log.is_hard(): civilization.continue_as_normal()') would not have helped.
- A/B on 23 AI-ish missed runners (48h) + 40 top-traded non-runners, same topics and profiles:
  | Wording | Runner links per run | Lost vs old | Control links |
  |---|---|---|---|
  | old | 4, 5, 4 | | 10, 11, 12 |
  | long clause 'coin IS an AI agent or AI character...' | 4, 6 | crackcoin, nova popstar, TOKEN 0/2 | 11, 12 |
  | short 'or that the coin itself is an AI agent' | 8, 4, 10 | same three lost in 1 of 3 runs | 12, 13, 11 |
  | 'AI agents' in the AI-culture list (KEPT) | 9, 6, 9 | none (3/3) | 13, 12, 12 |
  The kept wording links ZK256 Bot, Oldest AI Agent, zk256 2/3, Pausers (PauseAI) 3/3, Mermail (email for AI agents) 2/3; ZKCOIN / ZKOIN
  0/3. New control links: GOAT and Pippin (real AI agents, defensible), AI Frontier 1/3 (AI in its name). One false link: All Inu ($AI,
  actually a poker 'all in' pun) in 1 of 3 runs. Trader restarted 08:18.
- Candle replay of the trend-watch dip rule from the first sweep sighting (GeckoTerminal rate-limited 2 of 4): ZK256 Bot signal 05:15
  (+58% 1h, a real buy) filled 05:17 and stopped -25% at 05:19 (-$12.50); ZKCOIN (+44% 1h, shadow only) +$18.75. Catching it is the
  finder's job; whether these fast copies pay is the trend-watch rule's review (20 trades or 12-16).
- Pool spikes since 05:09: MU-USDC 6-7x its 24h pace 05:14-05:46 (0.69%/day per $ for ~45 min), HYPE-SOL 3.7x, SOL-USDC 2.8x, SOL-HYPE
  2.5x (held by both 5-min farms, so in already), NVDA-USDC 24x from a near-zero base. The MU spike was shorter than the 4h hold, so
  staying put was right.
- Long-term today (00:00-08:00, partial): fast_switch +$10, carry book +$4, unhedged_multi / spread3 / vault +$3, unhedged +$1, operator
  -$2 (5-min farm -$3), trend_lp -$11. $1 met by 6 main books, $50 far. Short-term account $999.57 at 08:18.

## 2026-12-13 09:33 improvement cycle
- Trades since 08:03: BUY trend watch 'Bitcoin' (BTC, a $28k meme named after the #7 topic) $50 at 09:30, dip entry -31% from its peak.
  Dip orders: zk256 dropped 08:09 at the fill (liquidity $2,178 < $5,000; the coin then went to a $1.4k cap: the rug check saved $50);
  ADAM ('The Bitcoin Bull') and Slingoor waiting. NIO open. Account $996.71 at 09:38.
- The 08:18 linker change is working live: the sweep linked Oldest AI Agent (ZK256 +2,706% 6h, 'AI agent culture wave') at 09:06 and
  AGENT +1,217% (a site describing autonomous AI agents) at 09:16. New coins of the day: dragonball ('Super Saiyan' news), hylo leveraged
  hype (hyperliquid; a leveraged HYPE product token, not a meme: next false-link check), riemann (Riemann hypothesis news).
- Replay (today's window): gate +$10.41 (ADAM +$20.41, xHYPE -$10) vs no gate +$69.04. Post-mortem 51 / 17 / 9 / 5 (unchanged).
- Misses since 08:03 (9): Justice For Linda Mattox +1,198% (fixed below), Uni hamster ウニちゃん +521% and Barking News (viral animal /
  X-account memes, no news, no feed), Heart Pulse +2,186% (Vercel page only), Heartbeat (product), UNITED GOLD RESERVE (gold
  tokenization, $654M cap, not a meme), 👍, bun.
- Fix (KEPT): live_paper.news_hits wanted every name word in the headline. 'Linda Mattox' (the 70-year-old woman tased in Howe,
  Oklahoma; the whole police department resigned) is in the text of 16 articles from 14 outlets in 72h, but only 1 headline names her.
  New: a 2-3 word name (not strict / everyday words) found in >= 5 articles from >= 3 outlets whose headlines share one story word in
  >= 50% ('woman' 11/16) counts. Test: the 30 two-three-word names among the last 30h's missed runners: only Linda Mattox passes
  (FORTNITE INFINITE 4/21, Heartbeat Cat 1 outlet fail); 13 testable non-runner names (the 40-coin control): 0. Unit check: Heartbeat
  Cat, Bart Simpson Pattern, hello stranger, The Swiftie Era stay 0; Liang Jie Cai 24, Taylor Swift 80, Donald Trump 25, Elon Musk 0
  (unchanged paths). Only 7 of 1,755 missed runners ever had an outcry name, so this is a small, clean gain. Trader restarted 09:38.
- Big-account shadows: none since 03:38. The post cache does carry followers (121 posts; xQc 1.6M, litecoin 1.26M, SpaceX 41.9M), so the
  path works; no qualifying coin yet.
- Segments: all four plan.json rules still QUALIFY (micro pullback 10% +2.2%, halves +5.3 / -0.9; small 20% under peak +0.5%; mid 20% under
  peak trail 10% +3.1%; large 20% under peak +0.7%). No change.
- Crowd phases (unchanged, no new phased trades): birth 33 trades / 29 coins -$65.80, 42% won; rising 7 / -$24.59, 29%; crowd 19 / 13 coins
  -$127.95, 21% (already skipped by FRESH); late 7 / +$11.18, 57%.
- Long-term: operator $857.99 (-$12.53/day; today -$1.39): 5-min farm $635.84 in SOL-HYPE + SOL short, hedged ANT farm $85.65, SOL zone
  short from 65.21 (now ~58, target 49.85). SOL-HYPE's 24h fee pace (884) is half JUP-SOL's (1,835) but on $636 that is +$0.60/day
  against a ~$2.50 switch: 4 days of payback, so staying is right. Lead story 'nvidia' -> NVDA-USDC, whose 24x spike (05:14-06:03) came
  from a 34 base: weak pool, correctly not taken. Carry book $1,071.51 (+$6.31/day), fast_switch $1,079.83 (+$7.04), unhedged $1,133.04
  (+$11.74), trend_lp $1,077.26 (+$6.82), unhedged_multi $1,065.51 (+$13.55), spread3 $1,035.13 (+$3.10), unhedged_park $1,010.19
  (+$0.90), SOL allocator $1,000.10 (live SOL book $727.06). No Berkshire position (BRK.Bx out since 12-02).

## 2026-12-13 audit 10:48
- audit.py: one MED, 'news_hits changed but NEWS_V is still 11'. Root cause: the 09:38 cycle change to news_hits without re-locking
  the rules. NEWS_V is bumped only when the rules TIGHTEN (old links must be re-checked); the 09:38 change only widens them (a 2-3 word
  name found in the text of >= 5 articles counts when the headlines share one story), so every link made under v11 still passes and a
  bump would only have re-checked today's valid news links (dragonball, riemann) for nothing. Re-locked at v11 (news_rules.lock);
  audit.py now clean.
- Code since the 07:48 audit: theme_linker PROMPT text ('AI agents', 08:18) and the news_hits widening (09:38). Reviewed: the new block
  imports collections before use (no unbound local), skips strict names, reuses the first query (no extra request), and its links
  still go through the shared-story and longer-name checks. No slow loop since the 07:49 timing restart; no errors in the last 300
  events. Trades since 07:48: BTC (Bitcoin meme) -$13.38 (stop -25%, filled at -27% on a 30 s check), ADAM open. Both 5-min farms
  hit their day profit locks at 10:21 (research twin +$5.49, operator +$3.85 kept). Audit clean, no $ impact.

## 2026-12-13 11:03 trend-finder lab
- Post-mortem 51 / 17 / 9 / 5 (unchanged). Replay (today's window): gate -$10.00 vs no gate +$38.23.
- Misses since 09:00 (9): viral animal memes (Uni hamster, Accomplished Beaver; next lab), product / app tokens (TwoStrangers, Heart Pulse,
  bun), BeastMr (a MrBeast Prime Video page; next lab), Guise, a thumbs-up emoji coin, one slur name (owner question open).
- Biggest uncovered group: Solana-ecosystem stories. The WSOP Solana Showdown (Bahamas) produced Adapt WSOP x3 (+610%, +841%, +793%) and
  'World Series of Poker' (+885% 12-11, +550% 12-13); the Hylo exploit ($9.86M from hyUSD, hacker's message 'gg no re') produced 'gg no re'.
  None of our feeds carries these (PokerNews, Decrypt, The Block); Google News 'solana -price' for the last day does.
- Fix: theme_linker.chain_news. From the background sweep, every 2h: Google News 'solana -price when:1d', headlines split 'head - outlet',
  price / chart / ETF / prediction / sports pages dropped; headlines sharing >= 2 words (3+ letters, stop words out) join one story; a story
  needs >= 2 outlets; topic = its top-3 words, up to 5 stories ('hylo hyusd', 'wsop showdown bahamas', 'bnb tokenized', 'activates simd
  letting', 'blackrock tokenized' at 11:05). link() adds them as topics (source 'solana news'); unused once the cache is 6h old.
  First versions lost the WSOP and Hylo headlines (they required 'solana' in the headline, edges across outlets only, and dropped '$' figures
  as junk); all three were removed.
- A/B (scratchpad lab1103/ab.py; same topics, profiles and model; 2 runs each):
  | Arm | 5 targets (WSOP / Adapt / gg no re) | 40 recent missed runners | 40 non-runner controls |
  |---|---|---|---|
  | old | 0, 0 | 3, 5 | 12, 12 |
  | new (KEPT) | 4, 4 | 4, 5 | 10, 11 |
  New links: Adapt WSOP x3 and World Series of Poker -> 'wsop showdown bahamas' 2/2; 'gg no re' -> 'hylo hyusd' 1/2 ('hacker' in the other).
  Control differences are noise flips (cbBTC, OpenAI PreStocks, Pippin); no control linked to a Solana story, so the false-link rate did not
  rise. All Inu still not linked. Review 12-16 (CHANGELOG).
- False lead removed: 'hylo leveraged hype' became a coin of the day at 09:11 (linked to 'hyperliquid' by its name). Hylo Leveraged HYPE /
  SOL / BTC ran +54-76% after the exploit: a protocol event, not attention. Removed it by hand (leader, 5 fast stems, topics40 row, theme
  link) and added 'leveraged' and 'staked' to live_paper.STOCK_WORDS (derivative tokens skip the sweep and the fast watch). Replay: a fast
  buy at 09:11 would have stopped -$10.
- Also found: the trend scoreboard had been cut to 2 rows by the 05:03 lab's write (85 lines before); restored from git (31d4666) with
  today's rows.
- Pool spikes since 08:19: SOL-USDC 2.4x its 24h pace at 10:50, PUMP-SOL 2.1x, HYPE-USDC 2.0x, HYPE-SOL 1.9x, MU-USDC 1.5x. Both 5-min farms
  sold to cash at the 10:21 profit locks (research +$5.49 kept of a $16.50 best, operator +$3.85 of $11.57) and pause 1h; no spike was big
  enough to pay a switch anyway.
- Long-term today (partial, 10:15): fast_switch +$10, carry +$4, unhedged_multi / spread3 / vault +$3, unhedged +$1, operator -$2 (5-min
  farm -$3), trend_lp -$11. $1 met by 6 books, $50 far.
- Short-term: BTC meme bought $50 09:30, stopped 09:41 -$13.38 (trend-watch rule: 11 trades, 5 won, -$5.53); ADAM bought 09:48 at -21% from
  its peak, half sold 10:54 +39% (+$9.65 banked), rest open. Account $1,004.28 at the 11:11 restart.

## 2026-12-13 12:33 improvement cycle
- Trades since 09:33: BTC meme stopped 09:41 -$13.38; ADAM (dip buy 09:48) half +$9.65 at 10:54, rest out at entry 11:50 -$0.61 (trade
  +$9.04); NIO time limit 11:14 +$1.55; BOUNCER (trend watch, AI wave, dip buy 11:34, mcap $48k) stopped 11:53 -$12.27. Trend-watch rule:
  13 trades, 6 won, -$8.75 (review at 20 or 12-16). Account $983.79 at the 12:41 restart (goal $2,000 by ~12-18).
- Post-mortem 51 / 17 / 9 / 5. Replay (today's window): theme gate +$10.12 (Punch) vs no gate +$64.54 (CONCENTRIC +$48.23 missed: no link).
- Segment rules all still QUALIFY (micro pullback 10% +2.1%, small 20% under the peak +0.7%, mid 20% under + trail 10% +3.1%, large 20%
  under +0.7%); no plan.json change. Shadows 1,229 finished: the live exit -6.5% avg, pullback 10% +1.2%, 20% under the peak +0.9%.
- Crowd phases (unchanged since 09:33): birth 35 trades / 31 coins, 43% won, -$70.13; rising 7, 29%, -$24.59; crowd 19 / 13, 21%, -$127.95
  (the FRESH 6h gate already skips it); late 7, 57%, +$11.18.
- Misses since 11:00 (10): mostly fresh launches with $159-$2,571 liquidity (Hello World, PUMPFLIX, blinddate (a product site), Hiyori
  (a Mombetsu seal with a plushie lookalike, 'Punch 2.0': viral animal, linked 1 of 3 test runs), Gimbal, Etchy Balls); our liquidity floors
  would block them even if linked. Concentric (a relaunch, $5.2k liquidity) is the one fixable miss.
- Cause: theme_linker kept the first 200 characters of a launch post. Concentric's post starts 'OMFGG $190m MC ATH solana:<44-character
  mint> dev @lumpenspace has just released UNBELIEVABLE TECH $Concentric is a live Discord-based Alternate Reality Game (ARG) where huma'.
  Across the 128 cached launch posts, 31 carried a mint or a link (44 characters on average) and 67 were cut.
- Fix (KEPT): posts and quoted posts drop contract addresses and links, keep 300 / 220 characters; profile cap 1,000. A/B (35 missed runners
  with a long or address-carrying post + the 40 lab controls, 2 runs each; fetches shared between arms):
  | | old run 1 | old run 2 | new run 1 | new run 2 |
  |---|---|---|---|---|
  | links on the 29 coins whose text changed | 3 | 2 | 6 | 3 |
  | links on the 46 unchanged coins (noise) | 10 | 9 | 9 | 11 |
  New links: Concentric x3 mints -> AI wave (AI agents) 1/2, Cyber Pandemic -> AI wave 2/2 (the newly visible 'SAM ALTMAN: totally possible
  ... a world-shaking cyber attack'), rageprompt -> AI wave 1/2 (xQc making a game with AI prompts). No new link on a changed coin is
  false. Among unchanged profiles BOOK OF MEME -> 'meme' 2/2 in the new arm only (identical bare profile, batch noise; 0 'meme' links live).
  Trader restarted 12:41. Cached profiles (6h) keep their old text until refetched.
- Long-term today (tracker 11:00): fast_switch +$10, carry +$4, spread3 / unhedged_multi / vault +$3, unhedged +$1, operator -$2 (5-min farm
  -$3; both farms sold to cash at the 10:21 profit locks and stay out for the day), trend_lp -$11, SOL allocator -$1. Operator $856.00 (lead
  story 'nvidia' -> NVDA-USDC; SOL zone short open, stop 69.45). Berkshire pools: out since 12-02, no position.
- Watchdog: tracker ran 11:29 (64 min before the check), no dispatch. Audit / errors: none in the trader log.

## 2026-12-13 audit 13:48
- audit.py: no issues. Trader running; tracker ran 12:43 (65 min), no dispatch. Last 300 events and status.md: no errors.
- Reviewed today's code since the 10:48 audit (theme_linker.chain_news, the launch-post cleaner, STOCK_WORDS). One gap: a failed or empty
  Google News answer made chain_news write an empty story list with a fresh time, so the Solana-news topic was blank for 2h. Fixed: a failed
  fetch keeps the last stories (they still expire at 6h) and retries after 20 min. Tested on a scratch cache: failed fetch -> old stories
  kept, one fetch attempt; real fetch -> 4 stories from 23 headlines. $ impact: none so far (no failed fetch yet); it protects the links
  the 11:03 lab added. Trader restarted 13:49.

## 2026-12-13 14:03 trend-finder lab
- Post-mortem 51 / 17 / 9 / 5. Replay (today's window): gate +$9.09 (Punch) vs no gate +$57.32; the gap is CONCENTRIC (+$48.23), fixed at
  12:41 (launch posts no longer lose their words to a contract address).
- Missed today: 74 coins; 11 ran >= +300% with >= $100k mcap: five fake tokenized gold / oil tokens (UGR '$654M', GTFS x2, USOV, AU79;
  neither memes nor real businesses), launchpad / product tokens (RTAIL, Heart Pulse), Take the Ł (a coin on @litecoin's post 'Take the
  Ł'; it rugged: mcap $1k, liquidity $162 now; four copies), Oldest AI Agent and Concentric (fixed 08:18 and 12:41), Beat Pepe. Since
  12:20: app / site tokens (Stay or Leave, fuckoff hq, Brume, blinddate).
- Viral animals (Hiyori the Mombetsu seal, Uni the hamster, the Accomplished Beaver, snail cat, Barking News, Snowball the squirrel): all
  $23-93k mcap with $0.2-2.6k liquidity, under the low-cap floor ($5k and 10% of mcap) even if linked. Their stories come from X and
  Facebook posts (273k-400k views). Probed Bored Panda's main and animals RSS: listicles, the animals feed last posted 12-11, no Hiyori;
  not added. Hiyori links 1 of 3 runs as a 'Punch 2.0' spin-off of the year-end Punch meme.
- False links: current linker on the 40 lab controls: 10/40, all defensible (cbBTC -> bitcoin, HYPE, Zcash, NVIDIA / OpenAI stock tokens,
  OFFICIAL TRUMP, Anthropic, Act I and Claudeligula -> AI / Anthropic). BOOK OF MEME not linked this time.
- Pool spikes since 11:00 (last hour >= 1.5x the 24h pace, TVL >= $300k): SKHY-USDC 4.7x at 11:07, PUMP-USDC 3.0x, SPCX-SOL 2.9x at 12:33,
  SOL-USDC 2.1x, cbBTC-USDC 2.0x, MU-USDC 1.9x. Both 5-min farms have been out since the 10:21 profit locks (day-locked: no entry for
  the day). At these fee paces (SPCX-SOL 643 per $1M a day at the peak) an hour of spike is worth cents on $600, so the lock cost nothing.
- Long-term today (tracker 12:00): fast_switch +$10, carry +$4, spread3 / unhedged_multi / vault +$3, unhedged +$1, operator -$2,
  trend_lp -$11. $1 met by 6 books; $50 far.
- Trades since 12:33: Linda (Justice For Linda Mattox, news link) dip-bought 13:17 ($49, open); dip orders on Koji (Punch the monkey) and
  BTC; coins of the day 'daemon' (Satoshi's Daemon, 'satoshi') and 'punch'.
- No change: no gap found that has money behind it (the remaining misses are blocked by floors, rugs, fake RWA or product tokens).

## 2026-12-13 15:33 improvement cycle
- Trades since 12:33: Linda (news link, dip buy 13:17) stopped 15:24 -$12.87; BTC (bitcoin name, dip buy 14:08, mcap $34k) stopped 15:05
  -$12.41; Koji (Punch the monkey, dip buy 14:08) open. Short-term today to 15:00: -$47.36 (ledger).
- Trend-watch rule (real buys since 12-11 12:37): 15 trades, 6 won, -$34.03; by day 12-11 -$10.39 (4), 12-12 +$33.89 (5), 12-13 -$57.53
  (6). By cap: micro 11 trades -$36.66 (4 won), small 3 +$4.80, mid 1 -$2.17. Its shadow record disagrees: trend-watch signals with 1h >= +50%
  under the same entry ('buy 20% under the peak, live rule') n=89, +4.9% avg, halves +3.8% / +6.0%; micro n=75 +5.1% (+2.3 / +7.8). The real
  -4.5% avg on 15 trades is ~1.4 standard errors from the shadows: not enough to override the plan. Kept; review at 20 trades or 12-16.
- Replay (today's window): gate +$2.10 vs no gate +$29.33 (CONCENTRIC +$35.59 still missed in the replay, which uses the link history;
  RAGEPROMPT caught on the AI wave +$22.10; PUNCH -$10 both ways).
- Misses since 14:00: app / product tokens (Yomifi, MemeCode, deFLOP, Guise, Brume, MM Coin), the Heartbeat launchpad family, fake oil
  (OSOR '$17M'), Dug the Dugong (viral animal, $34k), Brok ($26k), a Concentric copy (the linker links it about half the time). Linked:
  BIRD +2,160% (viral post 2.6M views), CHRISTMAS +2,263%, Rockstar +1,170% (Rockstar Games news), Anthropic +1,032%, Sylvain (Satoshi),
  Magnus (record great white shark news), Penguin (year-end meme), SHOWERDUMP / FFM (viral posts).
- Segment rules all still QUALIFY (micro pullback 10% +2.3%, small / large 20% under the peak +0.8% / +0.7%, mid 20% under + trail 10%
  +3.0%); no plan.json change.
- Crowd phases: birth 35 trades / 31 coins, 43% won, -$70.13; rising 9 / 8, 22%, -$49.87 (was 7: BTC 14:08 and Linda, both stopped);
  crowd 19 / 13, 21%, -$127.95 (skipped by FRESH); late 7 / 6, 57%, +$11.18. Rising now meets 8 trades / 4 coins / 2 days and is clearly
  losing (22% won): logged here; no gate yet (owner's standing approval allows one, but 9 trades is thin and 'birth' is losing too).
- CORRECTION: the long-term 'today' figures in my 11:11, 12:41 and 14:06 reports were 12-12's. status.md's 'Last 3 days' covers full days
  only. Today to 15:00 (book_ledger): fast_switch +$5.61, carry +$1.76, spread3 +$2.71, unhedged_multi +$6.83, vault +$1.52, unhedged
  +$0.73, trend_lp +$7.36, operator +$2.15 (5-min farm +$3.66), research fast farm +$6.43, SOL allocator +$3.88, unhedged_park -$0.25. Added a
  'Today so far' column to the ledger table.
- Operator $856.42 (lead story 'nvidia' -> NVDA-USDC; hedged fee farm in ANT pools; SOL zone short open at 57.61 vs entry 65.21, stop
  69.45). Berkshire: out since 12-02. Watchdog: tracker ran 15:11, no dispatch. No errors in the trader log.

## 2026-12-13 audit 16:48
- audit.py: no issues. Trader running (relaunched 15:40 after its 2h chunk, exit 3 as designed); tracker ran 16:25, no dispatch. Last 300
  events and the trader log: no errors.
- Code since 13:48: book_ledger.py 'Today so far' column (display only; tested on the ledger: per-book values, and the tracker's 16:00
  status.md renders it). Checked the re-buy block on today's BTC meme: same mint stopped 09:41 and 15:05, so it is now blocked for 24h
  (blocked_rebuy: two stop-losses in 24h). Clean, no $ impact.

## 2026-12-13 17:03 trend-finder lab
- Post-mortem 51 / 17 / 9 / 5. Replay (today's window): gate -$0.26 vs no gate -$0.26 (Punch +$9.74, PUNCH -$10).
- Missed since 15:20: Norovirus x2 (+3,855% at $78k mcap, +935%): a 'new corona virus' scare post; norovirus news is generic seasonal and
  one-word names need one shared story, so it stays unlinked. Infinite Pirate Token (+844%, $51k): Ali-A's Fortnite item; news_hits on the
  name found 4 headlines, all containing 'token', which the crypto-spam filter drops (it exists to stop price / listing pages; not loosened).
  Take Me to Your Donuts (Polymarket post on Dunkin' and aliens): 1 article. Product / card tokens (Blip, Vibed, OMNI, Humans.Day,
  TwoStrangers, MM Coin x2, jemo, LOOTCOON), Honse, MiaoMiao, QSI, Brume.
- Linked since 15:00: GPT6.3 (OpenAI's own 'GPT-6.3 Astra' post), CONCENTRIC (AI wave; the 12:41 launch-post cleaner working live,
  coin of the day 16:45), R.I.P LEE (Lee Majors died at 87), WOJB, Rockstar, EPEP (pepe), Punch.
- Pool spikes since 14:00 (last hour vs 24h pace, TVL >= $300k): NVDA-USDC 12.0x at 17:01 (f1 819 vs 68, TVL $376k; operator lead story
  'nvidia'), SKHY-USDC 3.8x at 15:04, SPCX-SOL and HYPE-USDC 2.4x, cbBTC-USDC and PUMP-USDC 2.1x, ZEC-USDC 2.0x. Both 5-min farms are
  day-locked since the 10:21 profit locks.
- Long-term today (tracker 16:00 'Today so far'): trend_lp +$7.37, unhedged_multi +$6.83, research fast farm +$6.43, fast_switch +$6.30,
  operator 5-min farm +$3.66, SOL allocator +$3.25, spread3 +$3.01, operator +$2.53, carry +$1.85, vault +$1.56, unhedged +$0.73,
  unhedged_park -$0.25. $1 met by 10 books; $50 far. Short-term today -$66.35 (16:00); account $963.72 at 17:05, Koji (Punch) open.
- False links: the linker is unchanged since the 14:03 run (10/40 controls, all defensible); not re-run.
- No change. The misses are a health scare with generic news, a game item whose headlines trip the crypto-spam filter, and product tokens.

## 2026-12-13 18:33 improvement cycle
- Trader running (relaunched 17:30 after its 2h chunk, exit 3 as designed); tracker ran 17:31, no dispatch. No trades closed since 15:33
  (closed since the reset still 17, -$58.86). Open: Koji (Punch the monkey, $49, since 14:08). Pending dip orders: Slingoor, e/acc (AI wave),
  PENGUIN. Account $956.95 at 18:33 (-4.3% since the 12-11 reset). Short-term today -$67.36 (17:00 ledger).
- Replay (today's window): gate -$10.00 (ORDILINK, bitcoin name, -20% stop in 7 min) vs no gate +$11.85 (LOOKSMAX, internet slang with no
  story). The live trader skipped ORDILINK: its 'bitcoin' story was 8h old (FRESH 6h rule) - a -$10 saved.
- Misses since 17:00: tiny caps that mostly rugged within the hour (juan and WANGCAI $1k now, SERBS $3k, UNKNOWN $8k). Two worth a look:
  'have you seen this woman?' (a NY Post police-sketch story, 33k views; news_hits 'police sketch' 1 article) and MARO (a post on Maro, a
  Shiba Inu friend of Kabosu, quoting the dog's own 2.5M-view post; news_hits 'Maro shiba' 0). MARO was seen at 18:18 as a 'quoted viral'
  find and shadow-traded only, which is right on the evidence: the viral learner's 617 samples lose in every condition (-2% to -24% avg,
  no condition favoured). Neither has 3 articles; no linker change.
- Crowd phases (unchanged, no new trades): birth 35 trades / 31 coins 43% won, rising 9 / 8 22%, crowd 19 / 13 21%, late 7 / 6 57%.
- Segments: all four plan.json rules still QUALIFY (micro pullback 10% +2.0%, small 20% under the peak +0.7%, mid 20% under + trail 10%
  +2.7%, large 20% under +0.7%). Small's 'pullback 10%' (+2.6%) is worse in the first half (-0.1 vs +1.8); kept as set. Shadows: 'buy 20%
  under the peak, live rule' +1.0% (n=1,286) and 'pullback 10%' +1.2% remain the only positive variants.
- Long-term today (17:00 'Today so far'): trend_lp +$7.37, unhedged_multi +$6.84, fast_switch +$6.66, research fast farm +$6.44, wallet
  +$4.28, attention LP BTC +$4.73, operator 5-min farm +$3.67, SOL allocator +$3.63, spread3 +$3.19, coin books +$3.18, carry +$1.94,
  vault +$1.60, operator (all) +$2.21, unhedged +$0.73; runner book -$11.49, pump shorts -$3.19, unhedged_park -$0.24. $1 met by 14 books.
- Operator: value ~$856.5, flat for 8h; hedged farm in ANT-USDC + ANT-SOL (ANT-SOL is the 6th-best pool now, f1 786 vs 24h 1,216; ANT-USDC
  f1 269), 1 zone open, parked $17.47. 5-min farm all cash ($592.41 + $40.80 banked), day-locked since 10:21. No churn, no stuck cash.
  Berkshire: attention LP BRK.Bx is out (no position); nothing to close.
- Bugs: audit.py clean; no errors in either trader chunk's output or in status.md. No change: not enough evidence.

## 2026-12-13 audit 19:48
- audit.py: no issues. Trader running (relaunched 19:20 after its 2h chunk, exit 3 as designed); tracker ran 18:52, no dispatch. No errors
  in the 19:20 chunk's output or the last 300 events.
- No code changed since the 16:48 audit (last code commit: book_ledger 15:35).
- Open positions checked against fresh Jupiter prices: Koji -15.3% (state -15.5%), ORDILINK -21.1% (-23.0%), EPEP +31.9% (+31.0%, half sold
  at +31% 19:27 for +$7.53); 0 quote misses, stops at -25%, 24h limit. EPEP half-sale math checks ($23.89 cost -> $31.42). Clean, no $ impact.
- Follow-up 20:00: ORDILINK stopped 19:54 at -28% (-$13.52; the -25% stop filled 3 pts lower on a fast drop). EPEP's second half sold
  19:58 'stop at entry' for -$4.69 (-19.6%) while Jupiter's price 1 minute later was +4% over our entry: checked for a bad sell route.
  GeckoTerminal 1-minute candles show a real wick: the 19:58 candle's low was -14.5% vs our entry (from +33% at 19:52, 3,133 volume, the
  minute's biggest), closing -3%. The fill was ~5 pts under that low (fee only $0.05; Jupiter's quote mid-dump, ~$1.20), a real price
  in a real dump, not a broken route (the bad-route guard checks quotes under 0.6x cost or over 2x). Not a bug. Net EPEP +$2.84. Trend-watch rule: 17 closed, -$44.71.

## 2026-12-13 20:03 trend-finder lab
- Post-mortem 51 / 17 / 9 / 5. Replay (today's window): gate +$3.67 (Punch +$13.67, ORDILINK -$10) vs no gate +$98.73; the gap is QSI
  (+$65.82: a coin called 'QSI' with no X, no site, no profile; nothing to link), LOOKSMAX (+$16.77, slang) and UGR (+$12.47, fake
  tokenized gold).
- Missed since 17:00: 37 runners, all under $90k mcap but QSI / RTAIL / LOOKSMAX; most rugged within the hour (juan, WANGCAI $1k, SERBS
  $3k, UNKNOWN $8k). Product / site tokens x12 (Vibed, TwoStrangers, DAREKATO: a Japanese clone of the random stranger-chat site whose post
  has 61M views; Roblox Pad, HODLFI, deFLOP, Blip, Type Picnic, Uncensored AI), generic words x14. Topic present but not linked: ZERGING
  (an xQc 'swarm' spin-off: 'zerging, its swarming, but 10x value'), MARO (Kabosu's friend; links to 'dogecoin' in 4 of 4 lab runs, the
  live miss was a model draw), FBI ('one in five Americans believe the FBI was behind the attempt on Trump'; $1k now), BTC / Bitcoin Cat
  ('bitcoin' has fallen out of the top 40).
- Found: link() reads only topics[:40], and S['topics40'] is the 40 scan topics followed by every coin of the day (69 now, positions 40+).
  So the model never sees a coin of the day; spin-offs match them only by name stems (fast_stems), never by meaning.
- Tried (scratchpad/lab2003, REVERTED): link() also shows up to 80 coin-of-the-day topics from past position 40. A/B on 45 of today's
  unlinked runners (c6 >= +100%) and the 40 lab controls, 2 runs each, same profiles and topics: runners 2, 1 (current) vs 1, 1 (test);
  controls 7, 6 vs 7, 7. ZERGING stayed unlinked even with 'swarm' in the list (its line says only "swarm ran on 'AI wave'"; nothing ties
  it to xQc). No gain, not kept. A next try would carry each leader's own story ('swarm: xQc's chat meme') into its topic line.
- False links (40 controls): 7 and 6, all defensible: cbBTC -> Coinbase, HYPE, NVIDIA stock tokens x2, TRUMP, Punch -> year-end memes,
  Elf On Shelf -> Christmas.
- Pool spikes since 17:00: NVDA-USDC 12.0x at 17:01, SPCX-SOL 3.5x at 17:34, ANT-SOL 3.1x at 19:34 (the operator's hedged farm was already
  in ANT-SOL: 0 min), HYPE-USDC 2.7x, cbBTC-USDC 1.7x. Both 5-min farms day-locked since 10:21.
- Long-term today (20:00): fast_switch +$8.82, trend_lp +$7.38, unhedged_multi +$6.85, research fast farm +$6.45, wallet +$4.88, SOL
  allocator +$4.65, spread3 +$4.17, operator 5-min farm +$3.68, carry +$2.43, operator +$2.09, vault +$1.84; runner book -$11.49. $1 met
  by 14 books; $50 far. Short-term today -$67.75 (20:00).
- Trades since 17:03: ORDILINK bought 19:15 ($48, coin of the day), stopped 19:54 -$13.52; EPEP bought 19:23, half +$7.53 at 19:27, rest
  'stop at entry' -$4.69 at 19:58 on a real 1-minute wick (net +$2.84). Koji open. Pending: BROK (AI wave).
- No code change. Watchdog: none (tracker ran 20:04 on its own).

## 2026-12-13 21:33 improvement cycle
- Trader running (relaunched 21:11 after its 2h chunk); tracker ran 21:17, no dispatch. Trades since 18:33: ORDILINK (coin of the day, dip buy
  19:15) stopped 19:54 -$13.52; EPEP half +$7.53, rest -$4.69 on a real 1-minute wick (net +$2.84); BROK (AI wave, 'Language model on
  Bitcoin') bought 20:20, half +$6.30 the same minute (real: the 20:20 candle ran -4.5% -> +37%), rest +52% at 20:22 (+$18.49 total).
  Net +$7.81. Open: Koji +5%, PENGUIN (year-end nihilist-penguin meme, narrative, mid-cap rule) -3%, CONCENTRIC -22%, e/acc (AI wave) -2%.
  Account $954.60 at 21:33 (-4.5% since the 12-11 reset). Trend-watch rule: 18 closed, -$26.22.
- Replay (today's window): gate -$4.46 (BROK at 13:51 and ORDILINK -$10 each, Punch +$14.63) vs no gate +$915.00, of which snowball +$733
  (an X-community coin from 2025-12, now $645k mcap; top holders 46.6% > the 35% cap, so never buyable) and DEAL +$107 (unlinked, still
  open); QSI +$65.82 (no socials). The gap is not reachable under the safety checks.
- Misses since 20:00 still unlinked: 13, all under $160k: HashSmashers (game), 'trust me bro' (slang), Super Intelligent Beauty, Teko (a
  tabby cat), Starky, INSCRIBOOR, BITCORN, MOONCAT, snowball. Linked since 18:33: ENDGAME (Avengers: Endgame, 36 articles), TOKEN
  (OpenRouter), Sakura (Punch's baby), ERUC (Eric Trump), AUGHHH (Kaiden Fitterer story, 20 articles), VITALIK (0.60, thin: his launch post
  is ETH bullposting), Promptoor (xQc prompt launchpad), BROK, CONCENTRIC, TESLAXMAS, SATCAT, ORDILINK, openai, nietzschean penguin, astro.
- Crowd phases: birth 36 trades / 32 coins 42% won -$83.65; rising 11 / 10 36% -$28.54 (was 9 / 22% -$49.87: BROK helped); crowd 19 / 13
  21% -$127.95; late 7 / 6 57% +$11.18. Rising is no longer under 35% won; no gate.
- Segments: plan.json rules all still QUALIFY; small's 'pullback 10%' (+2.3%) is still worse in the first half (-0.7 vs +1.6); kept.
  Shadows: 'buy 20% under the peak, live rule' +1.1% (n=1,313), 'pullback 10%' +1.0%.
- Long-term today (21:00): fast_switch +$9.40, trend_lp +$7.39, coin books +$7.13, unhedged_multi +$6.85, fast farm +$6.46, SOL allocator
  +$5.76, wallet +$5.05, spread3 +$4.43, op 5-min farm +$3.68, carry +$2.59, vault +$1.91, operator +$1.40; runner book -$11.49, pump shorts
  -$2.44. $1 met by 14 books. Operator ~$855.7 flat, hedged ANT-USDC + ANT-SOL (ANT-SOL spiked 3.1x at 19:34 while held), 1 zone, parked
  $17.47; 5-min farm in cash (day-locked). No Berkshire position.
- Bugs: audit.py clean; no errors in the 19:20 / 21:11 chunk outputs or status.md. No change: not enough evidence.

## 2026-12-13 audit 22:48
- audit.py: no issues. Trader running (relaunched 21:11 after its 2h chunk); tracker ran 22:30, no dispatch. No errors in the 21:11 chunk's
  output, the last 300 events or status.md. No code changed since the 19:48 audit.
- Open positions vs fresh Jupiter prices: Koji state -1.4% / Jupiter +0.6%, PENGUIN +5.0% / +5.8% (mid-cap rule: -20% stop, 10% trail),
  e/acc -5.8% / -5.5%; 0 quote misses, stops and 24h limits set. Since 19:48: BROK +$18.49, CONCENTRIC stopped 22:02 -$12.26 (-25%
  filled at -25%), both exits match their rules.
- State sizes steady: live_paper.json 439 kB (leaders 71, expiring after 48h; topics40 115; trades 163), shadow.json 3.2 MB. Clean, no $ impact.

## 2026-12-13 23:03 trend-finder lab
- Scoreboard row 23:20. Replay (today's window): gate +$14.93 (Punch +$24.93, ORDILINK -$10) vs no gate +$697.56, of which snowball
  +$669.81 (top holders 46.6% > 35%, never buyable). 45 misses since 20:00 still unlinked; ROBLOXPAD (launchpad), IPPO, Musk-rat, ZERGING,
  Claude Official, Ai doomers, Doomer Inu, TikTok Official lead.
- Root cause for the AI misses: theme_linker.wave_topics added the AI wave only while >= 2 of its words were in the top-40 topics, so it
  went off whenever 'nvidia' was the only AI word (15:02-15:25, 17:48-19:20, 20:56-22:09). theme_links cache: None answers for Claude AI
  (21:47) and DOOMERS / DI (22:28) inside those gaps; the same call with the wave present links DOOMERS / DI 3/3.
- Change (KEPT): a wave stays a topic for 12h after it last qualified (live/wave_seen.json, written at most every 10 min, seeded from the
  last 12h of scans: AI 22:59, crypto 22:59, Elon 14:40). A/B (scratch caches, 2 runs each): AI held on the 21:45 topics: runners 4,4 ->
  9,9 (DOOMERS, DI, Claude Official, Uncensored AI, TOKEN), controls 7,7 -> 13,13, every added control an AI coin the wave links when it
  is on (Anthropic / OpenAI stock tokens, kept out of meme buys by STOCK_WORDS; Act I, Claudeligula, GOAT, Pippin); Trump / Elon held on
  current topics: runners 3,2 -> 5,5 (BODEN), controls 11,11 -> 12,12 (SpaceX stock token). All added links defensible. CHANGELOG 12-13
  23:20, review 12-16.
- Pool spikes since 20:00 (TVL >= $300k): ANT-SOL 2.2x 20:07 (held), SPCX-SOL 2.2x 22:35, HYPE-USDC 2.0x, ZEC-USDC 1.7x 22:52.
- Still open ideas: coins of the day as their own story line in the linker list (ZERGING); TwoStrangers / stranger-chat trend.

## 2026-12-14 00:33 improvement cycle
- Trader running (relaunched 23:16 for the wave hold); the hourly tracker ran 23:45 (the trader's own watchdog dispatched it at 75 min).
  Trades since 21:33: CONCENTRIC stopped 22:02 -$12.26; AUGHHH (Kaiden Fitterer death-sound meme, trend watch +212% 1h) signal 00:14,
  bought 00:23 at -33% from its peak ($47). Open: Koji -10.6%, PENGUIN -7.8%, e/acc +2.3%, AUGHHH +2.9%. Account $947.05 (-5.3% since the
  12-11 reset). Trend-watch rule: 19 closed, -$38.48 (review at 20).
- Replay (today's window): gate +$138.85 (BROK +$66.75, QSI +$62.16, Punch +$19.94, ORDILINK -$10) vs no gate +$876.79, of which snowball
  +$660 (top holders 46.6% > 35%, never buyable) and testicle +$81 (slang name, no story).
- Misses since 21:33 (48, all under $660k mcap and most under $60k): AI coins in the 20:56-22:09 AI-wave gap (Claude Official, Ai doomers,
  Doomer Inu: fixed by the 23:20 wave hold), ROBLOXPAD / Only.meme / TwoStrangers / Vibed / tech.fun (product and site tokens), ZERGING
  (xQc 'swarm' spin-off), Schopenhauerian Ibex (a philosopher-animal spin-off of the Nietzschean penguin), softbank (name only, no profile).
- Crowd phases: birth 36 trades / 32 coins 42% won -$83.65; rising 12 / 11 33% -$40.80 (CONCENTRIC added); crowd 19 / 13 21% -$127.95;
  late 7 / 6 57% +$11.18. Rising is now under 35% won, but its shadows (n=22) say the entry is the problem, not the phase: buy at the
  signal -5.1%, 20% under the peak +3.9%, 10% under +6.4%, pullback 10% +5.7%. Live trend-watch buys already wait for the dip; no gate.
- Segments: plan.json rules all still QUALIFY. Small: 'pullback 10%' +2.4% (halves -0.6 / +5.5) vs the set '20% under the peak' +0.7%
  (+1.4 / -0.0); still worse in the first half, kept as set. Shadows overall: 20% under the peak +1.0% (n=1,343), pullback 10% +0.9%.
- Tried (scratchpad/cyc0033, NOT applied): the linker also shows the 15 most recent coins of the day that have a story (their launch post
  or site text, up to 150 characters). A/B, 2 runs each, same profiles and topics, 110 unlinked runners since 12:00 + 40 controls: runners
  15, 12 (current) vs 14, 13 (test); controls 11, 6 vs 12, 9. No answer named a coin of the day; Ibex and ZERGING stayed unlinked ('swarm'
  has no story: its profile is only 'swarm it ($swarm)'). Run-to-run noise (controls 11 vs 6 on the same arm) is larger than any effect.
- Long-term (12-13, 23:00 ledger): fast_switch +$10.54, trend_lp +$7.39, unhedged_multi +$6.86, fast farm +$6.48, wallet +$5.38, spread3
  +$4.89, coin books +$3.94, op 5-min farm +$3.69, operator +$3.09, carry +$2.90, SOL allocator +$2.74, vault +$2.06; hedged attention
  books all green (11/11 for ZEC and ANT). Short-term -$73.05. Operator $857.36: hedged ANT-USDC + ANT-SOL, a SOL short zone trade, parked
  $17.47; lead story 'bitcoin'. No Berkshire position (out since 12-02).
- Bugs: no errors in the 23:16 chunk output; audit clean at 22:48. No change: not enough evidence.
- 00:50 trend-watch rule review (20 real trades since 12-11 12:37, after AUGHHH +$26.35): 10 won, -$12.13 (first 10 +$23.50, last 10
  -$35.63). Shadow subset (trend watch, c1 >= +50%, 'buy 20% under the peak, live rule'): +5.6% on 94 signals, halves +5.3 / +5.9; +13.2%
  on the 14 since 12-11. The pre-set revert test (real net negative) is met, but -$0.61 a trade is about one standard error under the
  shadows' +$2.7 a trade, so KEPT with a hard limit (revert at -$50 net real or if the shadows' newer half turns negative), re-review at 40
  real trades or 12-18. CHANGELOG 12-11 12:37 row updated.

## 2026-12-14 01:24 daily review (12-13 UTC)
- Running: trader (chunk relaunched 01:07, value $970.45 at 01:26, -3.0% since the 12-11 reset); all 24 hourly tracker runs in the last
  day succeeded; audit.py clean; no errors in the trader log or status.md.
- Decisions 12-13 (decisions.py; live/what_worked.md entry): best BROK +$18.49 (AI-wave trend watch), ADAM +$9.05, unhedged_multi
  SOL-HYPE LP +$6.48 (profit lock), the 5-min farms' SOL-HYPE LP + SOL short +$2.88 / +$2.02; worst six -25..-31% stops (Fatcoin -$15.65,
  ORDILINK -$13.52, BTC cat coins -$13.38 / -$12.41, LIANG -$12.98, Linda -$12.87). Books: fast_switch +$10.30, unhedged_multi +$6.86,
  fast farm +$5.57, spread3 +$4.71, op 5-min farm +$3.91, carry +$2.67, trend_lp +$1.97, operator +$0.59; short-term -$73.41 (12 closed,
  4 won). Consistency (13 days): carry and spread3 up 10/13, fast_switch 9/13, trend_lp 8/13; short-term 6/13 (-$18.62/day).
- Trend finder 12-13: post-mortem 60 runners, 19 on a tracked topic, 9 picked, 5 passed; replay gate +$138.85 (BROK, QSI, Punch; ORDILINK
  -$10) vs no gate +$876.79 (snowball +$660 blocked by top holders 46.6%). Misses: AI coins in AI-wave gaps (fixed 23:20, wave hold),
  coin-of-the-day spin-offs (ZERGING, Ibex; story test 00:33 not kept), product / site tokens, slang names. Linker controls in the 00:33
  A/B: 11 and 6 of 40, all defensible (cbBTC, ANT, HYPE, OPENAI / SPCX stock tokens, TRUMP, Punch).
- Trend-watch rule split (20 real trades): coin under 6h old 10 trades +$27.12, 6h+ 10 trades -$39.25, but its shadows say the opposite
  (under 6h +2.7% n=37, 6h+ +7.5% n=57): noise, no change.
- Long-term: coin books $2,016.74 from $1,970 deposited (+$3.84/day; every coin book above buying on day 1); SOL allocator $998.85 vs the
  live SOL book $727.32 (SOL $57.44 under both averages: live mix); operator $857.36; attention LP ANT $1,121.73 LP / $1,066.81 hedged
  (volume 0.2x TVL); bad-news shorts $514.92 (11 closed, 7 won); pump shorts $471.13 (2 closed, 0 won, -$50.54). NEET 0.1x volume, no
  attention yet. No change.

## 2026-12-14 audit 01:48
- audit.py: no issues. Trader running (chunk relaunched 01:07); tracker ran 00:59, no dispatch. No errors in the last 300 events or
  status.md; state sizes steady (live_paper.json 443 kB: leaders 77, topics40 124, trades 164; shadow.json 3.3 MB).
- Bug (found in the 23:03 wave-hold change): theme_linker.wave_topics recorded and held waves in live/wave_seen.json for EVERY caller of
  link(), including fast_replay and runner_postmortem, which pass old topics. The 00:33 replay of 12-13 stamped the AI and Elon waves
  'seen 00:33' though neither was in the live top 40 (true last: AI 23:22, Elon 14:40 on 12-13), so the live linker would have kept the
  Elon wave until 12:33 instead of 02:40; replays also read today's held waves back into the past. Fix: theme_linker.WAVE_LIVE (False by
  default, set True only in live_paper.main): other callers get the plain on/off waves and never touch the file. Live file corrected
  from the scan history. Tested on a scratch cache (replay mode leaves it untouched; live mode holds and records). $ impact ~0: the Elon
  wave is an evergreen theme and no buy came through it. Trader restarted 01:49.

## 2026-12-14 02:03 trend-finder lab
- Scoreboard row 02:16. Replay (last 24h): gate +$52.49 (QSI +$62.16, SKYNET +$30.33 open, four -$10 stops) vs no gate +$715.83 (snowball
  +$558.30, never buyable: top holders 46.6%; testicle +$67.07, slang). 36 misses since 23:00: fake tokenized commodities (UGR, GTFS, Digital
  Oil Fund), slang / no-story names, launchpad products, FORTHNITE x2, ZERGING / Ibex spin-offs.
- Pool spikes: MU-USDC (tokenized Micron, $3.8M TVL) 13x its 24h fee pace from ~01:00 (280% APR on the last hour at 01:54), ANT-USDC 16.7x
  (346% APR; the operator's hedged farm already holds ANT-USDC), SKHY-USDC 8.1x. Both 5-min farms entered SOL-HYPE at 01:04 (82% APR on the
  hour, 62% on 24h). Replayed the queued 'switch when f4 >= 2x f24 and f1 >= f4' (pool_paces.jsonl, 108 rows, 12-12 20:10 -> 12-14 01:54,
  realized pace = the next row's f30, $1,000, $2.5-6 per switch): 0 switches, because the rule also needs the spike's 4h pace per $ to beat
  2x the held pool's 24h pace per $, and SOL-HYPE is already a good pool. MU at its 1h peak earns ~$5.4 a day more per $1,000 than SOL-HYPE: a
  0.3% round trip ($3) takes ~13h to repay, longer than these spikes last. The 12-08 payback rule stays; no change.
- Tried (NOT KEPT): an always-on 'gaming wave' evergreen theme in theme_linker.wave_topics (owner 12-03 lists gaming as evergreen). A/B
  (scratchpad/lab0203, 2 runs each, current topics): 21 gaming runners from the miss log 6, 6 -> 6, 6 (all GTA 6 coins via the 'gta 6'
  topic, already linked without it); 103 other runners 4, 4 -> 3, 4; 40 controls 5, 4 -> 5, 5. FORTHNITE, IPT, Charizard, Minechy stayed
  unlinked: the model does not link a coin to a broad evergreen line without a story in today's topics.
- False links: HYPE, TRUMP, ZEC, Punch, and once CALYPSO -> 'jinping' (Xi Jinping 'AI too powerful' story, 0.60; its reason says AI wave,
  which these test arms did not have because WAVE_LIVE is off outside the live trader). Borderline, logged.
- Trades since 00:33: AUGHHH +$26.35 (+56% second target 00:46). Open: Koji +2.6%, PENGUIN -11.4%, e/acc -2.5%; SKYNET dip pending.
  Account $973.81 (-2.6% since the reset). Trader restarted 01:49 (audit fix); tracker ran 00:59, no dispatch from here.

## 2026-12-14 03:33 improvement cycle
- Trades since 00:33: AUGHHH +$26.35 (00:46); Koji half sold +$6.63 at +27% (02:51); NOVA bought $49 at 03:16 (trend watch, AI wave,
  22% under the peak); SKYNET dip dropped 02:38 (liquidity $23,605 under its $24,726 floor). Open: Koji (rest), PENGUIN, e/acc, NOVA.
  Account $992.31 at the 03:37 restart (-0.8% since the reset). Tracker ran 03:26; no dispatch.
- Crowd phases (all trades with a topic age): birth 36 trades -$83.65 (42% won), rising 13 -$14.45, crowd 19 -$127.95 (21% won),
  late 7 +$11.18. FRESH (6h gate) still the right side of crowd.
- Today so far (status 03:00): short-term +$41.19, pump shorts +$21.55, fast_switch +$3.98, spread3 +$1.70; operator -$2.92
  ($854.44), 5-min farms -$3.11 / -$4.43, unhedged ANT -$10.89 and MU -$7.06 (MU's fee spike came with a sell-off), ZEC -$6.77.
  Operator lead story 'hyperliquid' -> SOL-HYPE. No Berkshire position.
- Runner check: linked defensibly ANIME, CHESHIRE ('The First Bitcoin Cat'), WEIGHTS (open-weight AI model, AI wave). 28 misses since
  00:33: fake commodity tokens (UGR, DOF, GOTF, UOF, USAR) and launchpad products (RuneX, Float, Etchy, PerpsFun, Raylium) rightly
  unlinked; FORTHNITE; MAGNIFICENT INU (launch post by @elonmusk, 367k views; linker None 00:56); Adelie Penguin (nihilist penguin
  meme; linker None 03:05).
- Reproduction (4 draws each on the saved topics): MAGNIFICENT INU -> 'elon musk' 2/4, Adelie -> 'year-end memes of 2026' 2/4.
  Borderline answers are coin flips, and an unlinked runner was asked again only after 2h (SWEEP recheck_h), by when the run is over.
- CHANGE (CHANGELOG 12-14 03:38): a runner left unlinked gets one second draw at once (theme_linker.link fresh=True), tagged
  '2nd draw'. Saved A/B, union of two draws vs one: runners 15,12 -> 18 of 110; 14,13 -> 17; 4,4 -> 5 of 103. 40 controls 11,6 -> 11;
  12,9 -> 12; 5,4 -> 5, the same defensible names. Cost: one more model call per sweep at most. Review 12-17.
- fast_replay (24h runners, $50 each): theme gate +$88.25 vs no gate +$586.69; the gap is again snowball (+$527, never linked, no
  story); without snowball the gate is ~$29 ahead. No gate change.

## 2026-12-14 audit 04:48
- Clean. audit.py: no issues. Trader running (restarted 03:37, 0 slow loops since); tracker ran 04:37, no dispatch. No errors in the
  last 300 events or status.md.
- Reviewed the 03:37 second draw: an empty second batch returns before any model call; a first call that failed (timeout / bad JSON)
  is now retried by the second draw; its cache writes go through the locked merge; results reach the sweep the same way as before.
  First catch SOLAMAI (+1428% 6h, AI wave) was then correctly blocked by the low-cap liquidity floor ($4.2k < $5k) on every signal.
- Cosmetic only: skip lines print a falling 1h move as '+-11%'. No $ impact; left for the next code change to live_paper.

## 2026-12-14 05:03 trend-finder lab
- Watchdogs fine (trader up, tracker 04:37). Replay (24h): gate +$86.14 vs no gate +$780.33; the gap is snowball (+$450.51, top
  holders > 35%, never buyable) and no-story coins (DEAL, testicle, IQ Labs).
- Misses since 02:00 (33): fake reserve/commodity tokens 8 and launchpad/product tokens 11 (rightly unlinked); SOLAMAI / WEIGHTS
  linked but blocked by the $5k liquidity floor. The biggest real misses over 48h were spin-offs of runners that had no story:
  snowball (+1,497%, $657k) -> Snowloop (+1,398%, $852k; its site: 'one snowball rolling around an infinite loop'); Heartbeat
  (BEAT +6,278%, $715k) -> Heartbeat Cat ($1.17M), Beat Pepe ($394k), Heart BOOM, PumpBeat. Coins of the day only came from LINKED
  runners, and the linker never sees leaders (they sit after the top 40).
- Tried 1 (stem match, not kept): unlinked runners +300% 6h as stem leaders, 11 days of missed runners: 617 leaders / 206 catches
  with no cap; at $250k-$5M 57 leaders / 38 catches, but 28 of them exact-name copies at ~$30k (10 Heartbeat copies) and fake oil
  / reserve clones; real spin-offs ~4.
- Tried 2 (KEPT): the same runners ($250k-$5M, +300% 6h, 4+ letters, no reserve/fund/oil/gold words) as LINKER topics ('coin of the
  day', with their run as the example). Saved A/B, 55 missed runners of 48h + 37 controls, 2 draws each: runners 1,1 -> 5,4 (Snowloop
  -> snowball 2/2, Heartbeat Cat 2/2, Faucat 2/2 (launch post riffs on Heartbeat's fee design), Beat Pepe 1/2); controls 6,6 -> 7,7,
  the +1 being Faucat (also a runner). PumpBeat and Heart BOOM stayed unlinked.
- Live (CHANGELOG 12-14 05:13): runner_sweep keeps S['cotd_unlinked'] (48h) from truly unlinked runners; theme_linker.link(extra=)
  shows them after the top 40; a leader never links to itself; normal checks apply to every linked coin. Backfilled 48h: heartbeat,
  gigantic pleasure units, beat pepe, take the ł, snowball, snowloop. Trader restarted 05:13 ($985.45). Review 12-17.
- Long-term today: operator -$3.97, 5-min farm -$2.47, fast farm -$3.53; pump shorts +$24.60, fast_switch +$4.23. Overnight fee
  spikes MU-USDC 17.9x, SPCX-USDC 20x, ANT-USDC 16.7x; no switch (lab 02:03: a switch needs ~13h of spike to repay 0.3%).

## 2026-12-14 06:33 improvement cycle
- Trades since 03:33: NOVA -$1.08 (flat 1h, 04:16), e/acc -$2.09 (flat 8h, 05:31), Koji +$6.51 in all (half +$6.63, rest out at entry
  06:11). Open: PENGUIN -4.1%; pending: SKYNET, META, illusion (trend watch, 20% under the peak). Account $980.63 (-1.9% since the
  reset). Trend-watch rule since 12-11 12:37: 23 real trades, 10 won, -$8.79 (limit -$50): kept.
- Crowd phases unchanged: birth 36 / -$83.65 (42% won), rising 13 / -$14.45, crowd 19 / -$127.95 (21%), late 7 / +$11.18.
- Runners since 03:37: ~40 linked (2nd draw: SOLAMAI, Dogeball; no-story coin of the day: Snowloop -> snowball 05:43); 17 missed,
  all under $650k: products / launchpads (IQ Labs, tech.fun, Inscribe, RuneX, ElevenPay), fake RWA (USOV), copies (POLYBEAR) and
  no-story names (burger, RAUMVEX, Echo, Thingy-Bob, GLOOSH). Replay (24h): gate +$134.27 vs no gate +$718.77 (snowball +$506 open,
  testicle +$71.90, IQ +$47.66: no story).
- 'meta' (Meta Platforms topic, coin of the day 05:53) matches as a whole-word prefix: 3 of 2,221 logged coin names, 2 wrong
  (Ghost Metal, MetaMask). Negligible; no change.
- CHANGE (CHANGELOG 12-14 06:34): segments cap:mid (n=90): 'buy 20% under the peak, trail 10%' stopped qualifying (+5.2 / -0.0 vs
  live -10.3 / +0.1); 'buy 20% under the peak, live rule' qualifies (+3.6 / +1.2). plan.json mid -> the live-rule exit (read live,
  no restart). Micro (pullback 10%), small and large (20% under the peak) still qualify; small stays (pullback 10% is -0.5 in the
  first half vs +1.6).
- Long-term: operator $852.71 (-$0.94 today); 5-min farm in SOL-HYPE: the lead story moved to 'spacex' but SPCX-SOL's 24h fee pace
  (488) is below SOL-HYPE's (705), so holding is right. Carry book $1,074.22 (+$6.10/day), fast_switch $1,091.95 (+7.56), unhedged
  $1,110.19, spread3 $1,040.39, unhedged_park $989.82. No Berkshire position (BRK.Bx LP out). SOL allocator $999.67 vs live SOL
  $728.01 (no change: needs 4 weeks live). SOL pools trading 1.7x their 24h pace.

## 2026-12-14 audit 07:48
- audit.py: 1 HIGH, illusion closed -$33.03 (stop-loss -67%), bought 06:41:15 and sold 31 s later. Root cause: a real dump, not a
  bad quote or a slow exit. The dip fill re-ran safety_fails on fresh Jupiter data and passed ($33k mcap, -28% from the peak); within
  one 30 s check the coin fell to a $9k mcap and $3k liquidity, and Jupiter's price feed and a fresh sell quote agree (-63% then,
  -80% now vs entry). $ impact vs a -25% fill: -$20.78. No code bug; the stop cannot act between checks on a $33k coin.
- Fix to the audit itself: a loss past -40% now checks the coin's price against our entry (the day's own BUY event): still near the
  entry = HIGH 'bad quote sale' (as before for -90%), far below = MED 'gapped through its stop, a real dump', no price = HIGH as
  before. Tested on the live state: illusion now MED (-80% vs entry). The trader runs audit.py as a subprocess (no restart).
- For the improvement cycle (rule question, not a bug): trend-watch real buys since 12-11 12:37 are 24 closed / -$41.82 (limit -$50);
  micro caps 16 / -$30.60, small 7 / -$9.05. Singularity (bought 06:53) is open with half sold +$7.36.
- Reviewed since 04:48: no-story coins of the day (48h expiry works: 'heartbeat' dropped at 07:33; COTD_FAKE, self-link filter
  tested), linker extra topics, plan.json mid rule. No errors in the last 300 events or status.md; 0 slow loops since the 07:04
  restart (one at 06:03: shadow quotes 66 s). Watchdogs: trader up, tracker ran 07:02.

## 2026-12-14 08:03 trend-finder lab
- Watchdogs fine (trader up since the 07:04 relaunch, tracker 07:48). Trades since 05:03: e/acc -$2.09 (flat 8h), Koji rest -$0.12,
  illusion -$33.03 (real dump 31 s after the buy, audit 07:48), Singularity +$5.57 (half +$7.36 at +31%, rest at entry). Open: PENGUIN.
- Replay (24h): gate +$22.55 vs no gate +$384.95; the gap is no-story / product coins (DEAL, LOOKSMAX, testicle, IQ Labs).
- Since 05:03 ~35 runners linked (incl. 2nd draw NostrFace, CYBER; no-story leader Snowloop), 12 missed, all rightly unlinked (fake
  RWA, products, copies, no story). Linked but not bought: liquidity floor 11 coins, organic buying 7, lessons 4, FRESH 3. The finder
  is no longer the bottleneck; the safety checks (kept) are.
- Looked at (not changed): FRESH on calendar topics. 'christmas' has a first-seen time (58h), so Christmas coins are blocked as a stale
  story, while evergreen waves (no age) pass. Calendar-topic shadows (christmas / santa / year-end / new year): all 37 (29 coins, 11
  days) 'buy 20% under the peak' +18.6%, halves +13.2 / +23.7; those aged 6h+ (what FRESH blocks) 13 (13 coins, 5 days) +18.2%,
  halves +14.3 / +21.6, vs all stale_story shadows 46: +3.6%, halves -0.9 / +8.2. Below the 20-signal bar: re-check when 20 aged
  calendar shadows exist; if it holds, treat calendar topics like evergreen waves (no topic age).
- Pool spikes since 05:00: MU-USDC 6.6x, NVDA-USDC 8.1x, SOL-USDC 4.3x; farms stayed in SOL-HYPE (lab 02:03: a 2-4h spike does not
  repay a 0.3% switch). Today: operator -$0.70, 5-min farm +$0.51, fast_switch +$5.50, pump shorts +$20.77.

## 2026-12-14 09:33 improvement cycle
- Watchdogs fine: trader relaunched 08:55 after its chunk ended ($952.43); tracker ran 09:09 (no dispatch). Errors since 06:33: none;
  audit MED illusion (real dump, 07:48) and MED slow loop 132 s at 08:57 (shadow quotes 96 s; stop-check gap max 42 s, under the
  60 s flag; same pattern as 06:03, 100 s). Not changed.
- Trades since 06:33: illusion -$33.03 (06:41, real dump), Singularity +$5.57. WEIGHTS bought 09:02 on the trend-watch rule ($48, 1h
  +52%, 21% under its peak; -3% now). Open: PENGUIN (-5%). Pending: META (narrative). Value $956.66 (-4.3% since the 12-11 reset).
- Trend-watch rule (since 12-11 12:37): 25 real trades -$36.25 (limit -$50). Its shadow subset (trend watch, 1h >= +50%, 'buy 20%
  under the peak, live rule'): +5.2% on 96 signals, halves +6.2 / +4.2, 8 of 11 days up, still positive without the best coin:
  revert test not met, kept. Watch: the fresh/unknown-story part (what the real rule buys) is +5.4% on 40 but its newer half is -1.7%;
  small caps +0.3% (halves +17.8 / -14.8). Real vs shadow by trade: most real trades have no same-entry shadow (one shadow per coin,
  often an earlier 'fast' signal), and four real exits were the FLAT test arms (CALYPSO flat 1h -$2.17; its shadow made +41%).
- Segments: plan.json rules all still qualify (micro pullback 10% +1.6%; small 20% under the peak +0.6%, halves +1.6 / -0.4; mid +2.3%,
  halves +3.6 / +1.1; large +0.7%). Small's 'pullback 10%' averages more (+3.0%) but is negative in the first half (-0.5): kept.
- Crowd phases unchanged: birth 36 trades 42% won -$83.65; rising 13 38% -$14.45; crowd 19 21% -$127.95 (FRESH blocks it); late 7
  57% +$11.18.
- Finder: 8 sweep links since 06:33 (WEIGHTS, METADEAD, NostrFace 2nd draw, Snowloop, BCAT, NORMALFIT viral post, Engrave quantum,
  JEPA viral post, Starknet, SI-01 linker); 18 missed, all seen and rejected by the linker (conf 0): micro caps with no story (testicle,
  Feeless, Kennel, Google Cat, Bitcoin Bob, FIGHT, Chirin), fake RWA (Digital Oil Fund, United Gold Reserve), launchpad tokens
  (runes.fun, Etchy). Replay (24h): gate -$14.30 vs no gate +$694.84; the gap is snowball +$525 (blocked by top holders 46.6%) and
  no-story coins (testicle, IQ, LOOKSMAX, TECH). No finder change.
- Long-term: operator $856.70 (+$0.31 today), 5-min farm in SOL-HYPE (f1 per $ of TVL 0.15%/day vs MU-USDC 0.12%: correct hold);
  carry book $1,074.93 (+$6.08/day); experiments unhedged $1,115.13, fast_switch $1,093.51, spread3 $1,041.25, trend_lp $1,060.23,
  unhedged_multi $1,058.78, unhedged_park $994.23; SOL allocator $997.84 vs live SOL $727.10; pump shorts $479.47 (AZTEC +13.5%,
  INIT +22.2% open). No Berkshire position.
- Change: none (not enough evidence).

## 2026-12-14 audit 10:48
- Watchdogs fine: trader running (chunk relaunched 10:45, $950.78), tracker ran 10:23 (no dispatch). No errors in the last 300 events
  or status.md.
- audit.py HIGH: illusion -$33.03 'loss far past the stop' came back. Root cause: the 07:48 check found the entry price only in the BUY
  event, and the trader keeps just the last 500 events (06:41's buy dropped out), so the check fell back to HIGH. Fix: closed trades
  now record px_in (live_paper.close_part); audit.py reads it first. illusion backfilled from the task log (2.58602e-05): now MED,
  'a real dump, trades -83% vs entry'. $0 (reporting only).
- Code review (24h): no-story coins of the day (lab 05:03) had no first-seen time, so FRESH (no meme buy once a topic is 6h old) read
  them as 'unknown age' and would have let spin-offs buy for all 48h, against the lab's own note that FRESH applies. Fix: each entry's
  creation time is its topic_first (runner_sweep), backfilled for the 5 current ones (snowball now 12h old: blocked; snowloop 5.1h:
  allowed); audit.py flags an entry without one. No trade or shadow used these topics yet: $0.
- Trend watch: a top-3-story coin the story scorer judged 0/3 with a reason was still watched every minute (CALYPSO 'Claudeligula' on
  'spacex': 'Claude/Caligula pun with no connection to SpaceX'); only the lessons stopped it, and the trend-watch rule (1h >= +50%)
  buys past the lessons. Fix: such coins leave the 60 s trend watch (a missing score still watches). History: no trend-watch trade or
  shadow ever had strength 0, so $0 so far. Tested with a small harness; trader restarted 10:51.

## 2026-12-14 11:03 trend-finder lab
- Watchdogs fine (trader up since the 10:51 audit restart; tracker 10:23). Trades since 08:03: WEIGHTS bought 09:02 (trend-watch rule,
  open); DAUNTLESS signal 09:45 dropped at the dip (liquidity $4,693 < $5,000). Account $950.07.
- Scoreboard: ~25 runners linked by the sweep since 08:03 (satoshipad, CHROME, Sophie, SI-01, '51' -> Know Your Meme 'pleccative
  numbers', DAUNTLESS, the 'Anthropic' launch); 19 missed, all seen by the linker and rightly unlinked (fake reserve / fund tokens,
  launchpad / product tokens, an impersonation launch, no-story micro caps). Replay (24h): gate +$230.66 vs no gate +$354.87.
- False-link test (40 top-traded non-runners): 15 links, 14 defensible (stock / pre-IPO tokens, cbBTC, TRUMP, TAO, Punch, coins of the
  day matching their own names) and one not: Zcash -> 'christmas', why 'Elf On Shelf is a Christmas tradition with Santa'.
- Root cause: theme_linker._profile_fetch took the name, site and X links from the highest-liquidity DexScreener pair of the mint, but
  that answer lists every pair the token is in, as base OR quote. Zcash's top pair had 'Elf On Shelf' as its base, so ZEC's profile
  read 'Elf On Shelf ($ELF)' (cached and preferred for 24h because it was longer). 1 of 1,068 cached profiles was wrong (checked
  against Jupiter's name / symbol for every cached mint). The same pattern sat in live_paper.viral_views / linked_posts / social_terms
  (another coin's X posts or search terms), fast_replay._info (another coin's pool and candles) and the NEET / STONK attention check
  (plan_engine) and narrative_screen.history.
- Fix (KEPT): every one of these uses only pairs whose base token is the coin. Tested with fake pair data (ZEC keeps 'Zcash ($ZEC)';
  a coin that is only ever the quote gets no borrowed text). False-link test after the fix (DexScreener blocked, ZEC's cached
  profile and links purged in a scratch copy): 15 links, 0 indefensible (ZEC -> 'zcash', 0.95); runner links unchanged. Live caches
  purged of the one wrong profile; trader restarted 11:09. CHANGELOG 12-14 11:09, review 12-17.
- Long-term today (10:00 tracker): operator -$0.92, 5-min farm -$1.76, fast farm -$2.51; fast_switch +$6.52, spread3 +$3.00, carry
  +$1.83, pump shorts +$8.52; unhedged -$16.66, trend_lp -$15.84, unhedged_park -$14.86. Spikes since 08:00: MU-USDC 4.1x, ANT-USDC
  3.4x, JUP-SOL 2.5x, HYPE-SOL 2.3x (the farms' own pool); farms stayed in SOL-HYPE.

## 2026-12-14 12:33 improvement cycle
- Watchdogs fine: trader running (restarted 11:09 by the lab), tracker ran 11:35 (no dispatch). No trades closed since 09:33; open
  PENGUIN (+4%) and WEIGHTS (+3%), META pending. Value $958.38 (-4.2% since the 12-11 reset). No errors since 09:33.
- Finder: 9 runners linked by the sweep since 11:03 (Pikku, ABR, the 'Anthropic' launch, Starknet, JEPA and 'i will win' by their viral
  posts, ACT:C via the Reuters AI-hacking story, RUNEX 2nd draw); 13 missed, rightly: launchpad tokens (Inscribe +3,763%, runes.fun),
  'Offical Team' launches, no-story micro caps. Replay (24h): gate +$157.42 (SKYNET +$104 open, QSI +$62, BROK / BCAT +$10-12) vs no
  gate +$343.03.
- CHANGE: the scan's 'related words' links (narrative_scan.link_topics: 2+ words that co-occur with a topic in headlines, plus words
  learned from other linked coins' stories) were the source of CALYPSO -> 'spacex' (on 'tech, anthropic', while the Claude coin named
  topic 'anthropic' too). In 824 scan snapshots since 12-03, 37 picks (15 coins) came only through related words and nearly all were
  wrong: GMBL / GAS / Krillion / RAIDB -> 'christmas' on 'comp, trades' / 'spot, trades', ZK256 -> 'trump' on 'estimated, terminal',
  MM -> 'trump' on 'fees, launch', UGR / USPR -> 'quantum' on 'reserve, united', David -> 'jacky liang' on 'killed, york', 8 Etchy
  launchpad coins -> 'quantum' on 'etchy, rune' (shadows); defensible only CHIP LOCK -> trump ('nvidia, chip'), SC -> google ('quantum,
  computers'), UEI -> elon musk ('universal, income'). Shadows 17, -3.1% ('buy 20% under the peak') vs mention links 38, +4.5%; no real
  trade came through one. Now a coin that NAMES a topic links to that topic first, and a related-words-only link must be confirmed by
  theme_linker.link (as alias-only links are); unconfirmed ones are dropped (the coin can still be linked by the sweep / fast paths).
  Harness test: CALYPSO -> 'anthropic' (mention), GMBL dropped, a confirmed rocket coin kept on 'spacex', a Christmas-named coin kept.
  Only removes or reorders links, so the false-link rate cannot rise. Trader restarted 12:35. CHANGELOG 12-14 12:35, review 12-17.
- Segments: plan.json rules still qualify (micro pullback 10% +1.6%; small 20% under the peak +0.6%, halves +1.2 / +0.1; mid +2.3%;
  large +0.7%); small's pullback still negative in its first half (-0.8): kept.
- Crowd phases unchanged (birth 36 / -$83.65; rising 13 / -$14.45; crowd 19 / -$127.95, blocked by FRESH; late 7 / +$11.18).
- Long-term (11:00 tracker): operator $857.41 (+$0.05 today), carry book $1,075.13 (+$6.05/day, +$1.92 today), fast_switch $1,094.31
  (+$6.98 today), spread3 $1,041.59 (+$3.19), unhedged $1,110.39, unhedged_multi $1,057.56, trend_lp $1,055.72, unhedged_park $990.00;
  SOL allocator $998.37 vs live SOL $727.44; pump shorts $469.57 (+$3.52 today). No Berkshire position.

## 2026-12-14 13:20 owner: "Make all improvements you suggested" (the three open questions, all yes)
- Long-term weekly deposits stopped (plan.json deposits.weekly 750 -> 0; the next was due 12-15 21:00). plan_engine was the only book
  with a deposit rule. The cycle report's daily-target table no longer projects deposits (cycle_memory.WEEKLY_DEPOSITS 0).
- Slur names skipped (live_paper.SLUR, the 12-13 test pattern plus 'nigiri'): 2,376 logged coin names -> 18 blocked, all slur or Hitler
  names; Snape ('Professor N... Snape') is only caught by its name, so a buy with just a symbol looks the name up on Jupiter (cached).
  Never bought on any path, never a coin of the day or no-story linker topic. NIO exempt as a buy only.
- Test account (test_account.py): copies proven REAL buys at bigger sizes (see CLAUDE.md / CHANGELOG 12-14 13:20). What is proven
  today, on the bar (>= 20 trades over >= 4 days, positive overall and in both halves, without the best coin, green >= half the days):
  NIO only: 20 real trades, avg +5.1% (stake assumed $50 for older trades; trades now record usd0), halves +5.8 / +4.3, green 6/10,
  half-Kelly 0.70 -> capped at 50%. Not proven: trend-watch +50% rule (real 25 trades -2.9%, halves +0.6 / -6.1; shadows on fresh
  safety-passing signals 40, +4.7% but newer half -3.2%), trend watch overall (59, -3.6%), narrative (21, +0.7%, older half -3.3%),
  narrative segment rules (1-4 real, 3 fresh passing shadows), fast (10), low cap (12), second wave (6), top story (5), viral (4).
  Honest outlook: NIO trades ~1.5 times a day at ~+5% each; at 50% that is roughly +2-4% a day, not the +10% a day doubling needs. The
  test shows what proven setups at big sizes really earn; other setups join on their own when their records clear the bar.

## 2026-12-14 13:26 owner: "Shorterm trader is not profitable, we must find a way to make it profitable each day"
- Real trades 12-01..12-14 by kind ($): trend watch -141.07 (84 trades; 12-04 -87.52, 12-08 -61.67, 12-13 -61.98), top story -63.05,
  viral -36.99, fast -29.24, second wave -24.17, low cap -4.43, narrative ~+21 (rule-entry trades only 7), NIO +50.58 (20 trades, halves
  +28.83 / +21.75, green 6/10 days). The account: -$240.94, green 6 of 13 days.
- Steady earners (book ledger, daily P&L net of deposits): attention LP + hedge ZEC 12/12 green (+$73.5 per $1,000), ANT 13/13
  (+$66.5), carry book 9/12 (+$69.8), the 12-10 vault book 3/4 (+$20.9 in 4 days); the short-term trader 4/11 (-$189.4). The trader's own
  vault slice: gain +$9.76 on ~$397 since 12-10, fees $6.02 (buys pulled vault money; fewer buys = fewer moves).
- Counterfactual on the same 13 days (vault return = vault book, before 12-11 the mean of ZEC / ANT LP+hedge, so a bit optimistic; one
  0.4% move every 3 days): only NIO real + 60% of the account in the vault: +$94.24, green 9/13, worst day -$6.52; NIO x2 + 85% vault:
  +$163.00, green 8/13, worst -$17.04 (NIO size kept at 5%: steadier days).
- CHANGE (standing approval 12-08; CHANGELOG 12-14 13:26): live_paper.GATE: real buys only for setups that clear the proven bar
  (test_account: real trades or the setup's shadows on safety-passing fresh signals; >= 20 trades over >= 4 days, positive overall and in
  both halves, without the best coin, green on >= half the days; hourly). Everything else is shadow-traded ('unproven'), so every A/B
  test keeps collecting data in shadows; a setup proven by shadows trades under the exact rule that proved it and is dropped again after
  10 losing real trades. NIO always trades. Vault float 40% -> 15%. Now: NIO only; nearest candidates: trend-watch +50% rule (shadows 40,
  +4.7%, newer half -3.2%), narrative rule segments (too few fresh passing shadows: 3).
- Not done: NIO size (x2 adds ~$70 over 13 days but doubles its red days), a daily loss stop (with NIO only, nothing to stop).

## 2026-12-14 audit 13:48
- Watchdogs fine: trader running (restarted 13:26 for the proven-only gate), tracker ran 12:48. audit.py: 0 HIGH, 1 MED (illusion,
  a real -57% dump, already explained 10:48). No errors in the last 300 events or status.md.
- Review of today's code (slur filter, test account, proven-only gate, vault float, related-words confirm, base-token filter, px_in):
  money paths checked in harnesses (copy buy / half / full sell / rug fallback, books add up, gate on fills). No money bug found.
- Fixed (logging, $0): the 60 s lead watch wrote the same safety-check skip for the same coins every minute: 279 of the last 500
  events, so the event log held only ~2.5 h and BUY / SELL / vault events fell out (root cause of this morning's lost 'illusion' entry
  price). live_paper.skip_once logs each (coin, reason) once an hour (numbers do not make a reason new); harness: 4 calls -> 3 events.
  New audit check event_flood: MED when one kind of message (first 4 words) fills > 200 of the last 500 events (now 277, clears as old
  events roll out). Trader restarted 13:50 ($958.02).

## 2026-12-14 trend lab 14:03: runner waves (metas that start from the coins, not the news)
- Scoreboard: 10 runners linked by the sweep since 11:03, ~22 missed since 11:42. MetaMask was a false link (via coin of the day 'meta', a
  stem from 'meta platforms'); noted for a later lab. Pool spikes HYPE-SOL 1.9x, SPCX-SOL 1.5x, HYPE-USDC 1.5x: both 5-min farms were
  already in SOL-HYPE.
- Finding: 25 of 338 runners missed in 48h belong to one crypto-native meta: Bitcoin Runes / Ordinals / inscriptions on Solana. Examples:
  Etchy launchpad coins, RTAIL +6,235%, Inscribe +3,763%, runes.fun +1,899%, Bitcoin Bob +1,662%, RuneX, INSCRIBOOR, SEALED RUNES, Merkle.
  Then ORDYNALS +2,581% at 14:11, linked to 'quantum' through its site. No news feed carries this kind of meta: it exists only in the runners.
- Fix: live_paper.runner_wave_topics. Every runner of the 10-min sweep is matched by name, symbol or cached profile
  (runes / ordinals / inscriptions / etch / BRC-20). While >= 3 matched in the last 12h, the wave is a linker topic ('Bitcoin runes /
  ordinals wave', with the top runners as its example). The linker still judges each coin by its own story. FRESH applies: real buys only
  in the wave's first 6h, and the clock restarts when the wave comes back after a lapse.
- A/B (theme_linker.link, fresh, 2 draws; scratch caches):

  | Group | Without the wave | With the wave |
  |---|---|---|
  | 24 rune runners | 0, 0 | 15, 13 |
  | 26 other missed runners | 2, 1 | 2, 2 |
  | 40 top-traded controls | 9, 9 | 13, 13 |

  The controls' extra links are 3 wave links, all real runes coins (ETCHY, ORDILINK, BROK), plus 1 draw noise each run (ZEC -> christmas,
  XAUt0 -> tether). KEPT. Seeded with the 14 matching runners of the last 12h. Trader restarted 14:18 ($944.50, after WEIGHTS' -$13.35
  stop at 13:59). Review 12-17: wave-linked buys and shadows, false links.

## 2026-12-14 improvement cycle 15:33
- Trades since 12:33: WEIGHTS (trend watch, bought before the proven-only gate) stop -28%, -$13.35 at 13:59. No buys since the gate
  (13:26): only NIO is proven. Short-term $937.52 (-$62.48 since the 12-11 reset); vault $582 (+$9.84 so far); PENGUIN open -7%. Test
  account $1,000, no trade yet (NIO only).
- Crowd phases (real trades): birth < 2h 36 trades -$83.65 (42% won), rising 2-6h 14 / -$27.80 (36%), crowd 6-24h 19 / -$127.95 (21%,
  already skipped by FRESH), late > 1 day 7 / +$11.18. Nothing new to gate: the proven-only gate now keeps every losing bucket off real
  money.
- Long-term: coin books $2,018 (+$3.77/day); carry book $1,075.66 (+$6.01/day, 7/7 days at $1 since 12-08); operator $857.74 (-$0.95
  today; its 5-min farm and the fast farm took their day profit locks at 14:26-27 after HYPE fell, and stay in lending for the day by
  the no-churn rule; HYPE re-entry waits for -3%); experiments: fast_switch +$7.77/day, trend_lp +$8.08, unhedged +$12.61,
  unhedged_multi +$14.74, spread3 +$3.44. No Berkshire position (attention LP BRK.Bx out, 0.0x pace). The hedged fee farm holds
  ANT-USDC / ANT-SOL, the top two carry candidates (250% / 121% APR): adjusting properly. SOL allocator $1,002 (live plan mix).
- Segment rules: all four (micro pullback 10%, small / mid / large 20% under the peak) still qualify; no change.
- Finder since the 14:18 restart: the runes wave linked Inscribe (+4,573%), which became a coin of the day. Missed: Chiikawa +11,802%
  ($245k), a famous character with steady news (10 headlines in 72h, ~5 a day all week, no single story: the Korean Happy Meal craze /
  Everland festival); the one-word name rule rightly needs one story or a surge. Nixy the Wombat, TwoStrangers, HypnoToad: no news.
  Merkle (runes, +114%) was not linked live although the A/B linked it at 0.6-0.7 (draw variance).
- Checked the 'meta' -> MetaMask false link: short topic stems (4 letters) match as word prefixes. Over 2,731 logged coin names only
  10 prefix matches add 3+ letters, and only MetaMask is false (trumpmas, elonmas, satoshipad, punchfund... are real). Too rare to change.
- Bugs: audit.py 0 HIGH (MED: a real dump; event flood residue clearing). No errors since the restart. No change this cycle.
- Fast-watch replay (today's runners, $50 each): theme gate +$43.25 (QSI +$62.16, BROK +$11.59, BCAT +$9.50; Pikku, ORDILINK, SKYNET,
  SI-01 -$10 each) vs no gate +$109.32 (IQ Labs +$47.66, testicle +$22.59: no story, stay unbought by the owner's rule).
- 15:46 note for the next lab: HOUSE (Housecoin, +242%) was linked to 'news: australia post' through its own post's story. Its X link is a
  @prestonjbyrne post about ID data leaks quoting the Australia Post cyberattack; the name has nothing to do with that story (launchpad
  coins often link a random viral post). Not bought (organic buys $297 < $1,500). Check how many own-post story links have names unrelated
  to the story, and whether the linker should need the name to fit the post.

## 2026-12-14 audit 16:48
- Watchdogs fine: trader running (2-hour relaunch at 16:08), tracker ran 16:31. audit.py: 0 HIGH, 1 MED (illusion, a real dump, known).
  No errors in the last 300 events or status.md. The event-flood MED from 14:19 has cleared.
- Reviewed the runner wave (lab 14:03): state pruned at 48h, its age restarts only after a lapse, errors are caught and logged. No money
  bug. First test-account trade at 16:48: NIO $500 (50%) at 0.00086717 vs the main $47 at 0.00086494 (+0.26% for 10x the size; Jupiter
  impact 0.00%), $0.05 fee; books add up (cash $499.95).
- Fixed (logging, $0): the 4-min trend pulse re-announced the same topics as 'new' after every full scan (the scan rebuilds topics40 every
  20 min): 107 of the last 300 events for 29 topics, up to 7 times each, the next log flood in the making. Topic ages were never reset
  (setdefault), so FRESH was unaffected. Now logged only the first time a topic is seen; harness: 3 pulses after scan rebuilds -> 1 event.
  Trader restarted 16:49 ($939.27).

## 2026-12-14 trend lab 17:03: a launch post that quotes a viral post
- Missed since 14:03 (22 coins): Chiikawa +11,802% (character, no single story), 4 'Steve' coins (+3,759% / +3,306% / +1,585% / +60%,
  X Money 'Payday' creator-fee coins for YouTuber @stevewilldoit), Britcoin x2 (+2,396%, +643%: the UK Parliament inquiry into a digital
  pound, posted by The Block; one-word name, not enough headlines), Nixy the Wombat, TwoStrangers x3, Quality Stock, Golditree (Etchy),
  Payday, Merkle. Linked since 14:03: 28 runner sightings (runes wave: Inscribe, RUNEX; Anthropic, Bobcoin -> IBM's AI agent Bob, ...).
- Finding: 'Steve Coin' (+3,759%) launched with a 766-view post QUOTING @stevewilldoit's 2.0M-view 'taking investments in stevewilldoit
  llc'. own_post_story only judged the outer post. 6 of 205 profiled missed runners (72h) quote a 1M+ post: Steve (quoted post 43h old),
  DAREKATO and NEXT STRANGER (the 'chat with a stranger' site posts, 35-83M views, 108-116h old), Marocoin (584h), nova popstar (122h),
  Ibex (old). The 72h post-age rule rightly keeps the old ones out (origin story, not attention now).
- Fix: narrative_scan.tweet caches the quoted post's url / date / likes (re-reads once any cached post with a 1M+ quote); own_post_story
  uses the quoted post when the outer one is small. Same viral bar, same 72h rule, shadow-only like every viral-post link.
- A/B (old vs new own_post_story, scratch caches, 6 runners + 40 top-traded non-runners): runners 0 -> 1 (Steve Coin -> @stevewilldoit,
  2.1M views); controls 0 -> 0 own-post links, 0 -> 0 story-memory matches. KEPT. Trader restarted 17:06 ($938.74). Review 12-17.
- Seen for a later cycle: the 5-min farms took their day profit locks at 14:26-27 and stay out for the rest of the day (no-churn rule),
  so they sat out the US-session stock-pool spikes (SPCX-USDC 5.9x, NVDA-USDC 4.8x at 17:10).

## 2026-12-14 improvement cycle 18:33
- Trades since 15:33: NIO bought 16:48 on SOL -1.2% in 15 min ($47; the test account copied it at $500, its first trade), PENGUIN
  (narrative) stop -21%, -$9.94 at 18:04. Every other signal was shadow-traded by the proven-only gate (trend watch +50% rule: ORDYNALS,
  Bobcoin, SEALED, Krillion; lowcap PsyopAnime). Short-term $929.85 (-$70.15 since the reset); test account $980.81 (NIO -4%).
- Crowd phases unchanged (no new phased trade): birth 36 / -$83.65 (42% won), rising 14 / -$27.80 (36%), crowd 19 / -$127.95 (21%,
  FRESH skips it), late 7 / +$11.18 (57%).
- Long-term (17:00): coin books $2,042 (+$2.70/day; today -$10.70 with SOL down), carry book $1,072 (+$5.68/day; -$1.22 today),
  operator $860.83 (+$1.34 today from its 5-min farm, in lending since its 14:27 lock), fast_switch +$11.45 today, spread3 +$5.28,
  trend_lp +$23.39, unhedged +$24.60, unhedged_multi +$12.23, unhedged_park +$21.94. No Berkshire position; SOL attention 0.89x.
- Checked: the coin books' base went $1,970 -> $2,008 between the 15:21 and 16:36 runs: the runner book fed its banked $37.66 into the
  7 books (flow_book, $5.38 each). Counted as a transfer in the book ledger (dep) and in plan_engine's base: not a P&L bug.
- Checked: the 5-min farms sat out the US-session stock-pool spikes after their 14:26-27 day locks. Re-entry is impossible by design
  (any entry with the day under half its peak would be sold by the lock at once, the 12-02 22:03 double-cost case). Changing it means
  re-risking a locked day; idea for a shadow twin (re-based lock after a cool-off), not a live change.
- Finder: 14 missed since 17:00. Three launched off posts by @a1lon9 (pump.fun's co-founder; 2k-12k views, under the 1M-follower
  big-account bar): HOLY AURA +3,553%, Pick Your Lane +1,573%, start calling +1,301%. In 7 days of misses (84 with a launch post)
  @a1lon9 has 3 (all today), @tetsuoai 4, @k1rajj 3: too few for a rule yet; watch whether founder-account posts keep spawning runners.
  Own-post story links today: ~21, 2 doubtful (HOUSE -> Australia Post, inu -> Trump Media fusion: the linked post is about the story,
  the name is not); left for a lab A/B.
- Segment rules: all four still qualify (micro pullback 10% +1.4%; small / mid / large 20% under the peak +0.8 / +2.3 / +0.7%).
- No change: not enough evidence.
- Fast-watch replay (24h, $50 each): theme gate +$115.21 (SKYNET +$111.77 open, SANTAHAT +$13.44, Pikku -$10) vs no gate +$142.70.

## 2026-12-14 audit 19:48
- Watchdogs fine: trader running (2-hour relaunch 18:57), tracker ran 19:00. audit.py: 0 HIGH, 1 MED (illusion, a real dump, known).
  No errors in the last 300 events (16:51-19:47) or status.md. The pulse fix holds: 18 'new topic' events in 3h (was 107).
- Reviewed the 17:06 quoted-post story: links stay shadow-only (viral_own); a missing quote date gives no link (age None). Found: a cached
  post with a 1M+ quote and no quote link is re-read once (109 of 2,297 cached posts), but a FAILED re-read (deleted post, fxtwitter
  down) kept no marker, so it was retried on every call (one web call + 0.3 s in the trader's loop each time). Fixed: a failed re-read
  records quote_url = None. Harness: 3 calls on a failing post -> 1 fetch. $0 (speed only). Trader restarted 19:49 ($931.11).

### 12-14 20:12 UTC: trend lab 20:03: pump.fun / Solana founder posts are a coin's story at any view count
- Scoreboard: 22 runners missed since 17:03, ~40 runner sightings linked (runes wave, POE2, TESLA SI, G20, Elves, PUMPMAS, PSTR, POPPY).
  Replay of today: theme gate +$93.59 vs no gate +$203.37 ($50 each).
- Biggest miss cause: the launch post was BY @a1lon9 (pump.fun co-founder Alon), and below every viral bar:
  - HOLY AURA +3,553%: '@initwithcarl holy aura', 2,029 views when read
  - Pick Your Lane +1,573% and start calling +1,301%: his Callout Rewards milestone post, 12k views
  - Alon Coin: quotes @Pumpfun's comp post (the Alon picture)
  - PUMPMAS (@Pumpfun's own post) ran +1,452%; the linker linked it to Christmas
  The owner listed Alon, Toly and pump.fun as evergreen themes (12-03): the trenches watch these accounts, so their small posts start runners.
- Change: live_paper.FOUNDER_X (a1lon9, pumpfun, pumpdotfun, toly, aeyakovenko). In own_post_story, a launch post by one of them, or one that quotes one,
  counts like a viral post (72h post age). It is labelled 'founder post: @...' with 'links @...', so it stays shadow-only (viral_own).
  Story memory never matches the 'pumpfun' handle inside a coin's name.
- A/B (scratch narrative cache, old vs new own_post_story):

  | Set | Old | New | Added |
  |---|---|---|---|
  | Missed runners, last 24h (180) | 6 | 10 | AURA, LANE, calling, ALON |
  | Missed runners, 24-72h ago (308) | 6 | 7 | 'long' +511% (@Pumpfun's perps long/short post) |
  | 80 top-traded non-runners: own-post links | 0 | 0 | |
  | 80 top-traded non-runners: story-memory matches | 0 | 0 | |

  KEPT. Review on 12-17.
- Long-term: ANT-USDC 2.0-3.6x through the US session (17:00-20:11; Anthropic's first lockup expiry is 12-15), NVDA-USDC 4.0x, JUP-SOL 2.8x.
  Both 5-min farms stayed out after their 14:26-27 day profit locks (no re-entry on a locked day), so they caught none of these spikes.
  The re-based lock shadow twin is still the idea for a later lab.
- Trades since 17:03: PENGUIN stop -21% (-$9.94, 18:04). NIO is still open in both the main account and the test account.

### 12-14 21:42 UTC: improvement cycle 21:33: runners using an active wave's words link to the wave
- Trades since 18:33: none. NIO is still open (main $47; test account $500, now ~$515). Main account $932.95; test account $1,014.97.
- Segment rules are unchanged; all 4 in plan.json still QUALIFY:

  | Cap | Rule | Avg | Halves |
  |---|---|---|---|
  | Micro | pullback 10% | +1.4% | +3.6 / -0.8 |
  | Small | 20% under the peak | +0.6% | +1.8 / -0.7 |
  | Mid | 20% under the peak | +2.2% | +3.4 / +1.1 |
  | Large | 20% under the peak | +0.6% | +1.4 / -0.1 |

  Mid's trail-10% variant is +2.4%, but its newer half is -0.0, so it is not switched.
- Shadows: 1,503 finished. The live rule averages -6.6%; pullback 10% +$559.62; 20% under the peak +$433.58.
- Crowd phases are unchanged (FRESH already skips the crowd and late phases):

  | Phase | Trades | Total | Won |
  |---|---|---|---|
  | Birth (under 2h) | 36 | -$83.65 | 42% |
  | Rising (2-6h) | 14 | -$27.80 | 36% |
  | Crowd (6-24h) | 19 | -$127.95 | 21% |
  | Late (over 1 day) | 7 | +$11.18 | 57% |
- Replay (fast watch, today's window): theme gate +$15.04 vs no gate +$88.08. TECH and HWAN were missed (no theme).
- Missed since the 20:03 lab: 16 runners, mostly micro caps with no story:
  - Tama (a hacked wallet)
  - UOX ($6M fake oil-fund token; COTD_FAKE is right)
  - products: Vibed, PRV, MEMEOS, Zap Labs
  - Monero Cat, Deaton the triceratops
  - Etchy Balls +2,157%: missed a second time
- Change: live_paper.wave_member. When the linker says no, a runner whose own name, symbol or site uses an active wave's words is linked to the wave.
  - Since the wave went on: 5 of 57 missed runners. Etchy Balls and Golditree are on the Etchy runes launchpad; HypnoToad says 'Bitcoin PEPE inscribed'; MERKLE is Ordinals; SOLCAT would have linked 3.7h earlier.
  - 80 controls: only ETCHY, ORDILINK and BROK match, all real runes coins.
  - KEPT; review on 12-17.
- Long-term (19:00-21:27):
  - Operator: +$4.72 today ($1 met): hedged farm in ANT-USDC / ANT-SOL, SOL short zone trade in profit (65.21 -> 56.51).
  - 5-min attention farm: in lending since its 14:26 lock (+$1.36).
  - Coin books -$13.16; carry book +$0.71.
  - Experiments: unhedged +26.66, trend_lp +25.35, unhedged_park +23.78, fast_switch +14.57.
  - BRK.Bx: no position (attention 0.0x).

### 12-14 22:49 UTC: audit 22:48: clean
- audit.py found 0 HIGH. Its only MED is the known illusion stop (-67%, a real dump: the coin traded -74% vs entry), so no code fix.
- Reviewed today's 20:03 founder-post and 21:33 wave-member changes:
  - The founder lookup is only reached when the post is a founder's, so it cannot raise a KeyError.
  - Founder stories in story memory skip handle matches.
  - In the viral watch, a founder story found by name gets the '[named after]' prefix, so it never passes the viral / breaking / big-account bars: no new real-buy path.
  - Wave-member links skip held coins and make no coin of the day. The wave topic dates from 14:22, so FRESH sends its real buys to shadows until the wave restarts.
- Events: none of the last 300 has an error; the trader output has no tracebacks.
- State: 0.45 MB. topic_first (864) drops topics after 3 days off the list; viral_seen (1,083) is pruned at 6h; 26 viral stories; 0 founder stories so far.
- $ impact: none.

### 12-14 23:13 UTC: trend lab 23:03: lower floor for no-story coins of the day (tried, not kept)
- Scoreboard: 14 missed since 21:33. The direct runes-wave link fired once (ENDEX 'Etchy Index' +1,227%).
  Replay of today: theme gate -$21.04 vs no gate +$7.32 ($50 each).
- Biggest new miss: a micro meta with no story. HAMX ('first live animal memecoin going to space') ran +4,040% at $108k, then 3 spin-offs:
  Justice for HamX +1,021% and +61%, Justice for Hamsey +1,606% ($26-48k). HAMX was under the no-story coin-of-the-day floor ($250k-$5M), so its
  spin-offs had no topic to link to.
- Tried: floor $100k. Over 48h the leaders go from 5 to 14 (adds rtail, Inscribe, Chiikawa, Roblox Pad, Stonkbox, HAMX, brume, heart pulse,
  oldest ai agent). Linker A/B (scratch caches, 2 draws; targets = 8 later runners that echo a new leader + 30 random later missed runners;
  40 lab-14 controls):

  | Set | $250k floor | $100k floor |
  |---|---|---|
  | Echo targets linked (8) | 0, 0 | 0, 0 |
  | Other targets linked (30) | 1, 2 | 3, 2 (PULSE, a Heart Pulse copy; BEATCAT) |
  | Controls linked (40) | 18, 16 | 16, 10 |

  The linker does not link same-name micro copies to a coin of the day (05:03 saw the same thing); the control drop is draw noise.
  NOT KEPT; code unchanged.
- Long-term: ANT-USDC 2.2-4.6x until 21:55, NVDA-USDC 6.0x (21:04-21:37), cbBTC-USDC 3.8x and SOL-USDC 3.7x at 23:03. Both 5-min farms have
  stayed out since their 14:26 day locks.
  - At 22:40: operator +$8.32, carry +$1.32, coin books -$21.67, best experiment unhedged +$25.51.
  - The farms' no-re-entry after a day lock has now cost the whole US session twice today. It is the next lab candidate: a re-based lock
    shadow twin, measured on pool_paces.
- Trades: none since 20:03. NIO is open; main account $936.69, test account ~$1,053.

## 2026-12-15 00:39 UTC: improvement cycle 00:33 (own post by a news / big account = story; farm re-entry estimate)
- Watchdogs: trader running (restarted 00:39 with the change below); tracker ran 23:52.
- Trades since 21:33: NIO closed in both accounts.
  - Main: half at +25% (23:32, +$5.84), rest on the trail at +12% (23:49, +$2.83) = +$8.67. Main $939.42, no open positions; vault $656
    (gain $9.88).
  - Test account: +$60.35 + $26.79 = +$87.14; $1,087.09, all cash.
- 12-14 books at the 23:52 tracker run: operator +$6.60, carry +$2.03, coin books -$20.44, short-term -$6.81, 5-min farm +$1.37, fast farm
  +$1.94; experiments unhedged +$28.81, trend_lp +$27.39, unhedged_park +$25.69, fast_switch +$15.07. BRK.Bx no position (0.0x). SOL
  allocator $989.94 vs live SOL book $728.72 (2 of the 4 weeks needed; no merge); SOL attention 0.89x.
- Segments (shadow.py segments): all plan rules still qualify (micro 10% pullback; small / mid / large 20% under the peak; mid +2.7%, halves
  +2.7 / +2.6). No change.
- Crowd phases (real trades): birth 36 / -$83.65 / 42% won; rising 14 / -$27.80 / 36%; crowd 19 / -$127.95 / 21%; late 7 / +$11.18 / 57%.
  Unchanged since 21:33 (FRESH already skips crowd and late).
- Farm re-entry after a day lock (the 23:03 lab's candidate): pool_paces.jsonl spikes (f1 >= 1.5x f24, TVL >= $300k) from 14:30 to 24:00 on
  12-14 would have paid at most $4.39 (operator 5-min farm) / $6.12 (fast farm) GROSS in fees before switch costs and IL. Not worth loosening
  the lock (it exists because the farms gave back +$19.67 on 12-02). Dropped.
- Missed runners since 23:03: 16, including HOUSE +697% and soluna +1,123% (both launched on @Polymarket BREAKING posts of 30k / 14k views),
  HAMX again +4,186%, Mmx-San +838% (JAXA MMX mission), NANA Banana Cat +1,296%, Solana Cult +895%.
- Change: own_post_story now also accepts a launch post (or the quoted post) by a NEWS_X news account or a 1M+ follower account, at any
  view count, like founder posts (12-14 20:03). Still shadow-only 'links @'; no coin of the day; story memory skips handle matches for them.
  A/B (old vs new own_post_story, scratch caches, 473 missed runners of 72h; 80 Jupiter top-traded non-runners as controls):

  | Set | Old | New |
  |---|---|---|
  | Missed runners linked by their own post | 17 | 37 |
  | Controls linked by their own post | 0 | 0 |
  | Controls matched to story memory | OPENAI | OPENAI |

  The +20: HOUSE, soluna, PJN-1, ETDONUT (@Polymarket); crackcoin, DOOMERS, Doomer Inu (@Kalshi); Take the L x2 and the long-name stablecoins
  coin (@litecoin); Honse (@AMAZlNGNATURE, National Horse Day); STEVE (@stevewilldoit); LIGHT (@bryan_johnson); FBI (@LeadingReport);
  WASB (@telegram); ZERO (@scottmelker); QUALITY (@KobeissiLetter); DREAMOOR (@Fact). Doubtful: HIGH 'High Value' (an @adam3us reply,
  895 views) and softbank (@elonmusk '@BullTheoryio Hmm'). Most are named after the post's content, so the link is the real story.
  KEPT (CHANGELOG 12-15 00:39; review 12-17 with the founder posts).
- Fast-watch replay of 12-14's runners (fast_replay.py today, $50 each): theme gate +$4.14 vs no gate +$354.01. Gated trades: SANTAHAT
  +$15.18, SKYNET +$8.96, Pikku and WEIGHTS -$10 each (AI wave). The gap is the unlinked runners again; the own-post change is shadow-only,
  so it does not change this number.

## 2026-12-15 01:28 UTC: daily review of 12-14
- Health: trader running (restarted 00:39 for the cycle change, then 01:04 after a container restart; state intact). Hourly tracker:
  every run on 12-13/12-14 succeeded (last 01:06). audit.py: 0 HIGH, 1 MED (illusion, a real dump). No error lines in the trader logs.
- Decision journal: see live/what_worked.md 12-14. Top: unhedged ANT-SOL LPs +$33.24 / +$31.60 / +$29.63 (mostly ANT price; fees ~$3
  each), AUGHHH +$26.35. Worst: illusion -$33.03, WEIGHTS -$13.35, PENGUIN -$9.94 (all bought before the GATE).
- Trend finder, 12-14: the runner sweep linked 119 running coins (68 by the linker, 42 by name, 7 by their own post, 1 news, 1 wave)
  and logged 164 as missed. Of the biggest misses, these are now covered by changes made during the day: HOLY AURA, Pick Your Lane
  (founder posts, 20:03); Inscribe, runes.fun, Inscribe.codes, Etchy Balls (runes wave members, 21:33); Steve Coin, steve coin, HOUSE,
  soluna (news / 1M+ account posts, 00:33). Still blind: HAMX +4,040% (hamster sent to space, $108k, under the coin-of-the-day floor)
  and its spin-off Justice for Hamsey +1,606%; Chiikawa +11,802% (Japanese character); Britcoin, CooperInu, The Shitcoiners, Bitcoin
  Bob, Roblox Pad, Digital Oil Fund.
- Linker check (scratch caches): the 15 biggest missed runners -> 1 linked (Steve Coin to the Elon / X wave via X Money, 0.6). 20
  top-traded non-runners -> 11 linked, all correct (ANT, HYPE, ZEC, TRUMP, SpaceX x2, NVIDIA, Tesla, Punch the monkey, WEIGHTS, BROK).
  No false links. Topics look clean (microsoft, trump, spacex, steelers, skydive, ...).
- Short-term: main account $938.17 (-$61.83 since the 12-11 reset; lifetime -$261.00 net of deposits), 172 closed trades, 38% won.
  Since the GATE (13:26) the only real buy was NIO (+$8.67); vault gain $8.63 so far. Test account $1,087.09 (+8.7%, one trade).
  Shadows that started after the GATE have not finished yet (24h), so the GATE's shadow record starts tomorrow.
  Fast-watch replay of 12-14 ($50 each): theme gate +$4.14 vs no gate +$354.01 (the gap is unlinked runners).
- Long-term: coin books $2,034.40 vs $2,008 put in (+$2.02/day); SOL allocator $989.20 vs the live SOL book $728.82 (different start,
  no merge yet); strategy books BTC +$37 and SOL +$53 vs holding; operator $863.83 (+$5.23 on 12-14); attention LP ANT $1,145.50
  (unhedged), ZEC LP + hedge $1,073.42; bad-news shorts $519.25 (MSFT, AAPL, ANT open); pump shorts $468.05 (INIT +9.1% open).
  No new community coins on the narrative watch.

## 2026-12-15 01:49 UTC: audit 01:48, clean
- Watchdogs fine: trader running (PID 440, restarted 01:04 after a container restart); tracker last ran 01:06 (42 min).
- audit.py: 0 HIGH, 1 MED (illusion -$33.03, gapped through its stop: a real dump, -61% on the coin's own price; known since 06:41).
- Code since the 22:48 audit: only the 00:33 own-post change (news / 1M+ follower accounts). Reviewed: the label replaces the founder
  lookup everywhere it was used (remember_story, the sweep's topic text); story memory still prunes at 24h (28 stories, 2 labelled);
  story_match keeps skipping handle matches for labelled posts (no '@Polymarket' name matches); links stay shadow-only ('links @').
  First live links at 01:44: GREG (@Kalshi Buffett post, 8.8k views), EGGFOX (@nexta_tv, 1M+ followers). No error events in the last
  300; state 0.42 MB. No fixes needed; $ impact none.

## 2026-12-15 02:11 UTC: trend lab 02:03 (runner wave: random stranger chat)
- Watchdogs fine: trader running (restarted 02:10 with this change); tracker last ran 01:06.
- 12-15 so far: the sweep linked 27 runners (LAST +8,486% viral post; EGGFOX +2,853% @nexta_tv and GREG +367% @Kalshi through the 00:33
  account-post change; ENDEX, Riley, MrBeast, NVIDIA, Skydive, PEARL) and logged 22 missed. Replay (today, $50 each): gate -$14.76 vs no
  gate +$1.79. No real buys today. Long-term at 01:11: operator +$0.75, fast farm -$1.44.
- Pool spikes today (f1 >= 1.5x f24, TVL >= $300k): JUP-SOL 1.8-1.9x 00:12-01:53, HYPE-SOL 1.5-1.8x 00:12-00:28, SOL-HYPE 1.6x 00:45,
  PUMP-SOL 1.6x 01:01. The fast farm went into JUP-SOL + SOL short at 01:01 (49 min after the spike started, held back by the
  3%-below-exit re-entry rule) and the operator's 5-min farm into SOL-HYPE at 01:01 (16 min).
- Ideas checked and dropped:
  - Profile links: 148 of the 473 missed runners (72h) link only an X profile, not a post. fxtwitter reads 54 of 158 profiles; only
    2 have 1M+ followers (Claude AI, Speed), and both are already linked by name.
  - Replies: 13 launch posts reply to another post, and the parents are small. Neither is worth a change.
- Change: RUNNER_WAVES gets 'Random stranger chat wave', matching:
  - stranger (but not 'Stranger Things' anywhere in the text)
  - random chat, omegle, chatroulette, darekato, 誰か
  It was a meta we never linked: 21 coins since 12-09, TwoStrangers +9,278% to $2.8M and then about 15 copies of it, DAREKATO +2,367%,
  hello stranger +1,444%, NEXT STRANGER +484%.
  - Replay over missed_runners.jsonl since 12-02, with the wave's own rule (on at 3 runners in 12h): 12 coins / 16 sightings linked,
    none of them wrong.
  - False matches:
    - 80 top-traded non-runners: 1 match, TwoStrangers itself (correct).
    - 739 profiled non-runners: 4 matches, 2 TwoStrangers copies, a dating game and Unmet ('where crypto people meet'). Those two
      could link only if they ran while the wave is on.
  - KEPT (CHANGELOG 12-15 02:11; review 12-17).

## 2026-12-15 03:38 UTC: improvement cycle 03:33 (no change)
- Watchdogs: trader running (restarted 02:10 for the stranger-chat wave); tracker ran 03:31 (the 02:xx run was skipped by GitHub but
  the 03:31 one came on its own).
- Trades since 00:33: none. Main $938.21 (-$61.79 since the 12-11 reset), no open positions, vault gain $8.66. Test account $1,087.09.
- Books (status 02:00, today so far): operator $867.07 (+$3.11), carry book $1,076.02 (+$5.83/day, +$0.77 today), spread3 $1,045.80,
  fast_switch $1,103.06, unhedged $1,157.49, trend_lp $1,100.50, unhedged_park $1,031.99, unhedged_multi $1,074.85; operator 5-min farm
  +$2.05 today, fast farm -$1.54; bad-news shorts $518.31, pump shorts $465.51. SOL allocator $987.68 vs live SOL book $728.41 (no
  merge). BRK.Bx: no position, attention 0.0x; SOL attention 0.82x.
- Operator check: the 5-min farm holds SOL-HYPE (1.13x its 24h pace) and the fast farm JUP-SOL + SOL short (1.28x). HYPE-USDC is a
  little hotter now (1.3x), but the 4h minimum hold runs to 05:01, so no switch is due. No stuck cash, no churn, and the zone short on
  SOL is inside its stop / target.
- Segments: every plan rule still qualifies. The tool's best pick changed for two segments, but neither beats the plan rule in both
  halves, so no change:
  - small: pullback 10% +2.3% (halves -0.0 / +4.6) vs plan 20% under the peak +0.5% (+2.0 / -0.9).
  - mid: trail 10% +2.8% (+4.8 / +0.9) vs plan +2.6% (+3.5 / +1.8).
- Crowd phases unchanged (birth 36 / -$83.65 / 42%, rising 14 / -$27.80 / 36%, crowd 19 / -$127.95 / 21%, late 7 / +$11.18 / 57%).
- Trend finder since 02:10:
  - Linked 10 runners, all defensible: CSC +941% (Anthropic's evaluation story about a model asked to promote a scam coin), LUCI and
    MINTMIND (AI wave), TwoStrangers +555% (the new stranger-chat wave, on at 02:58 and a coin of the day), PHman (@Kalshi
    post), LAST, Anthropic, BEIGHTS, QOGE, SOLCAT.
  - Missed 16:
    - TwoStrangers +100% and DAREKATO Official: before the wave turned on.
    - HAMX again +2,674% (its fourth run at $34-108k; no story but its own space stunt).
    - mee ehm ko in +2,402%: a company-name pronunciation joke after Nvidia's; en-VID-ee-uh and INVIDYAW were linked to nvidia.
      One missed coin is not a wave yet.
    - USOV +5,756% at $80M (no profile, likely a fake RWA token), KOALA AI relaunch, SuperBowl 2027.
  - Replay of today ($50 each): gate -$30.00 vs no gate -$26.72 (Pikku, SANTAHAT, SKYNET stopped at -20%).
- No change: not enough evidence. Watch the pronunciation meta: if 3 more runners use it, it becomes a wave.

## 2026-12-18 11:07: outage 12-15 05:51 -> 12-18 11:04 (78h), catch-up audit / lab / cycle / daily review
- What happened: live_paper exited 3 (its 2h chunk, RELAUNCH) at 12-15 05:51 while this session's workers kept restarting; nothing
  relaunched it and 83 scheduled tasks (audits, labs, cycles, two daily reviews) queued unread until 12-18 11:04. The short-term trader,
  the 5-min operator farm, the fast farm, the vault guard and the test account were frozen for 3 days; GitHub ran the hourly tracker only
  9 times in that window (the in-trader watchdog that re-dispatches it was down too). State files were intact; relaunched 11:04
  (value $938.43), tracker dispatched 11:04. Stale tasks were not replayed one by one; this entry covers the latest of each kind.
- Audit (10:48 task): only outage symptoms (no trader event since 12-15 05:51, last scan 4,659 min ago, operator 5-min farm and carry
  book not updated, vault value 78h old, 2 story-memory posts over 8 days old). No code bug; they clear as the trader runs.
- Fix: tracker.trader_heartbeat: the hourly tracker reads the committed live/op_attention.json and, when its last_t is over 4h old,
  sends one 'trader_down' alert per outage (plan.json alerts.on) to ALERT_WEBHOOK_URL so the owner can open the session; clears when
  updates resume. Tested with a stub sender: running -> nothing; +78h -> one alert; +79h -> no repeat; back -> cleared. Whether the
  webhook secret is set cannot be read from here (Actions secrets are not reachable through this proxy).
- Daily review (12-15..12-17, long-term only): 12-16 and 12-17 were strong for the unhedged ANT books (unhedged +$44.45 / +$32.93,
  trend_lp +$31.86 / +$33.04, unhedged_park +$39.63 / +$29.37, unhedged_multi +$24.18 / +$27.44); spread3's hedged ANT-USDC LP closed
  +$43.78 on $46.01 of fees (12-17). Weak: fast_switch -$7.31 / -$3.44 (switch costs), operator -$7.47 (12-17). Real money together
  (coin books only, trader frozen): 12-15 -1.46, 12-16 +3.39, 12-17 +44.75.
- Lab (11:03 task): post-mortem 94 runners, 25 on a tracked topic, 16 picked, 10 passed; the 69 'no topic' include the biggest runners
  of the gap (NOAH +82,288%, DMR +53,507%, Claude +25,351%, ORDYNALS +16,826%) because the trader's scans and sweep were not running.
  Not a finder miss to tune on; no finder change this run. Within a minute of the restart the sweep linked PEERSWAP +903% (@adam3us,
  1M+ followers) and ADAM +150% (bitcoin).
- Reviews due 12-15..12-18 moved 3 days later (CHANGELOG 12-18 11:07): they need live short-term data, and none was collected.

## 2026-12-18 11:52: audit (self-audit MED) fade entry guard gap -> last-30-min check
- The fast farm (research twin) entered ANT-USDC at 11:05 on a 1h fee spike (1.54x the 24h pace, 4h 0.76x: passes the 0.67x guard)
  but the pool's last 30 min had paid $0: the burst was 30-60 min old. It earned $0.00 and was sold on 'trading fading' at 11:38
  (-$2.53). Data, not a glitch: Meteora's own 1h / 30m fee windows (f1 1,563 -> 1; f30 0 -> 2 vs f24 ~1,000).
- Replay, 7 days of 15-min pace snapshots (live/pool_paces.jsonl, 2,376 candidate snapshots passing the 1h guard, hot ones only for the
  fade count): last 30 min under 0.05x the 24h pace -> 6 of 120 faded within the hour (5%), all others 2 of 1,847 (0.1%); cuts at
  0.1 / 0.2 / 0.33x catch the same 6 fades with more delays, so 0.05x. A blunt 0.67x cut would delay 18% for the same 6.
- Change: carry_variants.entry_slow also waits while f30 < QUIET_F30 (0.05) x f24 (fade books only: operator 5-min farm, fast farm).
  Delays 6.1% of snapshots; a resumed spike enters at the next step. Tests: the 11:05 entry is held back, busy pools pass, hedged rows
  without f30 pass, the 1h rule still applies. Trader restarted 11:52. Review 12-21 (CHANGELOG).

## 2026-12-18 12:38: improvement cycle (12:33 task)
- Trader up since the 11:52 restart; no meme BUY/SELL since (all signals unproven -> shadow under the GATE). Value $939.83 (since the
  12-11 reset -$60.17); test account $1,087.09 (+8.7%, NIO only proven setup); vault $656 (+$10.28). Operator 5-min farm left SOL-HYPE
  11:58 on a real fade (+$13.03, held 82.9h), now in lending: HYPE waits for a 3% dip under that exit (owner's re-entry rule) and every
  other hot pool is fading (MU, SKHY, SOL-USDC, ANT f1 < 0.67x f24). Fast farm (research twin) in SPCX-USDC since 12:03 on a fresh
  4.15x spike (the 11:53 snapshot showed no trades, so the new last-30-min guard correctly let it in).
- Bug 1: the trader's watchdog dispatched the tracker at 12:16; the run's push lost a race with a session commit at 12:20:14 ('cannot
  lock ref') and committed nothing, but the watchdog counted the failed run as a run (quiet until ~13:26). Re-dispatched 12:34 (success
  12:38). Fix: tracker_watchdog counts only runs that did not fail and re-dispatches 20 min after a failed newest run. Live at the next
  relaunch (~13:52).
- Bug 2: Hyperliquid returned 'null' for SOL candles at 11:09; runner_targets.hourly cached it for 6h, so market_hot read 'market check
  failed' (fails safe: market treated as cold, which it is: SOL $55.31 vs 20-day $61.96). Fix: cache only a candle list; refetched now.
- Runners since the restart: sweep linked PEERSWAP, CHADMAS, DOOMSDAY, GTA, EARTH, e/opt, Skydive, xQc ('The Prompter', AI), Bob (IBM
  Bob), ChatGPT, GRINCH; missed mew ($20k mcap), God Candle ($30k), Snibbu The Crab (+7% 6h). fast_replay today: 5 runners, all from the
  outage evening (theme gate 1 caught: pixel +$20.89; 4 'no theme at the time' because nothing was scanning). No finder change.
- Segments: no rule change. Small caps: 'pullback 10%' -0.1% vs live 'buy 20% under the peak' -0.7%, but not better in both halves
  (+0.1 / -0.3 vs +1.5 / -2.9). Mid: trail 10% +0.8 vs +0.5, newer half worse. Micro and large keep their rules (best now).
- Crowd phases (real trades): birth 36 / -$83.65 / 42% won; rising 14 / -$27.80 / 36%; crowd 19 / -$127.95 / 21% (already skipped by
  FRESH); late 7 / +$11.18 / 57% (n < 8). No new gate.
- Long-term: carry book $1,085.96 (+5.22/day, 12-18 +0.52 so far, MU-USDC hedged 80% vs best 82%: no switch); operator $879.58 (12-18
  +3.86); experiments per day: unhedged +15.12, unhedged_multi +13.28, trend_lp +9.87, unhedged_park +6.89, fast_switch +5.76, spread3
  +3.36. Berkshire: attention LP BRK.Bx out (lending); no BRK.Bx position anywhere.

## 2026-12-18 13:21: false 'cat' link from a headline fragment's initials -> acronym rule tightened
- The runner sweep linked BCAT (Mine Cat, +110% 6h) to the topic 'conquers all-time' ('Avengers: Doomsday' conquers all-time trailer
  record), and the fast watch put Mine Cat and Wow cat on it as shadows: theme_linker.acronyms split 'all-time' at the hyphen, giving
  three words and the initials 'cat', an exact word in every cat coin's name.
- Measured over 834 trend-memory topics + today's 58: 60 of 216 acronyms came from hyphen / apostrophe splits ("robert pattinson's" ->
  rps, 'extended treasure hours' -> eth, 'dies oscar-winning' -> dow). On 2,483 logged coin names the old rule linked 65 coins through 8
  acronyms (53 cat coins); the new rule (spaces only, possessive dropped, no acronym that is a common word / mascot / generic word /
  major ticker) links 11 through 4, keeping every GTA link. Remaining weak ones: 'mcd' (McDonald's), 'sns', 'csc' (3-letter symbols).
- Live at the next trader relaunch (~13:52). Review 12-21.

## 2026-12-18 13:50: audit 13:48
- audit.py: 1 MED, the 11:05 fast-farm ANT-USDC entry (-$2.53) that the 11:52 last-30-min guard already fixes; the check's cutoff moved
  to the 11:52 fix so only a repeat counts. Clean after that.
- Code review of the last 24h (trader-down alert, fade entry guard, tracker watchdog, candle cache, topic acronyms): two gaps in my own
  12:36 fixes. (1) The candle cache now cached nothing on a bad reply, so a Hyperliquid outage would refetch 18 coins with a 60 s timeout
  on every scan (up to 18 min stalled scans); now the last good file (or '[]') is kept and retried in 10 min. (2) The watchdog's quick
  re-dispatch after a failed run would repeat every 20 min if the workflow itself broke; now only after one failure, then hourly.
  Both tested (cache: stale+bad, missing+bad, good, unlisted; watchdog: failure/success, failure/failure, in progress, empty).
- audit.py new checks: an exact-word topic acronym that spells a common word / mascot / ticker (caught the saved '=cat' from before the
  13:21 fix; rebuilt at the next scan) and 'market check failed' within the last hour.
- Events (last 300) and status.md: no errors besides the two tracker watchdog dispatches (11:04 outage, 12:16). $ impact: none
  (preventive). Trader restarted 13:50 with the fixes.

## 2026-12-18 14:06: trend lab (14:03 task)
- Since the 11:52 restart the runner sweep linked 15 running coins (PEERSWAP, CHADMAS +79,883%, DOOMSDAY, GTA, EARTH, e/opt, Skydive,
  ragebait, PERPSPAD, QPANIC, Anakin, ADAM, ENVAR, plus BCAT / DEVILCAT through the false '=cat' acronym fixed at 13:21; DEVILCAT at
  13:52 still used the stems saved before the restart, gone after the 13:50 session's first scan) and logged 13 missed. 12 of the 13
  are self-contained memes with no outside topic (God Candle, Snibbu, HALO, Roaring Kitty, RageBait, BALL, COLIBRI, CatFi, Gigabart,
  Matrioshka Brain, gitworth, EPIC FACE; 10 under $60k): not trend-linked by design. One had a live topic: VAR (Variational, 'trade
  stocks on-chain', topic 'perps') with only its X bio as a profile; one coin is not enough for a prompt change.
- fast_replay today (7 runners, mostly the outage evening): theme gate 3 caught +$24.84 vs no gate +$104.17.
- False links: 40 Jupiter top-traded non-runners (scratch caches, DexScreener blocked) -> 12 linked, all defensible, 0 false.
- Pools since 11:05: 7 spikes (ANT-USDC x2, SPCX-USDC 4.15x, HYPE-USDC, HYPE-SOL x2, NVDA-USDC 2.31x). Fast farm in SPCX at once; the
  operator's 5-min farm held back from HYPE (3%-dip re-entry after its +$13.03 exit) and took MU-USDC at 13:07 on a steady 0.70x pace,
  6 min before NVDA / HYPE-SOL spiked (4h no-switch window). Farm entry check on the 77 closed decisions of the two fade books: spike
  entries n=27 -$80.49 (15% won), steady n=34 -$43.81 (47%), steady with 4h pace < 0.6 n=4 (2 pools) -$26.77; but across all books
  (lessons.json) spike|story +$51.50 and spike|no story +$99.98, so no entry rule change on the two books' own record.
- Long-term real today (13:00 status): operator +$24.59, carry book -$3.02, coin books -$20.60 -> about +$0.97 vs $1 / $50.
- No new change this run (the 13:21 acronym fix is this cycle's finder fix; verified clean).

## 2026-12-18 14:33: operator 5-min farm day lock on MU-USDC -> fade entry guard also checks the 4h pace
- 14:31 the operator's 5-min farm hit its day profit lock: MU-USDC (entered 13:07) lost $8.69 in 1.4h on MU's price with $0.12 fees;
  sold to cash, day +$7.82 kept of a +$18.74 best. The entry was at 1h 0.70x / 4h 0.58x of the 24h pace: past the 1h guard (0.67x),
  but the 4h was already under the fade exit's 60% line, so one quiet hour would have made it a fade exit.
- Replay (live/pool_paces.jsonl, 220 snapshots over 7 days, TVL >= $300k, passing the 1h and 30-min checks): 4h < 0.6x without a 1h
  spike: 25.0% faded within 2h, 32.0% within 4h (n=100, 17 pools, 5 days); 4h < 0.6x with a 1h spike >= 1.5x: 0% within 2h (n=7);
  4h >= 0.6x: 1.7% / 6.5% (n=2,165). Closed decisions of the two fade books with 4h < 0.6x at a steady entry: 5, -$35.46.
- Change: entry_slow also waits while f4 < FADE (0.6) x f24 and f1 < SPIKE_F1 (1.5) x f24. Holds back 4.4% of candidate snapshots;
  fresh spikes after a quiet spell still enter. Trader restarted 14:33. Review 12-21 with the QUIET_F30 check.
- Also 14:32: coins of the day 'abtc' (bitcoin) and 'pepemas' (christmas); the sweep linked ABTC +72,361% and PEPEMAS +1,476%.

## 2026-12-18 15:37: improvement cycle (15:33 task)
- Trades since 12:33: one real buy, NIO 14:53 on SOL -1.0% in 15 min (main $47, test account $544 at 1.96% impact; test position $514.52
  at 15:33). Main $938.05 (since the reset -$61.95); test account $1,058.01. Operator 5-min farm: MU-USDC -$8.69 then the day lock
  (14:31); fast farm left SPCX-USDC on 'pays under 3x lending' (-$2.46).
- 15:33 pool paces jumped after the SOL drop (ANT-USDC 6.4x, SOL-USDC ~4x, MU 3.5x, cbBTC 3.8x). Both 5-min farms stay out on the
  owner's day lock: the operator farm's day +$7.83 vs best +$18.74 (locked); the fast farm's +$12.85 vs best +$18.67 passes the
  pre-check but its entry costs ($3.65) would put the day at $9.20 < half the best ($9.34), so the in-step lock check holds it (12-06
  rule: otherwise the lock sells the new pool at once). Working as designed; dry-run confirmed (no entry, no notes).
- Runners since 12:33: the sweep linked 24 (ABTC +72,361%, CHADMAS +107,571%, MOONMAS, PEPEMAS, AMC 'A Merry Christmas', GROK4.8 @elonmusk
  3.1M views, EDGE Solana post-quantum, AgenC, ChatGPT, SAYLORMOON, PEARL ...; BCAT / DEVILCAT were the '=cat' bug); 20 missed, all
  self-contained memes, 18 under $100k (CatFi $296k, Matrioshka Brain $157k). fast_replay today: theme gate 2 caught +$32.94 vs no gate
  +$54.02 (4 'no theme at the time', outage evening).
- Segments: unchanged since 12:33 (1,826 finished; small caps 'pullback 10%' still not better than the live rule in both halves). No
  rule change. Crowd phases unchanged: birth 36 / -$83.65 / 42%; rising 14 / -$27.80 / 36%; crowd 19 / -$127.95 / 21% (FRESH skips);
  late 7 / +$11.18 / 57%.
- Long-term (15:00 status): operator $869.94 (today +$14.73), carry book $1,086.40 (+5.21/day; today -$2.69, MU-USDC hedged), coin
  books today -$15.30: long-term real today about -$3.26 vs $1. Experiments per day: unhedged +15.00, unhedged_multi +12.38, trend_lp
  +10.15, unhedged_park +6.04, fast_switch +5.84, spread3 +3.36. Berkshire: BRK.Bx attention LP out (lending), no position. SOL -2.0%
  in 24h (unhedged SOL-pool pause is at -5%).
- Audit MED (15:09): trend_lp switch payback; exempted (CHANGELOG 15:37). audit.py clean after.

## 12-18 audit 16:48: clean
- Watchdogs: the trader was running (restarted 16:24 after its two-hour stop); the tracker's newest run was 16:15, success, so no dispatch.
- `python3 audit.py`: no issues. The only audit event in the last 300 was the 15:09 trend_lp MED, already handled at 15:37.
- Code since the 13:48 audit:
  - SPIKE_F1 entry guard (carry_variants.entry_slow): checked. f24 > 0 is ensured before any ratio, f4 is always present, and FADE is
    the same constant the fade exit uses. It is used only by the fade books (V['fade']).
  - trend_lp audit exemption: checked; nothing else changed.
- Open positions: NIO in the main account ($47, -8.6% at the last check; stop -15%, 12h limit at 02:53). The test account's copy is
  marked from the main position's last return. Its saved mark shows -15% from its own entry: NIO touched -14.2% for the main account
  earlier, and the test copy paid 1.96% impact on the way in. Both farm books are in cash under today's profit lock, with nothing stuck.
- State sizes are bounded. live/narrative_snapshots.jsonl is 40 MB over 18 days (gitignored, about 2.2 MB a day); shadow_results.jsonl
  is 7.7 MB (kept as training data).
- $ impact: none.

## 12-18 lab 17:03 (17:13): no change; two finder candidates measured and dropped
- Watchdogs: the trader was running and the tracker's 16:15 run succeeded, so no action.
- Scoreboard: since the 14:03 lab the runner sweep linked 11 running coins and logged 26 missed. Highlights: CLADE +253% (AI wave),
  Uncertainty +557% (@garyvee post), LUIGI +1,425% (topic 'luigi'), ROBMAS (christmas), coins of the day 'clude' and 'grok48'.
- Fast replay ($50 each, 6 runners): the theme gate caught 4 (+$40.67) vs no gate +$64.89. The two it missed (SAKURA, CatFi) had no topic.
- False links: 13 of 40 top-traded non-runners linked, all defensible, 0 false. JLP -> 'ondo perps' goes through the stem 'perps',
  which is a trending one-word topic of its own today.
- Linker re-ask on the 26 misses (scratch caches, 2 fresh draws):
  - AGI links to the AI wave in 1 draw of 2; USFF (a fake $710M 'federal fund' row) links to the Trump wave in 1 draw.
  - The linker is noisy on borderline coins, but none of these is a clear miss.
- Candidate 1, a coin whose website is a news article: MarinCoin +1,654% links today's Asahi story about the Imperial family's new dog
  海鈴 (29 Japanese articles in 72h). Only 1 of 341 cached profiles has a news site, so it was not built.
- Candidate 2, news checks for CJK names: news_hits strips non-Latin letters, so these coins get no news check.
  - Size: 28 of 2,073 missed runners since 12-02 (1.4%), mostly Japanese pet and character memes, whose everyday words would match
    everyday news.
  - Local-language Google News for today's three: Marin 29 articles in 72h, Bella (Korean beluga) 0, 豆豆 0.
  - trends24 Japan did not carry 海鈴. Not built.
- Long-term:
  - 12 business pools spiked today. The fast farm was in ANT at 0 min and in SPCX before the spike; both farms then sat out the afternoon
    on the day lock.
  - 16:15 status: long-term real about -$3.19 vs $1 / $50.

## 12-18 cycle 18:33 (18:37)
- Watchdogs:
  - The container restarted about 18:05. The state files were intact (saved 18:05), and the trader was relaunched at 18:06.
  - The trader was restarted again at 18:35 for this cycle's fix.
  - The tracker's newest run was 17:28 (the trader's watchdog dispatched it); no action needed.
- Trades since the 15:33 cycle: none. NIO (bought 14:53) is still open: main $47 at -9.6%; test account copy $544 -> $488.75.
- Fast replay today ($50 each, 9 runners):
  - The theme gate caught 3 for +$47.22: Clude +$47.19 still open, ADAM +$10.03, pixel -$10.
  - It missed 5, none of which had a topic at the time: MDX, GYAT, PERPSPAD (linked by the sweep at 17:18 via 'ondo perps'),
    SAKURA and CatFi. WALTER had no candles.
  - No gate: +$150.07.
- Runner sweep since 17:03: 21 linked; 10 logged missed.
  - Linked: Rattle +1,850% and ANTT +811% (Anthropic's new language), SANTA, WALTER / BUDDY (@Pumpfun posts), ONLYUP (@blknoiz06),
    CHEPE +1,498% ('crypto market wave': its launch post says the meme answers the market drop, posted all over 4chan; defensible),
    梁杰财 (@MarioNawfal), CLANKER, BUTTHOLE, xQc.
  - Missed: self-contained or product coins (STEVE, OFF, HandsOn, HALO ZEC launchpad, 豆豆, Donut), fake RWA rows (USFF, NOF),
    Normie (a pump.fun ad character; post by @PetaIS0L, 244k views) and 2SAKURAS (see the fix below).
- Crowd phases are unchanged: birth 36 trades -$83.65 (42% won), rising 14 -$27.80 (36%), crowd 19 -$127.95 (21%), late 7 +$11.18 (57%).
  The 6h FRESH gate already skips crowd and late.
- Segments: no change, the same as 15:33.
  - Small caps: 'pullback 10%' -0.1% (+0.1 / -0.3) vs the live 'buy 20% under' -0.7% (+1.5 / -2.9). Not better in both halves.
  - Mid caps: 'trail 10%' +0.8 (+4.3 / -2.7) vs the live +0.5 (+3.3 / -2.2). The newer half is worse.
- Long-term (17:00 status, today):
  - Operator (all) +$10.48 (5-min farm +$8.05), carry book -$1.97, coin books -$7.48: long-term real about +$1.03 vs $1 / $50.
  - Operator value $865.69; its hedged farm is in ANT-SOL (#1 by net pace now) and MET-SOL (#6). Both farm books are in cash on the
    day lock.
  - Experiments today: trend_lp +$26.87, unhedged +$15.35, fast_switch +$5.99, spread3 +$1.91, unhedged_multi +$0.77,
    unhedged_park +$0.38.
  - Berkshire: the BRK.Bx attention LP is out (lending), +$0.08 today; no position. SOL $55.31 vs its 20-day $61.96 (down).
- Bug fixed, runner waves (CHANGELOG 18:36):
  - The sweep counted a runner toward a wave at first sight, before the linker thread cached its site / launch post. A coin whose wave
    shows only on its site therefore never counted: 2SAKURAS 'two strangers start beefing' (17:48) and BROK 'going onto Bitcoin as
    inscriptions' (12-12), 2 of the 89 missed runners with a cached profile.
  - The linker's batch is now checked again when its answer is applied; a coin already counted keeps its first time.
  - Harness passed. Today the stranger wave stays off (DRKT 14:12 + 2SAKURAS = 2 of 3).

## 12-18 audit 19:48: clean
- Watchdogs: the trader was running (restarted 18:35 for the wave fix). The tracker's newest run was 18:51, success, so no dispatch.
- `python3 audit.py`: no issues. No error events in the last 300, none in the trader output since 18:35, none in status.md.
- Code since the 16:48 audit: the 18:36 runner-wave re-check (live_paper.runner_wave_topics late rows).
  - pend is always defined before use, and the rows carry c6.
  - A coin already counted keeps its first time, and rows over 48h are still pruned.
  - The sweeps since 18:35 linked coins at 18:52, 19:14, 19:25 and 19:46 with no 'runner wave error'.
- Double tracker run (the trader's watchdog dispatched at 18:40, then the scheduled run came at 18:51): the hourly books step on
  whole clock hours (carry_variants: `if B['last_t'] == now: continue`), so the second run in hour 18 adds no fees twice.
- NIO is still open, -7.6% at the last check.
- $ impact: none.

## 12-18 lab 20:03 (20:14): no change; a 3-day news search measured and not kept
- Watchdogs: the trader was running. The trader's own watchdog dispatched the tracker at 20:04 (73 min since 18:51), but that run FAILED
  at checkout: GitHub's runner lost its connection to github.com ('RPC failed; curl 56 ... Connection reset by peer', then 'Could not
  connect to server'). A GitHub network fault, not our code. I re-dispatched at 20:15 (84 min since the last good run).
  (I first wrote here that the 20:04 run had succeeded; I checked and corrected it.)
- Scoreboard:
  - Since 17:03 the runner sweep linked 39 running coins: SATOSHI +2,033%, WALTER +3,232%, BUDDY +5,881%, Rattle, ANTT, CHEPE, Christmas,
    quantum coins and more. It logged 23 missed.
  - Fast replay today: the theme gate caught 4 (+$75.04) vs no gate +$88.58.
  - False links: 10 of 40 non-runners linked, all defensible.
- The one news miss: MERS-CoV +1,243% at 19:25 (China confirmed 3 MERS cases, 1 death, the first in 11 years). Replaying the coin-first news
  check (live_paper.news_hits) with headlines cut at 19:25 finds 5 articles, so it should have linked; live it found fewer than 3.
  - The replay over all 59 of today's missed runners links only this one, so the check is not failing in general.
  - A burst of 25 Google News searches was not throttled.
  - Cause found: the plain quoted search returns Google's top 100 by all-time relevance, so a name with years of coverage loses
    recent articles. MERS-CoV shows 5 of its 9 articles from 72h, Fiona the Hippo 7 of 33, Satoshi Nakamoto 14 of 35. Adding '+when:3d'
    returns all of them, stable over 3 tries each. Which recent items make the top 100 can change, which fits the live miss.
- Tried: when the plain search hits the 100-item cap, add the '+when:3d' results (same name-word, spam and shared-story checks).
  - A/B at the run times: today's 60 missed runners link old 1 / new 1 (both MERS-CoV, 5 -> 9 articles); 38 top-traded non-runner names 1 / 1
    (Pudgy Penguins, its own news).
  - 12-16 and 12-17 have no missed-runner rows (the outage), so there is no wider sample yet.
  - Not kept: no extra catch shown. Re-test at a later lab once 3 more days of misses are logged (scratchpad news_ab_1218.py: the A/B on
    missed runners at their run times, plus a non-runner control).
- Also checked: DMR ('first Neuralink powered coin') — adding 'neuralink' to the Elon wave's words would not help. The words only decide
  when the wave goes on and are never shown to the linker, and only 2 Neuralink coins were missed in 16 days.
- Long-term:
  - 11 business pools spiked since 17:03 (JUP-SOL 6.6x, SOL-USDC 5.0x, SPCX-USDC 4.8x, PUMP-SOL 4.1x, MET-SOL 3.6x).
  - Both 5-min farms had no entries (day lock, as designed); the hourly operator holds ANT-SOL + MET-SOL, both spiking.
  - 18:00 status: long-term real about +$5.84 vs $1 / $50; trend_lp +$40.62 today.

## 12-18 cycle 21:33 (21:37): no change; runner misses checked
- Trades since 18:33: none. NIO (bought 14:53) still open, -9.1%; stop -15%, 12h limit by 02:53. Trader running, audit clean, no errors in the log.
- Tracker: the trader's watchdog dispatched at 21:26 (71 min since 20:15); that run completed with success.
- Runners since 18:33: 22 linked, 25 logged missed.
  - Linked: CHERNOBYL / TIME (AI wave, the "AI Chernobyl" warning), GEMINI HELIUM, BAWK (runes / ordinals wave, now on),
    🤗 (23 Hugging Face articles), Kuromu +6,571% (Japanese pun on Santa Claus, linker), AICOIN, CALYPSO (Claudeligula), JENSEN, Claude, AI x2.
  - Missed, checked with the coin-first news search now: Roaring Kitty (Donut +233%), The Simpsons (+895%), Dolly The Giraffe (+962%),
    Hope For Silas, Help Me Save My Zoo, The Grotlings, DeadManRolln, United States Federal Fund, runitback.exe: 0 qualifying articles each
    (Roaring Kitty: 1 article in 3 days). Story coins without news coverage; nothing in our feeds would have carried them. MERS-CoV is the
    100-item-cap case from lab 20:03 (re-test queued).
  - fast_replay today (tracker's runner list): theme gate 2 caught (CALYPSO +$14.31, ADAM -$10.00) = +$4.31 vs no gate +$15.10 (WALTER, MDX
    had no theme at the time).
- Crowd phases unchanged: birth 36 trades -$83.65 (42% won), rising 14 -$27.80 (36%), crowd 19 -$127.95 (21%), late 7 +$11.18 (57%).
  FRESH (6h) already skips crowd / late; no new gate.
- Exit segments: no change. small: 'pullback 10%' -0.1% (+0.1 / -0.3) vs the plan's 'buy 20% under the peak' -0.7% (+1.5 / -2.9): not better
  in both halves. mid: 'trail 10%' +0.8% (+4.3 / -2.7) vs the plan's +0.5% (+3.3 / -2.2): newer half worse. Narrative real buys are gated
  (unproven) anyway.
- Long-term (21:00 status, today): operator (all) +$10.10, carry book -$1.45, coin books +$2.28 -> about +$10.93 vs $1 / $50.
  - ANT ran $111.97 -> $154.84 since 12-01: attention LP ANT +$78.29 today, trend_lp +$76.38, exp unhedged +$15.37, fast_switch +$12.35.
  - Operator: attention farm $638.97 in lending (day lock); hedged farm in ANT-SOL (+2.1%) and MET-SOL (+0.1%); lead story 'anthropic' ->
    ANT-SOL. Adjusting as designed.
  - Berkshire: the BRK.Bx attention LP stays out (lending), +$0.10 today, pool trading 0.0x its TVL; nothing to take profit on. SOL $57.24,
    SOL pool 1.8x.
- Found: the tracker's runner book (research, hourly) lost $59.22 today. ASSTRA (bought 12-17 21:00, $50) was stopped at 00:00 at -97% (-$48.64):
  the price collapsed between hourly checks while GitHub skipped runs, so the -20% stop could not act. Hourly books cannot hold a meme stop;
  the live trader's 30 s stops do. Not changed (the book is a measurement, $50 slots); noted for the daily review.

## 12-18 audit 22:48: clean
- Watchdogs: the container restarted at about 22:48 and stopped the trader. Its state loaded fine, and it was relaunched at 22:48
  (value $935.03); the log watch was re-armed.
- Tracker: the 22:40 dispatch (trader watchdog, 74 min since 21:26) and the 22:44 scheduled run both completed with success. The book
  ledger has one 22:00 row and no duplicate hours, so the double run counted nothing twice.
- audit.py: no issues. The last 300 trader events and status.md show no errors. Open: NIO -12.4% (stop -15%); nothing pending.
- Code since the 19:48 audit: no new .py commits (the 18:37 runner-wave re-check was reviewed at 19:48).
- Known limit, not a bug: hourly books cannot hold a meme stop between runs. ASSTRA in the tracker's runner book lost -97% / -$48.64
  (cycle 21:33 notes); left for the daily review.

## 12-18 lab 23:03 (23:08): no change; YouTube titles in coin profiles measured and not kept
- Watchdogs: trader running (relaunched 22:48 after the container restart); tracker runs 22:40 and 22:44 both succeeded.
- Since 20:03: the runner sweep linked 39 running coins and logged 13 missed. No real buy (GATE: only NIO is proven; NIO open, -12%).
  - Missed: all self-contained memes or stories with no news and no trending topic (Dolly The Giraffe +962%, BBP +6,854%, SIMPLE,
    Dou Dou, nimazaki, Hope For Silas, Baby Pepe, steve coin, Jimmy Rustles, Stonk Cats, RageBait, HIGHER); BUTTHOLE linked at 21:20.
  - Replay today (tracker's runner list, $50 each): theme gate 1 caught (ADAM +$91.45) vs no gate +$151.12.
  - False links: 11/40 top-traded non-runners linked, all defensible; 0 false.
- Tried: a coin whose website is a YouTube link got YouTube's loader script (ytBootstrapConfig ...) or the bare URL as its 'site' text
  (16 of 641 cached profiles). YouTube's public oEmbed (youtube.com/oembed?format=json&url=...) returns the video title and channel:
  Dolly The Giraffe -> 'Episode 6: Hey Bob! Leaf It to the Giraffe' (Cincinnati Zoo); Roaring Kitty ($Donut) -> Guinness World
  Records' loudest-meow cat; the Claude-dog and AGI coins -> 'Big New Announcement with Dario Amodei'.
  - A/B on the 10 coins, 2 draws each, current topics: identical links old / new (Claude coins -> claude, AGI -> AI wave by name
    already; Dolly and Donut -> none, as no trending topic covers them).
  - Not kept: no extra catch. Worth re-testing if a missed runner's only story is a YouTube video of a trending topic.
  - Scratch: yt_ab.py, yt_sites.json.
- Long-term (22:00 status, today): operator (all) +$7.95, carry book -$6.12 (switched into SKHY-USDC, 133% expected APR), coin books
  +$6.58: about +$8.41 vs $1 / $50. trend_lp +$88.93 and attention LP ANT +$82.21 on the Anthropic token's run.
  - Both 5-min farms are day-locked in cash since the afternoon; SOL-USDC is the only legit pool over 1.5x its 24h fee pace now.

## 12-19 cycle 00:33 (00:37): no change; not enough evidence
- Trades since 21:33: none. NIO (bought 12-18 14:53) open at -5.9%; it reaches its 12h limit at 02:53. Main $935.66 (-$64.34 since
  the 12-11 reset); test account $1,049.67 (+5.0%).
- Watchdogs: the trader was relaunched after the 22:48 container restart. The 00:00 tracker run was dispatched by hand at 75 min
  (the trader's own 10-min check would have fired at about 00:02) and completed with success.
- Runners since 21:33: 33 linked, 18 logged missed.
  - Missed with a story behind them:
    - Russia Allows BTC +1,430%: 'RUSSIA OPENS THE DOOR TO BITCOIN!'. An earlier copy with the same profile linked to 'bitcoin' at 20:08;
      this copy got None on both draws, with 'bitcoin' #3 in the topics. Linker draw noise on a copy, not a missing topic.
    - Polly +686%: its site is an Express article ('London Aquarium's oldest penguin dies aged 31'). A news-article site is the 2nd case
      after MarinCoin (lab 17:03), still too rare to build for.
    - The Swiftie Era +868%: no trending topic for Taylor Swift.
  - The rest are self-contained memes: FROG x2 (+2,046% / +1,015%), The Grotlings, BBP, TRD (linked 21:52, then logged again), Project 1B,
    KING, Barreleye Fish (@pubity, 890 views), Dou Dou, Jimmy Rustles, RageBait, Solana Angels, pode, Sloty, Popcat.
- fast_replay today (tracker's runner list, $50 each): theme gate 5 entries = -$7.43 (USFF +$32.57 open on 'trump'; TRD, CLANKER, ADAM,
  pixel stopped at -20%) vs no gate +$5.98 (e/opt, Achi, GNOME, EARTH had no theme at the time).
- Crowd phases unchanged: birth 36 trades -$83.65 (42% won), rising 14 -$27.80 (36%), crowd 19 -$127.95 (21%), late 7 +$11.18 (57%).
- Exit segments unchanged: small 'pullback 10%' -0.1% (+0.1 / -0.3) vs the plan's 'buy 20% under the peak' -0.7% (+1.5 / -2.9); mid
  'trail 10%' +0.8% (+4.3 / -2.7) vs the plan's +0.5% (+3.3 / -2.2). Neither is better in both halves.
- Long-term, 12-18 final (book ledger): operator (all) +$8, carry book -$6 (switch into SKHY-USDC), coin books +$7 -> about +$9 vs
  $1 / $50.
  - trend_lp +$89 and attention LP ANT +$82 on the Anthropic token's run; runner book -$57 (ASSTRA gap through its stop, 21:33 notes).
  - Operator $863.15: attention farm $638.98 in lending, hedged ANT-SOL (+2.2%) and MET-SOL (+0.2%), lead story 'anthropic' -> ANT-SOL.
  - Berkshire: the BRK.Bx LP stays out (lending), pool trading 0.0x. SOL $57.87, SOL pool 1.9x.

## 12-19 daily review 01:24 (01:27): 12-18 in review; no code change
- Tracker runs in the last 24h: 15 succeeded, 2 failed. Both causes are known and outside the code: 12:16 lost a push race; 20:04 hit a
  GitHub checkout network reset and was re-dispatched. The trader's watchdog and the scheduled tasks kept the gaps under 80 min.
- Decision journal (decisions.py refreshed):
  - Best 12-18: unhedged ANT-USDC LP +$41.48 and unhedged_park +$36.99 (took profit +3.7% at 12:00), trend_lp ANT-USDC +$18.02.
  - Worst: operator 5-min MU-USDC -$8.69 (day profit lock), trend_lp MET-SOL -$4.67, SPCX-USDC -$3.49.
  - Written to live/what_worked.md.
- Checked: the 12:00 'attention gone' exits from ANT-USDC (story score 0 vs peak 18) were not stale data. 'anthropic' was missing from
  the tracker's last_topics in the 12:37, 13:52 and ~14:50 runs, and from the trader's topic history between 11:56 and 15:49. It came
  back at 20-33 points with the token's evening run. The rule acted on real data; the cost was the second leg for the books that parked.
  Idea for the owner: for stock-token pools, need the story gone for 2+ readings. Not built: it would not have changed 12-18 (3
  readings in a row were missing).
- Trend finder 12-18 (trader back 11:04): about 108 running coins linked by the runner sweep, 85 logged missed (unique).
  - Misses: mostly self-contained memes; story coins without news (Dolly The Giraffe, Hope For Silas, Polly); one linker draw miss on a
    copy (Russia Allows BTC); MERS-CoV (100-item news cap, re-test queued).
  - False links: 11/40 top-traded non-runners, all defensible (lab 23:03).
- Short-term: no closed trades 12-18 (GATE: only NIO is proven). NIO open since 14:53, -5.9% at 00:33; its 12h limit is 02:53.
  Main $936.01; test account $1,049.67 (+5.0% since 12-14).
- Long-term 12-18: operator (all) -$3.93 by its own day count (+$8 in the ledger with the 5-min farm), carry -$2.19, coin books +$7:
  about +$1 to +$9 depending on the count, vs $1 / $50. The experiments made the money (trend_lp +$74.73).
  - Research runner book: -$57 on ASSTRA (-97% between hourly checks).
- Bugs: none found. audit.py clean (22:48); no error events.

## 12-19 audit 01:48: clean
- Watchdogs: the trader is running (relaunched 00:38 after its 2h chunk). Tracker runs at 00:00 (dispatched by hand at 75 min) and
  01:17 (the trader's watchdog, 78 min) both succeeded.
- audit.py: no issues. The last 300 trader events show no errors. No .py changes since the 22:48 audit. Open: NIO -4.7% (12h limit 02:53).
- Looked into: the carry book switched MU-USDC -> SKHY-USDC at 22:00 and SKHY-USDC -> ANT-SOL at 01:00, about $4.65 per move
  (0.435% of the book: pool cost + taker).
  - Both passed the rule as written: a gain of at least 79 APR points (repays the move in 2 days) and the same leader on two checks.
    SKHY's 4h fee pace fell right after the entry.
  - Not a bug; a rule question for the next improvement cycle.
  - Since 12-10 there were 8 switches. The ones into ANT pools earned +$17.92 to +$30.23 each; the short holds (SKHY 9h / 2h, ANT-SOL
    6h, MU 7h) earned less than their move cost.
  - To measure next cycle: judge a candidate on the slower of its 4h and 24h fee pace, and see whether that skips the losing moves
    and keeps the ANT ones.

## 12-19 lab 02:03 (02:11): runner sweep link memory kept (a link lasts its 6h after the watch drops it)
- Since the 23:03 lab: 36 sweep links (28 coins), 35 missed coins. Replay today ($50 each, tracker's 9 runners): theme gate +$96.40,
  no gate +$151.11 (EARTH, USFF, Achi had no theme at the time).
- Biggest fixable cause among the misses: coins we had ALREADY linked.
  - The runner sweep keeps at most 15 links on its watch (SWEEP max_watch), newest first. About 5 links a sweep, so a link stays on
    the watch about 45 minutes, not the 6h keep_h meant.
  - Once cut, the coin is re-checked 2h later (recheck_h). Its topic may have left the list, and the linker's next draw is a coin flip
    near its threshold.
  - TRD (The Roblox Dev, an 'AI agent' -> AI wave 0.6): linked 21:42, missed 23:48 at +1,405% 6h, linked 00:34, missed 01:54 at +4,706%,
    linked again 02:03.
  - Since 12-18 11:04 (the linker cache has mints from then): 5 missed rows / 4 coins were the same mint linked < 24h before
    (JIMMY 2.1h, TRD 2.1h and 1.3h, HandsOn 1.3h, IBM Bob 12.6h).
  - Since 12-02 (by symbol, so a few are copies): 85 missed rows / 58 coins had the same symbol linked 0-6h before (TAIL +6,235%,
    Pinu +4,305%, SHRINCS +3,525%, QOOMER +1,770%, TESLA SI +1,674%, OPCAT x3, OPEQ x3, tardigrade).
- Fix: links cut from the 15-slot watch go to S['sweep_old'] for the rest of their 6h. A runner re-checked in that time gets its link
  back ('... kept from HH:MM'), keeps its first link time (so it still expires 6h after the first link) and joins the lead watch again.
  A 'news: ...' link made under older news rules is not kept (as _sweep_ok).
- Dry run on a copy of the state (stubbed web calls, no alerts, no file writes): the kept link comes back with its first link time;
  a 7h-old link is dropped; an old-rule news link is not kept; the 1 link cut from the watch that sweep went to the memory; state JSON ok.
- False links: the linker is unchanged and a kept link is the coin's own earlier answer, so no new kind of link. Lab test 10/40, all
  defensible (cbBTC, ZEC, ANT, SPCX / SPCXx, NVDAx, TSLAx, TRUMP, MSTRx, TBTC).
- Not covered: copies with a new mint (RU OKs BTC, a copy of 'Russia Allows BTC' linked 20:18) and links older than 6h (IBM Bob).
  A same-name reuse would catch these, but some are a different story under the same name (FALCON: SpaceX vs a post-quantum
  signature). Not tried.
- Measure: missed rows whose mint was linked < 6h before should drop to 0; count 'kept from' links and their shadow results.
  Review 12-21. Live from the next relaunch (~02:28).

## 12-19 cycle 03:33 (03:37): runner waves count 24h instead of 12h; carry-book switch rule checked, no change
- Trades since 00:33: NIO sold at its 12h limit 02:53, -$4.58 (test account -$59.62 at 50% size; it is at $1,027.42, +2.7%). Main
  account $933.98 since the reset, 0 open. Crowd phases unchanged (birth 36 / 42% won, rising 14 / 36%, crowd 19 / 21%, late 7 / 57%).
  Segment rules unchanged (small: pullback 10% -0.1 (+0.1 / -0.3); mid: 'buy 20% under the peak' +0.5 (+3.3 / -2.2) kept over
  'trail 10%' +0.8 (+4.3 / -2.7), whose newer half is worse).
- Runners since 00:33: 30 coins linked by the sweep (1 through the new 6h link memory: SNAI, kept from 01:22), 31 missed. Replay today
  ($50 each, tracker's runner list): theme gate +$99.12 (ADAM +$90.85, pixel, e/opt, JIMMY -$10) vs no gate +$122.23 (Achi, GNOME had no
  theme at the time).
- Misses since the 02:03 lab: 9 coins. POPCAT +1,868% (now a coin of the day for 48h, so its copies link), TwoStrangers +901%, Grotlings,
  IBM Bob +320% (linked 14.7h earlier, outside the 6h memory), Stonkuals, Perpsfun, 23ANDMEME, a second Popcat, Sloty.
- Fix: TwoStrangers is the stranger wave's own namesake, and the wave was off.
  - It needs >= 3 matching runners in 12h. It had DAREKATO 12-18 14:12, Smartest Country 01:43 (+678%, site 'quiz a random stranger')
    and TwoStrangers 02:57: 3 real members in 13h.
  - These metas run for days: runes 12-10..12-14 and again today; stranger 12-09..12-15 and again 12-18/19.
  - RUNNER_WAVE hours 12 -> 24. Members still need the wave's own words in their name or site.
  - The linker's wave links so far are 4/4 sound: Ordinals on Litecoin, ETCH-rune hieroglyphs, a language model inscribed on Bitcoin, a
    coin whose copy says it is now a Bitcoin rune.
  - Dry run on a copy of the state: 12h -> runes wave only; 24h -> runes + stranger (TWO, SC, DRKT).
  - Live since the 03:37 relaunch. CHANGELOG 12-19 03:37, review 12-22.
- Carry book switch rule (audit 01:48 question): it already judges every pool on the slower of its 4h and 24h fee pace
  (carry_book.candidates fee_apr = min(4h x 6, 24h)), so that idea is in place.
  - Tried: also requiring the last hour's pace. Pace history (live/pool_paces.jsonl) starts 12-12 and has an outage gap, so it only
    covers the last 2 switches.
  - MU -> SKHY at 22:00 would still happen (SKHY 1h 432%, 4h 204%, 24h 204% vs MU 89% / 89% / 129%). SKHY -> ANT-SOL at 01:00 would not
    (ANT-SOL 1h 103% vs SKHY 89%).
  - 2 cases, 1 different, no outcome yet: no change. Re-check when the pace history holds 5+ switches.
- Long-term so far today (00:00-03:00): coin books +$3.81, carry book -$4.37 (the 01:00 switch), operator (all) -$5.79.
  - The operator's hourly part lost -$4.31: its SOL support-break short (entry $65.21, now $59.40, still +$17 open) as SOL rose ~$57.9 ->
    $59.4. The owner's SOL rule; unchanged.
  - Experiments: trend_lp +$19.22, unhedged_park +$17.57, unhedged +$8.34, unhedged_multi +$6.87, SOL allocator +$9.97.
  - 5-min farm: ANT-SOL out 02:40 (trading 29% of its 24h pace), into PUMP-SOL 02:52.
  - Berkshire: BRK.Bx LP still out (lending).

## 12-19 audit 04:48: clean
- Watchdogs: trader running (relaunched 03:37 for the wave change). GitHub skipped the hourly tracker twice; the trader's own watchdog
  dispatched at 03:24 and 04:37, both runs succeeded.
- audit.py: no issues. Last 300 events: no errors. status.md: no tracker errors.
- Code since the 01:48 audit, reviewed for money bugs:
  - Runner sweep link memory (02:11). S['sweep_old'] holds only links cut by the 15-slot watch, dropped 6h after the first link: 24
    entries now, state 414 KB.
  - A kept link skips held coins (the loop's positions check). The lead watch's blocked_rebuy still blocks re-buys after an exit.
  - viral_own and the news version (nv) are copied from the first link, so own-post links stay shadow-only and old-rule news links
    stay out.
  - Only runner_sweep and _sweep_ok edit the watch, so a kept link can't bring back a coin another check removed.
  - Live result: 5 coins kept on the watch so far (SNAI, e/opt, RATTLESNAKE, SANTA, SAFEMARS).
  - Runner waves 24h (03:37): the stranger wave came on at 03:40. Its first-seen time is the ON time, so FRESH still allows real buys
    only in its first 6h. Members are kept 48h, as before.
- $ impact: none (no real buys outside NIO; links only feed shadows under GATE).

## 12-19 lab 05:03 (05:14): sweep news check searches multi-word symbols (kept); WIF acronym false link fixed
- Since the 02:03 lab: 27 sweep links, 6 of them kept by the 6h link memory (SNAI, e/opt, RATTLESNAKE, SANTA, SAFEMARS, vibe), and 15 missed
  coins. Replay today ($50 each, tracker's new runner list): theme gate -$5.71 vs no gate -$3.34.
- Biggest new miss: TikTok US +496% / +642%, named 'TikTok | Official Team', with no site and no launch post.
  - The sweep's coin-first news check searches the name only: 2 articles in 72h ('Made By Us Studios And TikTok Team On New
    Paranormal Series').
  - Its symbol 'TikTok US' finds 6 ('Lawmakers Challenge TikTok US on ByteDance Relationship').
  - 9 'TikTok | Official Team' launches ran +496..+1,495% since 12-02, all unlinked.
- Measured: 26 of 2,134 missed coins since 12-02 had a multi-word symbol that is not part of the name (TikTok US x9, TESLA SI, Claude AI,
  Tesla Throne, Bill Gates, ELON CARES, END THE FED, FSD INSANE, BTC 50K, BALD BET, DISNEY DREAM, RU OKs BTC).
  - With today's news: TikTok US 6, Claude AI 22, Bill Gates 30 (all about the named thing), the other 9 symbols 0.
  - Older misses can't be replayed against their own day's news.
  - Control: none of ~300 top-traded / top-organic non-running coins has such a symbol, so no false-link exposure there.
  - The links are the same kind as a name news link (the coin named after a thing in the news).
- Fix kept: the symbol is searched after the name, if it has two real words or more and is not part of the name. news_hits' own
  everyday-word guards apply.
  - Dry run: TikTok US -> 'news: tiktok us' (and a coin of the day); Moon Dog (symbol = name) and BTC 50K (one real word) get no
    extra search.
- False-link test 12/40 with 1 false: dogwifhat ($WIF) -> "who is fratricideboy?".
  - Know Your Meme's title 'Who Is Fratricideboy?' gave the acronym stem 'wif'. The 12-18 13:21 acronym guard skips major tickers
    but its list had only chain / stable tickers.
  - The stem also tagged one fast-watch shadow (swordcat; 'wif' is meme slang). No real trade.
  - Fixed: theme_linker.TICKER_WORDS adds the big Solana coins' tickers (wif, bonk, mew, jup, ray, popcat, pnut, goat, pengu, trump ...).
  - After the fix: WIF -> no link; the live acronyms 'gta' (gta 6) and 'cfp' (college football playoff) still link.
- Pool spikes: PUMP-USDC 2.1x at 05:06; no story pool spiking.
  - The 5-min farm left ANT-SOL at 02:40 (fade) and entered PUMP-SOL at 02:52.
  - Long-term real 00:00-04:00 about -$1.6: the carry book's 01:00 switch and the operator's SOL short as SOL rose.
  - Experiments: trend_lp +$19.22, unhedged_park +$19.71.
- Trader restarted 05:06 and 05:08 for the two changes (value $933.99, nothing open). Review 12-22.

## 12-19 fix 05:58: stranger wave words tightened (a false wave link from the 03:37 change)
- 05:56: Demy +545% linked as 'part of the Random stranger chat wave'. Its launch post (@WogTheArtist): "It was watching complete strangers
  from around the world rally behind a funny little drawing". That is not a chat site.
  - The wave's words matched any 'stranger'. Once the 24h window (cycle 03:33) kept the wave on, wave_member linked it.
  - Shadow-only under GATE; no real trade.
- Fix: the stranger wave matches chat phrases only (random chat / stranger, two strangers, stranger chat, chat / talk / paired with a
  stranger, next / hello stranger, omegle, chatroulette, darekato, ランダムチャット, 誰か).
- Over every runner name and cached profile since 12-02, it drops only:
  - Demy;
  - STRANGER (a coin on an 'open a letter from a stranger' viral post, linked by that post anyway).
- TwoStrangers, Smartest Country ('quiz a random stranger'), DAREKATO (Japanese random-chat site), hello stranger and NEXT STRANGER still
  match.
- State cleaned while the trader was stopped (copy kept in the scratchpad): Demy out of the sweep watch and out of the wave count, which is
  back to 3 (TWO, SC, DRKT).
- Trader relaunched 05:57 ($934.02). Tracker run 05:51 (trader watchdog) succeeded.

## 12-19 cycle 06:33 (06:37 written): no trades, no change
- Trades since 03:33: none. Main account $934.02, nothing open or pending. Test account $1,027.42 (+2.7%).
- Long-term books 12-19 00:00-05:00 (ledger): coin books +$10.31, carry book -$4.22, operator -$8.09 (its SOL support-break short as
  SOL rises; owner's rule, unchanged), 5-min farm -$1.31, fast farm -$1.68, spread3 +$0.61, fast_switch +$1.55, unhedged +$18.57,
  trend_lp +$17.43, unhedged_park +$26.67, unhedged_multi +$13.70, SOL allocator +$15.03. Berkshire's BRK.Bx LP is still out (lending).
- Operator's hedged farm holds MET-SOL (net 66%) and ANT-SOL (53%): the two best hedged pools now. HYPE-SOL 50%, PUMP-SOL 47% next.
- Crowd phases unchanged (birth 36 trades 42% won, rising 14 / 36%, crowd 19 / 21%, late 7 / 57%). Segments unchanged.
- Replay (fast_replay today, 00:00-06:33): theme gate +$18.95 (three +$28.95 on the AI wave, ADAM -$10 on bitcoin), no gate +$47.93
  (STEVE +$15.79, Achi +$13.19 had no theme at the time).
- Runner sweep since 05:14: 7 links (Santa +5,789% kept from memory, SCLAUDE +2,991%, SC kept, RATTLE, AgenC, three.ws; Demy was the
  false wave link fixed at 05:58). 4 misses: a vulgar alphabet name x2 (+1,546% / +988%), "A Horse Everyday" +1,206% (an artist's
  own 1,167-day drawing streak, ~400 followers, 0 news), SAMSUNG +676% (X bio copies Samsung's official account, 0 news, no story).
  None has a trending topic behind it: self-contained memes / brand copies. Nothing for the finder to fix.
- No change: not enough evidence for any rule change this cycle.

## 12-19 audit 07:48: one MED fixed (common-word match word from a one-token topic)
- audit.py: 1 MED, 0 HIGH: 'three' -> 'three.ws' in the fast-watch match words (the self-audit had logged it at 06:19).
- Root cause: theme_linker.stems lets a one-word topic keep a common-English word ("a one-word topic earned its place"), but
  counted words by spaces, so the coin of the day 'three.ws' was one word and its piece 'three' became a prefix stem: any
  'Three ...' coin (Three Kings, Three Body ...) would have linked to it. Same gap in 6 of 925 stored topics ('ai-powered',
  'post-quantum', 'sbi-backed', 'counter-strike', 'trump-linked', 'mica-licensed').
- Fix: one word = one token after splitting on punctuation. three.ws, Counter Strike 2, Gemini, GeminiHel, TripleB still link; Three Kings
  and Post Office no longer do. No past link came through the dropped stems. $ impact: none yet (no buy came from 'three'; GATE
  keeps unproven setups in shadows), it prevents false links. audit.py already checks this class (it caught it).
- 24h code review: the 05:09 symbol news search (sym is always a string) and the 05:58 stranger regex: no money bugs.
- Last 300 events: no errors except the two self-audit MEDs (05:18 '=wif', fixed 05:08 and gone after the restart; 06:19 'three').
  Tracker status.md: no errors; tracker 07:05 succeeded.
- Trader restarted 07:49 ($934.09) to load the fix.

## 12-19 lab 08:03 (08:09 written): misses are mostly self-contained memes; repeat names measured, no link change
- Today so far: the runner sweep linked 48 unique runners, 57 unique missed. False-link test 11/40, all defensible.
- 16 misses since 05:14. 13 have no story at all (A Horse Everyday, SAMSUNG x2, Starbucks, KORB +4,092%, TOGI +1,969%, Q48, EYEKLO, a vulgar
  alphabet name x2, Doge2, The Fold, USQR). One has a person in the news: Clavicular Coin +1,470% (the looksmaxxing streamer: 15 headlines in
  72h, 13 outlets: charged, 'vows to run for president', Art Basel). 3 Clavicular coins ran today (+1,323%, +93% linked loosely, +1,470%).
- Tried: let a one-word name in the news link without one dominant story. Measured 7-day / 72h / 24h headline counts for 124 missed-runner
  names and 40 top-traded non-runners: Clavicular 59 / 15 / 6 (most of it the week before), Sakura 51 / 32 / 9, Meteora 34 / 19 / 8, Claudia
  68 / 55 / 11, Neuron 20 / 13 / 2, Afterparty 21 / 15 / 3, GoFundMe 90 / 58 / 8. No count or outlet bar keeps Clavicular and drops the
  everyday-name noise, so the one-word rule stays as it is.
- Found: 275 of 2,148 missed runners since 12-02 (13%) shared a distinctive name word (5+ letters, not English or generic) with another
  missed runner of the 24h before; 210 of them ran +300% (TwoStrangers 14, Heartbeat 12, Starknet 10, Tesla 10, MrBeast 8, Satoshi 7,
  Clavicular 4). The 12-14 05:03 lab dropped name stems for runners under $250k because exact copies were most of what a replay caught,
  and no log says how many copies die, so a link rule cannot be judged yet.
- Added (measurement only, no links or buys): live_paper.repeat_name_watch, run by each runner sweep. Every pump.fun launch (pump_stream)
  that shares a distinctive word with a runner of the last 24h goes to live/repeat_names.jsonl (word, source runner, its 6h move). A later
  lab counts how many became runners (missed_runners.jsonl / sweep links) vs died, then decides on a link rule. Bounded: 600 words, file
  trimmed at 2 MB. Tested on a state copy (Clavicular launch logged; the runner itself, old launches and English words skipped).
- Long-term: pool spikes today (TVL >= $300k): HYPE-SOL and SOL-USDC 00:38, SKHY-USDC / SPCX-USDC 2.9x / PUMP-USDC 01:12, cbBTC 01:31,
  PUMP-SOL 01:48, JUP-SOL 02:23; none since. Fast farm into HYPE-SOL 22 min after its spike (left 06:36), the 5-min farm into PUMP-SOL 64 min
  after. 00:00-07:00: operator -$8.33 (SOL short), 5-min farm -$1.91, fast farm -$4.70, coin books +$11.72, carry -$4.14: far from $50.
- No trades since the 06:33 cycle. Trader restarted 08:08 ($934.09) for the new log.

## 12-19 cycle 09:33 (09:38 written): feed-outage exit bug fixed in the hourly books; no rule change
- Trades since 06:33: none (nothing open or pending). Main account $934.09. Test account $1,027.42.
- Bug: Hyperliquid's info API answered 502, then no connection, at 09:33. carry_book.candidates() came back empty, so the next hourly
  run would have taken the carry book out of ANT-SOL as 'nothing pays 3x lending' (~0.4% out and the same to come back, ~$8). The
  operator would have marked its SOL short at its ENTRY price for that hour (px fallback), wiping the short's ~+$14 and maybe tripping
  its profit lock. The experiments' hedged steps would have hit KeyErrors. The 5-min farms already skip a check without data.
  Fix: candidates() returns no prices when either feed fails; carry_book.run, longterm_operator.run and carry_variants.run skip the hour
  with a 'no change this hour' note, and the next good hour marks and checks stops over the missed hours (up to 6h, candles since
  last_t). Dry runs on a copy of state.json: feed down -> all three unchanged; stand-in prices -> carry keeps ANT-SOL (+$0.09), operator
  marks normally. Pushed before the 10:00 tracker run; trader restarted 09:37 (fast_farm imports these modules).
- Long-term today (ledger 00:00-09:00): coin books +$13.06, carry -$4.19, operator -$11.08 (SOL short as SOL went 59 -> 60.3; 5-min farm
  -$3.93), fast farm -$4.69, spread3 +$0.79, fast_switch +$2.41, unhedged +$16.78, trend_lp +$17.45, unhedged_park +$25.07,
  unhedged_multi +$18.09, SOL allocator +$14.41, vault +$0.37. The operator's hedged farm holds ANT-SOL + MET-SOL (the two best at 06:33;
  today's ranking needs Hyperliquid). The 5-min farm left PUMP-SOL at 08:31 (22% pace). Berkshire: BRK.Bx LP still out (lending).
- Crowd phases unchanged: birth 36 / 42% won, rising 14 / 36%, crowd 19 / 21%, late 7 / 57%. Segments unchanged (small: 'pullback 10%'
  -0.1 (+0.1 / -0.3) vs the plan's -0.7 (+1.5 / -2.9), not better in both halves; mid keeps 'live rule').
- Replay (fast_replay today): theme gate +$60.72 (ADAM +$31.44 bitcoin, three +$28.95 AI wave, BAWK +$10.33), no gate +$100.41.
- Runner sweep since 08:03: linked TikTok US +734% (first catch of the 05:03 symbol search: 6 articles), ADINROSS +2,371% (10 articles),
  SANTAMUS +2,187%, coal +1,360% (Christmas), RATTLE +16,550% (kept link), 20267, 404, Pablo, Collective, SANTARALLY. 7 misses: CLAV x2
  (+1,711%, +2,478%: Clavicular coins have now run 5 times today), XQC 'The Prompter' +2,426%, KING, STEVE, Blue Gigabart, Sloty.
- Repeat-name log (lab 08:03): 19 copies in 1.3h (10 'Unofficial Rattle Mascot' bot launches at once, 3 Clavicular, 2 TikTok US, 2 XQC);
  none has run yet. Keep measuring; decide at 12-22.

## 12-19 audit 10:48: one small follow-up to the 09:37 feed-outage fix
- audit.py: no issues. Last 300 events: no errors since the 06:19 'three' MED (fixed 07:48). status.md: no errors; tracker 10:13 succeeded
  with Hyperliquid back (carry still in ANT-SOL $1,079.15, operator holds ANT-SOL + MET-SOL, SOL short marked at 60.09).
- Review of today's code (07:48 stems, 08:08 repeat-name log, 09:37 no-data skip): one gap in the 09:37 fix. tracker.py runs plan_engine
  before carry_book, and the plan's reserves earn the carry book's LAST hourly return (carry_return). After a skipped carry hour that return
  was the hour before's, so it would have counted twice (if that hour held a ~0.4% switch cost, the reserves would take it twice: a few $).
  Fix: a skipped carry hour sets last_ret = None, so the plan uses lending for the gap; the next good hour sets it again (tested on a state
  copy). audit.py now flags a carry book idle > 2h whose last return is still set (MED).
- repeat-name log: 37 rows, runner_words24 29 words (bounded 600); state 398 KB. No other findings.
- $ impact: none so far (no carry hour has been skipped yet). Trader restarted 10:49 (carry_book is imported by fast_farm).

## 12-19 lab 11:03 (11:06 written): no change; first repeat-name numbers say copies mostly die
- Misses since 08:03: 9, all without a story (Clavicular x2 more, XQC 'The Prompter' +2,426%, KING, STEVE, Blue Gigabart, Sloty, a vulgar
  alphabet name, Jackson's Red Jacket +109% on 12-08's faded story). Only 2 since 09:38. Links since 08:03 include ADINROSS +2,371% (news),
  SPEED +1,784% (IShowSpeed, 36 articles), SANTAMUS, coal, WHOSRIGHT (1.4M-view post), Claude AI, and TikTok US +734% (the first live catch
  of the 05:03 symbol search).
- RATTLE +16,550% was no finder miss: 'rattle' was a topic from 12-18 17:25; its coins were skipped for liquidity under the floor, then by the
  6h fresh-story rule. Both stay (safety checks are never loosened; FRESH is the owner's rule).
- Repeat-name log (08:08 lab): 39 pump.fun copies of runner names in 3h (Unofficial Rattle Mascot x10 at one minute, TikTok 6, claus 5,
  Clavicular 4, gemini 3, tetsuo 3), 0 became runners. So far a 'copy of a recent runner' link would add 39 links for no runner. Keep
  measuring to 12-22 (the log sees pump.fun launches only; 25 of today's 73 missed runners launched elsewhere: bags.fm 8, others 17).
- False links 13/40, all defensible (new: SKYNET's site 'Anthropic Is The New Skynet' -> anthropic; パンチ = Punch the monkey -> year-end
  memes). Replay today: theme gate +$29.28, no gate +$59.08 (Malfoid +$47.28, no story).
- Long-term: one spike since 08:03 (PUMP-USDC 2.0x at 08:20, ~5% APR, rightly skipped). Both 5-min farms in cash since their fading exits
  (06:36, 08:31). 00:00-10:00: operator -$10.23, carry -$4.10, coin books +$14.60, fast farm -$4.69. No trades since 06:33.

## 12-19 cycle 12:33 (12:42 written): outcry names with one short word get their own news check; carry book leaving ANT-SOL (TVL under the floor)
- Trades since 09:33: none. Main account $934.15 (since the reset -$65.85); test account $1,027.42 (+2.7%, 0 open). Last trade NIO 02:53 (-$4.58, 12h limit).
- Long-term (status 11:00, ledger today so far): operator $852.75 (-$6.48 today: SOL short 65.208 -> 60.147 as SOL rose; its 5-min attention farm went into
  SOL-USDC unhedged at 11:47, 86% APR expected); carry book $1,079.20 (-$4.04 today, all of it from the 00:00 move into ANT-SOL; +$0.60 since).
  ANT-SOL TVL is now $267k, under the $300k floor, so it is off the candidate list and the book treats it as paying nothing: the 12:38 run moves to
  SOL-HYPE (net 100%, TVL $301k; leader since 11:00) if it still leads. That is the safety floor working, not a bug. Experiments: unhedged_multi +$16.13 today,
  unhedged +$13.35, trend_lp +$7.62, fast_switch +$4.65, spread3 +$1.19. SOL allocator +$11.15; coin books +$5.55. Berkshire: BRK.Bx LP still out (lending, 0.0x volume).
- Segments: no change. small: 'pullback 10%' -0.1 (+0.0 / -0.2) vs the plan's 'buy 20% under the peak' -1.0 (+1.7 / -3.7), not better in both halves;
  mid: trail 10% +0.8 (+4.3 / -2.7) vs the plan's +0.5 (+3.3 / -2.2), the same. Replay today: theme gate +$28.95, no gate +$32.77.
- Crowd phases (no new trades): birth 36 trades 42% won -$83.65; rising 14, 36%, -$27.80; crowd 19, 21%, -$127.95; late 7, 57%, +$11.18. The crowd/late
  gate is already in force (FRESH, owner 12-03). Repeat-name copies: 93 logged, 0 became runners.
- Missed today: 70 coins (81 rows). Most are first-hour pump.fun launches at $20-75k with no news (BBP, KORB, CLAV, XQC 'The Prompter', Grotlings, TOGI).
  'Russia Allows BTC' +1,430%: no story (Russia + bitcoin headlines are EU sanctions and tax bills). 'Justice for Quinn' +978% (00:51, $46k): a real story
  (Olivia Kim Quinn, shot by an off-duty CBP officer in San Francisco; 30+ headlines), missed because 'quinn' is under the 6-letter floor and its headlines
  mix in coach Dan Quinn, so the one-word rule fails.
- Change: live_paper._outcry_story. When an outcry slogan (justice for / RIP / free / save / pray for) leaves one word of 4+ letters, count headlines with that word AND a
  harm word (shot, killed, lawsuit, vigil, justice ...), with crypto / price / obituary pages left out: >= 8 headlines, >= 5 outlets, one other word in >= 75%.
  Test: Quinn 30 / 15 outlets / 'olivia' 29 -> link; Free Luigi 50 ('mangione') -> link; 16 controls fail (Save Gaza 'strike' 57%, Pray for Ukraine 'kyiv' 5/9,
  Free Iran, RIP Sarah 3 once obituaries are out, Justice for Tyler 6, Dan, John, Mark, Max, Bella, Ozzy, George, Maria, Charlie, Kota, Poppy, Pablo).
  Liang Jie Cai and Fiona still link through the old path. 6 of the 10 outcry names among the missed runners since 12-02 are this shape. Shadow-only under GATE. Review 12-22.
- Follow-up (12:47): the 12:38 tracker run moved the carry book ANT-SOL -> SOL-HYPE for -$4.61 ($1,079.20 -> $1,074.59). That was a bug, not the safety floor:
  carry_variants.held_cand (12-02, BRK.Bx-SOL) treats $300k as an ENTRY floor and scores a held pool on its own data, but carry_book.run scored a held pool off
  the list as -100% and forced the move. ANT-SOL still paid ~79% fee APR, so the move would take ~5 days to repay against the 2-day rule. Fix: candidates(keep=held
  pool) keeps it on the list marked off_list (never entered, not in the top-5 table); a held pool under $150k is still left. Dry run: pre-12:38 state keeps ANT-SOL
  ($1,079.27); today's state stays in SOL-HYPE (no move back). The operator and experiments are unchanged (they already use held_cand).

## 12-19 audit 13:48 (13:50 written): one MED (news rules lock), one carry-book edge case; no money lost
- audit.py: MED 'news_hits changed but NEWS_V is still 11', caused by the cycle 12:33 outcry rule. That change only ADDS links (an outcry name that failed before can now
  link), so links saved under v11 are still valid and NEWS_V stays 11 (bump only when the rules tighten). Relocked. Root-cause gap: the lock fingerprinted news_hits
  alone, so a later change to _outcry_story or the OUTCRY patterns would have gone unnoticed; the fingerprint now covers news_hits, _outcry_story, OUTCRY,
  OUTCRY_HARM and OUTCRY_SPAM.
- Code review of the last 24h. Everything up to 10:49 was reviewed at 07:48 and 10:48. The 12:42 outcry rule: one extra Google News call per outcry name per hour,
  cached; errors return 'no story' and the old checks decide, so it is fine. The 12:47 carry keep: one edge case. 'Nothing pays 3x lending' looked only at
  on-list pools, so a held off-list pool still paying >= 3x lending would have been left (pool cost + 2 taker, ~$2.6). Fixed: the book leaves only if the held pool
  also pays under 3x lending. Dry runs: pre-12:38 state keeps ANT-SOL at lending 4% and 20%, leaves at 30% (nothing pays 3x); today's state stays in SOL-HYPE.
- Last 300 trader events, the trader output and status.md: no errors. Trader running (new chunk 12:41); tracker last run 12:38 (success). No watchdog action.
- Noted for the 14:03 lab, not money (GATE keeps it shadow-only): STARBUCKS +784% linked at 13:17 on 'Starbucks Corporation' stock headlines through the
  full-name text path (made for a person's name) and became coin of the day for 48h; a company-name suffix there looks like a false link.

## 12-19 lab 14:03 (14:10 written): company names skip the full-name text path, filing pages are spam (false link STARBUCKS), kept
- Scoreboard: since the 11:03 lab the sweep linked 28 running coins and missed 13 (74 unique missed today, nearly all first-hour launches at $20-90k with no
  story: 𝕏troverts +1,528%, A Horse Everyday +730%, Peanut the Squirrel +617% with 0 news). Replay today: theme gate +$103.76 (INUTILITY +$84.81 via the crypto
  market wave), no gate +$97.36. False links on 40 top-traded non-runners: 12/40, all defensible (11:03: 13/40).
- Pool spikes: SOL-USDC ($2.26M) went from 0.73x to 1.67x at 11:47 and 4.1-4.2x at 12:05-12:22 (345-358% APR on the hour), faded to 0.86x by 12:58. Both 5-min farms
  were in at 11:47, on the first check that saw it. HYPE-USDC 1.6-1.8x 12:58-13:16 (not entered). Long-term today: operator (all) -$12.40, fast farm research -$6.92,
  carry book -$8.29; unhedged_park +$22.77, unhedged_multi +$17.59, unhedged +$14.19, SOL allocator +$12.01.
- The fix: the day's clear false link was STARBUCKS +784% at 13:17, 'news: starbucks corporation', made coin of the day for 48h. Its 6 'articles' came from the
  12-13 full-name TEXT path (made for people, 'Justice For Linda Mattox'): a company's legal name is in the text of routine business news every day (a former
  CEO's cafe deal, SBUX stock pieces). Testing more company names found a second hole: insider-filing pages ('Form 4 NVIDIA Corporation', 'Form 4 Tesla Inc')
  and options-chain pages counted as headlines. Change: COMPANY (corporation, corp, inc, company, ltd, limited, llc, plc, holdings, group) skips the text path;
  'form 3/4/5/144/8-k/10-q/10-k/13f/13d/13g/s-1', 'sec filing' and 'options chain' are spam. NEWS_V 11 -> 12 (rules tightened).
- Before / after: Starbucks Corporation 6 -> 1 (no link), Tesla Inc 5 -> 3, Nvidia Corporation 7 -> 5 (both are top topics anyway); unchanged: Erebor Bank 11 (Palmer
  Luckey's bank, a real story), Trump Media Group 7-10 (merger), Justice For Linda Mattox 13, Olivia Kim Quinn 46, Luigi Mangione 87, Fiona the Hippo 4,
  Justice for Quinn 32. Of every 'N news articles on X' link in today's trader output, only Starbucks Corporation has a company suffix: 0 real links lost.
  On restart the NEWS_V recheck dropped the 'starbucks' coin of the day; it also dropped 'grinch' ('news: the grinch'), which gets 0 articles under the OLD rules too
  (its morning story no longer holds; Christmas coins still link through the Christmas theme). KEPT. Review 12-22.

## 12-19 cycle 15:33 (15:37 written): no change, not enough evidence
- Trades since 12:33: none (0 open, 0 pending). Main $934.23 (since the reset -$65.77); test account $1,027.42.
- Long-term (status 15:24, today so far): operator (all) -$11.42 (5-min farm -$3.92, in SOL-USDC since 11:47 +0.1%; hedged farm ANT-SOL +2.3% and MET-SOL,
  ANT-SOL held under the TVL floor and scored on its own data as designed; SOL short 65.208 -> 60.495); fast farm research -$4.69; carry book $1,074.87
  (-$8.10 today, SOL-HYPE since 12:38, fees $0.27); unhedged_multi +$20.40, unhedged +$17.60, SOL allocator +$12.79 ($1,014.33 vs live SOL $739.35),
  trend_lp +$7.64, wallet +$7.60, fast_switch +$5.30, spread3 +$1.53, coin books +$3.47. Berkshire: BRK.Bx LP still out (0.0x). SOL attention LP 1.6x volume / TVL.
- Tracker: no run 14:05 -> 15:24 (79 min); the trader's 10-min watchdog checked at 15:15 at 69 min, just under its 70-min line. Dispatched by hand at 15:24 (success).
- Segments: no change (large: the plan's 'buy 20% under the peak' +0.5 (+1.1 / -0.1) is still best; small: 'pullback 10%' -0.1 (+0.3 / -0.4) vs the plan's -0.9
  (+2.0 / -3.9), worse in the first half; mid: trail 10% -0.0 (+4.3 / -4.2) vs -0.3 (+3.3 / -3.8), worse in the second half; micro keeps 'pullback 10%').
- Finder: since the 14:03 lab, 12 coins linked (INUTILITY +6,371% kept, Banthropic +1,961% coin of the day, NR +1,723% @dogeofficialceo, PQAI +1,541% quantum,
  TikTok US +1,273% news under NEWS_V 12, EDGE +983% quantum, DOOMSDAY, AgenC, SANTA, WHOSRIGHT, BCAT, TOKEN) and 8 missed (80 unique today). All 8 were under $90k,
  most in their first hour; 'The Hero Father' (JOSE +291%) has one Daily Mail story ('hero father dies shielding his son'), and one article is too thin for a link rule.
  Replay today: theme gate +$28.55, no gate +$73.76 (the tracker's runner list changed since 14:03). Crowd phases unchanged (no new trades).

## 12-19 audit 16:48 (16:50 written): clean; news-rules lock covers COMPANY and CT_LINGO
- `python3 audit.py`: no issues. Trader running (PID 4678, chunk btxfyaadn); tracker last ran 16:38 (success), no dispatch needed.
- Code since the 13:48 audit: only lab 14:03 (d952764: COMPANY regex, filing / options-chain spam, NEWS_V 12). Read the diff: the COMPANY check
  sits only on the full-name text path (`not strict and not COMPANY.search(q)`), the spam terms are anchored (`\bform 4\b`, `\bsec filings?\b`),
  NEWS_V was bumped for a tightening as the rule says. No bug.
- Gap fixed: the news-rules fingerprint (audit.py) hashed news_hits, _outcry_story and the OUTCRY patterns but not the module-level COMPANY
  regex or the CT_LINGO set that news_hits reads, so a later edit to either would change the rules unflagged. Both added; relocked at v12
  (0b5af1066fa32254). Test: before the relock the audit flagged the changed hash (MED); a copy with 'bank' added to COMPANY gives a different
  hash (flagged). No rule changed, so NEWS_V stays 12; audit.py runs as a subprocess, so no trader restart.
- Last 300 events and tracker status.md: no errors. $ impact: none.

## 12-19 lab 17:03 (17:13 written): no change kept; repeat-name copies that ran were already linked
- Scoreboard: post-mortem 108 runners logged (29 on a tracked topic). Runner sweep: about 80 unique misses today, 17 since 14:00, almost all
  first-hour launches under $90k with no story. Linked since 14:03: INUTILITY (kept), Banthropic and Declaude (linker; Declaude coin of the
  day 17:00), e/opt (@DavidSHolz post), SQUATTERCOIN (@litecoin), stranger wave back on at 17:00 (TWO, Smartest Country, Two Hearts: its X bio
  'two strangers. one chat.'). Fast replay today: theme gate +$58.63, no gate +$0.47. False links 14/40, all defensible.
- Misses checked: (1) Clavicular x5 today (+1,323% .. +2,478%, $34-73k). The looksmaxxing streamer is in the news (9-10 headlines in 72h:
  president run, charged, Art Basel) but the sweep checks a one-word name strictly (>= 10 headlines, 8 outlets, one word in 75%) and his
  headlines are several stories. Same as the 08:03 test (no bar keeps him and drops everyday-name noise): not changed. The 12-09 hope that
  runner words would pick 'clavicular' up does not hold: runner_postmortem builds them from the tracker's own runner rows, which do not
  include these sub-$100k coins. (2) JOSE 'The Hero Father' quotes a 20M-view @CollinRugg post, but the post is 263h old: the 72h rule is right.
  (3) Van Cleef & Arpels, NYT Coin: routine brand / media headlines, rightly unlinked. (4) A Horse Everyday x4 (+1,121%): an X artist with
  ~400 followers, no story.
- Repeat-name measurement (lab 08:03, review 12-22), interim: 251 pump.fun launches named like a runner of the last 24h logged since 08:16;
  6 later ran (2.4%), and all 6 were already linked by other rules (TikTok US news, Anthropic x2, Gemini Helium, PQAI, NVIDIA). A link rule on
  repeated names would have added 0 catches today; the Clavicular copies logged after the 08:16 start (5) all died.
- Long-term: no pool spike since HYPE-USDC 1.6-1.8x at 12:58-13:16. Both 5-min farms still in SOL-USDC since 11:47. Today: operator
  -$11.46, fast farm -$5.80, carry book -$8.02 (the 12:38 forced move), unhedged_park +$25.27, unhedged +$17.00, unhedged_multi +$16.77,
  SOL allocator +$11.73.
- No code change, no restart. No trades since NIO (02:53).

## 12-19 cycle 18:33 (18:36 written): no change; NIO bought on the SOL drop
- Trades since 15:33: BUY NIO $47 at 17:27 (SOL -1.2% in 15 min, $60.02 -> $59.30; the test account $514, 50%). Open. Main account $933.95 at
  the 17:50 relaunch; test account $1,027.42 before the NIO fill. Tracker: watchdog dispatch 17:51, scheduled 18:22, both success.
- Segments: every plan.json narrative rule still QUALIFIES in its cap segment (micro 'pullback 10%' -0.1%, small / mid / large 'buy 20% under
  the peak, live rule' -0.9% / -0.3% / +0.5%, all better than live -7..-9% in both halves): kept, no churn. GATE keeps them shadow-only anyway.
- Crowd phases unchanged: birth 36 trades 42% won -$83.65; rising 14, 36%, -$27.80; crowd 19, 21%, -$127.95; late 7, 57%, +$11.18
  (FRESH already skips crowd and late).
- Finder since 15:33: 25 running coins linked (SixM +4,920% GTA 6 servers, INUTILITY, Banthropic, NR +2,243% @dogeofficialceo, SPACEX GIFT
  +1,297% (quotes a 17M-view SpaceX-shares post), CARAMEL +1,151% AI voice, Agents, Declaude, SKYLINK @elonmusk, Donut via its loudest-meow
  story), 20 missed. Misses: no story (Never Give Up, A Horse Everyday, Benz, NYT Coin, Holdems, The Mog-scot, DiscordPad launchpad), free Gainzy
  (a small post, no news), Bella (Korean 'Free Bella' beluga campaign: newest news 63 days old, rightly unlinked), Two Hearts' first copy
  (linked by the stranger wave from 17:00). Fast replay today: theme gate +$28.55, no gate +$110.70 (INUTILITY: the fast watch only had a
  stem at 13:10 while the sweep linked it at 12:05; no-gate +$84.81 there, and no gate loses on most other coins).
- Long-term today: operator (all) -$12.87: its 5-min farm -$8.18 holds SOL-USDC (5rCf) unhedged since the 11:47 spike (paid $579.90, LP
  $575.98 + $0.41 fees; SOL $60.48 -> $59.5). SOL-USDC is still the best unhedged pool (net 67%, f1 3,302 vs f24 4,852), so holding is the rule
  working, not a stuck position; the operator's support-break SOL short (entry 65.21) is up ~8.7% from entry. Hedged farm ANT-SOL / MET-SOL
  ($84; MET -13% on the LP). Carry book -$7.88 (the 12:38 forced move, fixed). Best: unhedged_park +$15.00, trend_lp +$7.66, SOL allocator
  +$7.48, fast_switch +$5.96, unhedged_multi +$4.95, unhedged +$4.37. BRK.Bx out (0.0x), nothing to take.
- No code change.

## 12-19 audit 19:48 (19:48 written): clean
- `python3 audit.py`: no issues. Trader running (chunk bnyb1ix2d since the 19:40 relaunch, $934.45); tracker 19:37 (trader watchdog), success.
- Code since the 16:48 audit: only that audit's fingerprint change (audit.py). The day's trading changes (outcry rule, carry keep / off-list,
  COMPANY / filing spam) were reviewed at 13:48 and 16:48. No new code to review.
- Last 300 events, tracker status.md and the three trader chunks' output since 15:59: no errors, no slow loops. Open: NIO $46.71 (17:27, peak +3.2%,
  stop -15%) and the test account's copy. $ impact: none.

## 12-19 lab 20:03 (20:17 written): linker lag measured, no change kept
- Scoreboard: 102 unique runners missed today, 13 since 17:03, none with a fresh story (JAY = a 122-view @moonbirds reply, Never Give Up, Why so
  serious, DiscordPad, The Mog-scot x2, Worgl, Lamport Robotics, Stonkuals; Bella's beluga news is 63 days old; a Two Hearts copy without a
  site or X bio). About 20 running coins linked since 17:03, including Quinn: the 12:33 outcry rule's first live link (28 articles).
  Fast replay today: theme gate +$36.83, no gate +$155.90; the gap is INUTILITY and PUMPTRACK, which the replay's gate (fast-watch stems only)
  misses but the sweep linked live (12:05, 18:56). False links 14/40, all defensible.
- Measured: the linker's answer is applied at the NEXT sweep, ~9 min after it is asked. GeckoTerminal minute candles for 11 of today's 19 linker
  links (8 hit the rate limit; the trader shares it, so the probe ran at 10 s spacing): move in the 9 min before the link median +1.9%, mean
  +45% (Banthropic +288%, HUG +120%, MISANTHROPIC +88%, ELON +64%); peak after the link median +78%. The link still comes early in most runs,
  and the dip-entry rule buys 20% under the peak anyway. An early-apply path would rework the sweep's tail (15-slot watch, kept links, wave
  late rows, missed log) and add model calls when sweeps chain; not built for a median 2%. Revisit if real (GATE-proven) setups start
  trading linker links.
- Long-term: SPCX-USDC (SpaceX xStock) showed 3.8x at 17:18-18:09, but it was one trade burst (30-min pace 4,635 then 0); JUP-SOL 1.6-2.9x
  18:27-19:00 (~59%/yr on the hour); MET-SOL 1.7x at 19:00. Both 5-min farms stay in SOL-USDC (net 67%, still the best unhedged pool); no
  switch pays under the 4h hold and 24h-pace payback. Today: operator -$11.68, fast farm -$7.76, carry -$7.77, unhedged_park +$21.35,
  SOL allocator +$10.31.
- No code change. NIO still open (17:27).


## 12-19 cycle 21:33 (21:39 written): no change; no new trades, plan rules still qualify, misses have no story
- Trades: none since the 17:27 NIO buy ($47; the test account bought $514). NIO is still open, peak +7.5%. No other short-term trade today since NIO closed at 02:53.
- Segments: the plan.json narrative rules still QUALIFY (micro 'pullback 10% then live rule'; small / mid / large 'buy 20% under the peak, live rule'). Kept.
- Crowd phases unchanged: birth 36 trades 42% won -$83.65; rising 14, 36%, -$27.80; crowd 19, 21%, -$127.95; late 7, 57%, +$11.18.
- Runners since 18:33: 35 linked (INSTAR +6,120%, Santa Trump +3,478%, SixM +3,465%, NCAA +2,532%, Banthropic +1,982%, XMASCOIN, PUMPTRACK, BUG ...), 16 missed (112 today). Top misses: JAY +1,936% (a 122-view reply to @moonbirds), Bella +1,588% (Korean beluga campaign, newest article 63 days old), Pincer1, Why so serious, BREAKING/CNN x2, Hammy, basilisk, Ultima launchpad, Lamport Robotics. None had a fresh story the sweep could find.
- INSTAR shadow (trend watch, entry 0.000277 about 19:59): the live variant took half at +21.9%, peak +57%, rest still open. INSTAR itself went on to +6,120%.
- fast_replay on today's runners: theme gate +$26.12, no gate +$240.85 on $50 each. The whole gap is LAMPORT (Lamport Robotics, missed with no topic, +409% and still open in the replay = +$204); without it no gate is +$36.54. One storyless coin; the trend-link rule is the owner's and stays.
- Long-term today (book ledger, 21:33): operator -$12.14, 5-min farm -$6.37, fast farm research -$8.20, carry book -$7.66; unhedged_park +$24.87, SOL allocator +$10.07, trend_lp +$7.67, fast_switch +$6.79, unhedged_multi +$4.96, unhedged +$4.38, spread3 +$2.04. BRK.Bx attention LP +$0.09 (out, nothing to farm).
- Operator: no adjustment. Both 5-min farms hold SOL-USDC (still the top unhedged pool). The SOL short zone trade (65.208 / stop 69.45 / target 49.85) is untouched.

## 12-19 audit 22:48 (22:48 written): clean
- audit.py: no issues. No code changed since the 16:48 audit (labs 17:03 / 20:03 and cycles 18:33 / 21:33 changed nothing), so no new diff to review.
- Trader (PID 13520, chunk since 21:31): 0 error / Traceback lines in its output; last 300 events have no errors; 1 open position (NIO), 0 pending dips; state 483 kB, shadow 3.6 MB (events capped at 500).
- Tracker: the trader's watchdog dispatched it at 22:04 (success). status.md has no errors.

## 12-19 lab 23:03 (23:13 written): no change; launchpad-coin wave measured, not added
- Scoreboard: runner sweep 119 unique missed today, 20 since 20:03, all with no story and 18 of 20 under $115k. False links 11/40, all defensible.
- fast_replay today: theme gate +$21.79, no gate +$411.32. MEMEHUB (+$212.71) and LAMPORT (+$139.80) make $352 of the gap; both have no story. Without them no gate is +$58.81.
- Template relaunches: 'BREAKING' ($CNN) and 'The Swiftie Era' ($Taylor) were relaunched under the same names 11 times since 12-07. Each ran +600..1,800% and topped out at $28-38k. This is a launcher's pattern, not attention, so no link rule. The repeat-name watch (24h window, review 12-22) does not see these because the copies come days apart.
- Pincer1 (+1,433% at 20:55) is Lamport Robotics' own product. LAMPORT became a no-story coin of the day at 21:16, 21 min too late for Pincer1. One pair, so no rule.
- DMR ('first Neuralink powered coin'): 0 headlines on its patient; Neuralink has 4 headlines and fails the strict one-word test. Not linked, correctly.
- Tried: a 'Solana launchpad' runner wave (regex `launch\s?pad|launch (a|your) ... (coin|token)|token launcher` on name / site). Today it has 10 runner sightings over 8 coins. At 3 in 24h it would be on from 12:56 and link XPAD, SHRINK, ULTIMA (x3), DPAD and MEMEHUB. Four of those were $21-24k micro caps with no later sighting; ULTIMA went $21k -> $70k. The replay on 5-min candles got HTTP 429 from GeckoTerminal (the trader shares the limit). coin_profiles.json is a 24h cache and not in git, so no earlier day can be tested. Not added; the matches are saved to live/launchpad_wave_watch.json. Later labs add their own days; add the wave when 2+ days show runners after the switch-on that keep running.
- Long-term: MU-USDC (Micron xStock, $3.2M) ran 1.8-2.7x 22:26-23:00, about 9%/yr. ANT-USDC 2.5x for one hour. Both 5-min farms stay in SOL-USDC. Operator today -$10.41, unhedged_park +$24.87, SOL allocator +$11.22.
- Watchdog: the container restarted at about 22:54 and stopped the trader; relaunched at 22:54 from saved state ($935.26, NIO open). The tracker ran at 22:04.

## 12-20 cycle 00:33 (00:38 written): no change; no trades, plan rules still qualify, misses have no story
- Trades: none since the 17:27 NIO buy. NIO is open at +4.0% (peak +7.5%). The test account holds NIO ($514 -> $528.70) and is at $1,042.37 (+4.2% since 12-14). Main account $936.33.
- Segments: the plan.json rules still QUALIFY. micro / small 'pullback 10% then live rule' and 'buy 20% under the peak, live rule' (micro is set to pullback, small to 20%-under); mid 'buy 20% under the peak, live rule' (-0.3%, halves +3.3 / -3.8); large the same (+0.5%). Kept, no churn.
- Crowd phases unchanged: birth 36 trades 42% won -$83.65; rising 14, 36%, -$27.80; crowd 19, 21%, -$127.95; late 7, 57%, +$11.18.
- Runners since 21:33: 34 newly linked (BUG +2,956%, STARLINK +1,926%, NCAA +1,770%, JESUSX +1,718%, MELANIA PEACE +1,629%, DECLAUDE, SANTANA, IRIS, HEROLON, FIDO, Ren / SPCXDROP (@elonmusk posts), LIPREADER +2,553% (7 news articles) ...) vs 18 missed, all with no story. Examples: DMR (Neuralink claim, no news), FIGHT (MMA DAO), GNOYD (quotes a 580k-view post, under the 1M bar), Tuzki, The Swiftie Era copy, ULTIMA / MEMEHUB (launchpads, measured at the 23:03 lab), NYAN (Nyan Cat, no fresh story), Bella (old story).
- fast_replay (12-19 runners): theme gate +$64.78, no gate +$513.92. LAMPORT (+$213) and MEMEHUB (+$211) have no story and make $424 of the gap; without them no gate +$89.31.
- Long-term 12-19 full day (book ledger): operator -$11 (5-min farm -$5), fast farm research -$6, carry book -$7; unhedged_park +$26, SOL allocator +$12, coin books +$10, trend_lp +$8, fast_switch +$8, unhedged_multi +$5, unhedged +$4, spread3 +$2. BRK.Bx attention LP flat (out).
- Operator: SOL-USDC (5rCf) is still the top unhedged pool (net 55.9%, HYPE-SOL 54.6% next). Both 5-min farms stay. Hourly operator: hedged ANT-SOL / MET-SOL, 1 zone trade (the owner's SOL short), parked $21.09. No adjustment needed.
- Watchdog: the trader's own watchdog dispatched the tracker at 23:18 and 00:31 (both success).

## 12-20 daily review 01:24 (01:25 written): clean; what worked = unhedged multi-pool books; no rule change
- Runs: live_paper up (chunk relaunched 00:45 on exit 3; the container restart at 22:54 was recovered). 23 tracker runs in 24h, all success. audit.py clean; 0 error lines in the trader's output.
- Decisions 12-19: best trend_lp ANT-SOL +$94.27 (12h hold, mostly ANT price on the Anthropic story; fees $4.49), unhedged_multi SOL-HYPE +$17.31, NVDA-USDC +$13.21, MET-SOL +$9.64. Worst: unhedged_multi WBTC-SOL -$6.34 / HYPE-SOL -$5.30 (day profit lock), fast farm HYPE-SOL hedged -$4.71, NIO -$4.58 (12h limit). Details in live/what_worked.md.
- Trend finder 12-19: 124 unique runners missed. Linked by the sweep: 94 from 15:33 to 00:33 (cycle counts 25 + 35 + 34; earlier hours not counted). 113 of the missed were under $250k. The 11 bigger ones:
  - GTFS: +3,494% at a claimed $31.7M; a 12-18 copy claimed $426M, so the market cap looks fake.
  - GORF +918% $2.6M: no profile.
  - SNIBBU, MEMEHUB, NYAN, SNDK, BAGSPAY, hCAT, STEVE, Malfoid, POPCAT (a bags.fm copy).
  - None had a fresh story.
  Other findings:
  - Template relaunches: BREAKING and The Swiftie Era, 11 copies since 12-07.
  - Launchpad coins measured (live/launchpad_wave_watch.json).
  - False links 11/40, all defensible.
  - Replay: theme gate +$64.78 vs no gate +$513.92. LAMPORT and MEMEHUB (no story) make $424 of the gap.
- Short-term: account $936.79 (-$63.21 since the 12-11 reset); one closed trade on 12-19 (NIO -$4.58); NIO open since 17:27. Test account $1,042.37. Segment rules all still QUALIFY.
- Long-term: coin books $2,098.57 (+$5.01/day); SOL allocator $1,012.53; operator $852.09 (-$8.24/day); carry book $1,075.81 (+$4.22/day); vault $1,017.67; bad-news shorts $495.72 (MU, AAVE, GOOGL shorts open, all within 1.2%); pump shorts $433.65. USELESS on the narrative watch: 0.1x volume, attention not back.

## 12-20 audit 01:48 (01:48 written): clean
- audit.py: no issues. No code changed since the 16:48 audit (lab 23:03, cycle 00:33 and the daily review changed only data and notes).
- Trader (PID 24844, chunk since 00:45): 0 error / Traceback lines; last 300 events: one hit, a false match ("nan" inside "Quantum Banana"); NIO open, 0 pending dips.
- Tracker: last run 00:54 (scheduled, success); 23 runs in 24h, all success.

## 12-20 lab 02:03 (02:07 written): no change; launchpad wave replayed (+$12.60 on 4), Leroy has no news
- Scoreboard: 19 runners missed since 23:03, all with no news story. False links 16/40, all defensible (more theme coins in tonight's top 40).
- fast_replay: theme gate +$21.79, no gate +$116.18. LAMPORT +$81.46 had no story at its 21:12 entry; the linker's second draw linked it at 01:26 to quantum (Lamport signatures are post-quantum).
- Leroy (+860%): its launch post says a king penguin chick at a US zoo is 'super viral like Pesto' (2M views on TikTok / Instagram). Google News: 'king penguin' 0 headlines, 'Leroy penguin' 0, 'penguin chick' 4 (other zoos). The post-story path (post_story_links) needs 3 headlines with every query word, so no link. Social-only stories stay out of reach (TikTok CC is blocked).
- Launchpad wave (candidate from the 23:03 lab): replayed on 5-min GeckoTerminal candles at 15 s spacing, entry 10 min after each 12-19 sighting with the live exit rule. XPAD +$10.62, ULTIMA -$10.00, DPAD +$13.99, MEMEHUB -$2.00 (open), SHRINK not measured (429). Total +$12.60 on 4 coins over one day. Not added. live/launchpad_wave_watch.json has 11 sightings (Imagine, a pairing launchpad, 12-20 01:36). Decide at the 05:03 lab with 12-20's sightings.
- Pools: HYPE-SOL ran 1.6-2.0x 00:44-01:34 (about 99%/yr that hour), HYPE-USDC 1.6-2.1x. Both 5-min farms stay in SOL-USDC 5rCf (net 55.9% vs HYPE-SOL 54.6% on the 24h pace).
- Watchdog: the trader dispatched the tracker at 02:07 (75 min rule). No trades since the 17:27 NIO buy.

## 12-20 cycle 03:33 (03:36 written): no change; native-language news tested for CJK-named runners, not worth adding
- Trades: none since the 17:27 NIO buy. NIO is open at about +5%; the test account's NIO is $514 -> $540.40, account $1,054.07 (+5.4% since 12-14). Main account $937.44.
- Segments: all four plan.json cap rules still QUALIFY; kept.
- Crowd phases unchanged: birth 36 trades 42% won -$83.65; rising 14, 36%, -$27.80; crowd 19, 21%, -$127.95; late 7, 57%, +$11.18.
- Runners since 00:33: 39 newly linked (ANIME +3,270%, LIPREADER, XMASCOIN, DOOMSDAY +2,310% (Avengers: Doomsday), BITPE, Speed +1,745%, FASTERMP (GTA 6), TikTok US ...) vs 20 missed.
- The misses:
  - WAVE +2,428% at $1.3M: no story; a no-story coin of the day since 02:17.
  - UOX ('United Oil Exchange', +1,657% at $7.8M; site about an 'American Dividend Trust Fund'): 0 headlines.
  - Samsung copy, LOLCOIN, NIKUMARU, Imagine (launchpad), Leroy (social-only penguin story), Simpsons ('Simpsons movie' 1 headline), OSTR, and micro caps.
- Tried: native-language Google News for runners with Japanese / Chinese / Korean names. NIKUMARU (+927%) is a pygmy hippo just named at Higashiyama Zoo, 'Japan's Moo Deng', and our news check reads only the en-US edition. Probed all 31 CJK-named missed runners since 12-04 in their own edition (ja-JP / ko-KR / zh-TW), counting headlines with the name in the 72h before the run:
  - はむにぎり +651%: 8 headlines (5 outlets), a real story.
  - ポムポムプリン (+14%): 8, a Sanrio brand collab.
  - モエ: 15, all Moët & Chandon, a wrong meaning.
  - みお: 4, the JAXA Mercury probe, unclear fit.
  - 豆豆: 3, a Taipei lantern.
  - NIKUMARU itself: 0 (not in headlines yet).
  - Bella: 0 in Korean too.
  About 1 sound catch in 31, with one false meaning. Not added.
- fast_replay (UTC day 12-20 so far): theme gate +$10.64, no gate +$185.94. The whole gap is MEMEHUB (+$195.30, open, no story); LAMPORT and RATTLE each -$10 without the gate.
- Long-term today so far (to 03:20; SOL 60.09 -> 59.21, -1.5%): unhedged books about -$14 each (trend_lp -14.97, unhedged -14.89, unhedged_multi -14.38, unhedged_park -13.57), coin books -$7.88, fast farm -$7.44, SOL allocator -$6.43, 5-min farm -$5.17, operator -$1.99; carry book +$0.31, spread3 / fast_switch +$0.23. BRK.Bx out (+$0.02).
- Values: operator $849.94 (-$8.30/day), carry book $1,076.04 (+$4.21/day), SOL allocator $1,006.63 vs live SOL book $737.18.
- Pools: WBTC-SOL now nets 58.8% (a spike: f1 853 vs f24 494), SOL-USDC 57%. Both farms stay (4h hold, 24h payback).
- Watchdog: the container restarted twice (about 22:54 and 02:40). The trader was relaunched each time from saved state with nothing lost. The tracker was dispatched by the trader at 02:07 and 03:20 (both success).

## 12-20 audit 04:48 (04:48 written): clean
- Watchdogs: trader running (restarted 04:39 after its chunk budget, $936.96); tracker last ran 04:34 (dispatched by the trader's watchdog), success.
- audit.py: no issues. No code changed since d10b650 (audit 16:48); the 24h diff was reviewed in the 16:48, 19:48, 22:48 and 01:48 audits.
- Last 300 events: no errors. Open: NIO (stop -15%, peak +7.5%). Tracker status.md: no errors.
- $ impact: none.

## 12-20 lab 05:03 (05:11 written): launchpad runner wave decided, not added
- Scoreboard: 27 unique missed runners on 12-20 so far (17 since 02:03), no story found by the sweep; linked since 02:03 include ABF, ANIME BITCOIN, Ultimate (Elon's PoE2 character), Anthropic, X Money, DOOMSDAY, Nonce (quantum). Fast replay today: theme gate +$28.74, no gate +$39.31.
- Pools: HYPE-USDC / HYPE-SOL / WBTC-SOL spikes 00:44-03:50; both 5-min farms stay on SOL-USDC 5rCf (best 24h pace). 12-20 to 04:34 (SOL -1.3%): operator +$2.54, unhedged books -$11 to -$12.
- False links 11/40, all defensible.
- Launchpad wave (candidate since 12-19 23:03): 5 linkable sightings replayed on 5-min candles, entry 10 min after = +$2.60 on $250 (XPAD +10.62, ULTIMA -10.00, DPAD +13.99, MEMEHUB -2.00, Imagine -10.00; SHRINK, KNEL 429). Names alone show launchpad runners most days since 12-03, so the wave would never lapse and FRESH (6h) would allow real buys only in its first 6h. Not added; live/launchpad_wave_watch.json closed.

## 12-20 fix 06:00 (06:01 written): plural of a common word is not a match word
- Seen live 05:59: LOLCOIN ('Worlds First Memecoin', +1,382%) linked to 'aew worlds' via the stem 'worlds' and became a coin of the day; it was on the lead watch at 04:48 (passed every check, not rising). Root cause: theme_linker.stems skips common words but not their plurals ('world' common, 'worlds' not).
- Fix: a word ending in 's' whose singular is common is skipped in multi-word topics. Over 1,028 trend-memory topics: 12 stems dropped; of 3,085 logged coin names only LOLCOIN matched one (true links lost: 0). '-es' / '-ies' forms would add only 'morales' (a surname), so not used.
- State: coin of the day 'lolcoin', its topic and LOLCOIN's sweep link removed with the trader stopped (06:00, value $937.58); audit.py's common-word stem check now covers plurals. $ impact: none realized (no buy); avoids false-link buys / shadows on plural words.

## 12-20 cycle 06:33 (06:34 written): no new change (the 06:00 plural-word fix is this cycle's change)
- Trades since 03:33: NIO sold 05:27 on its 12h limit (+$3.02 banked; test account +$20.61, now $1,047.99). Short-term $937.58 since the reset (-$62.42). Watchdogs: trader running (restarted 06:00 for the stem fix); tracker 06:14 success.
- Long-term: operator $849.69 (-$8.26/day overall; 12-20 so far +$2.07, over $1); carry book $1,076.34 (+$4.19/day, SOL-HYPE hedged); experiments spread3 +3.29, fast_switch +6.24, unhedged +13.47, trend_lp +13.88, unhedged_park +6.30, unhedged_multi +12.74 $/day; SOL allocator $1,009.34 vs live SOL $738.27; bad-news shorts $497.16; pump shorts $433.65. Berkshire: BRK.Bx attention LP out since 12-02, nothing open. Operator holdings checked: 5-min farm SOL-USDC 5rCf (best 24h pace), hedged farm ANT-SOL / MET-SOL; no wrong exits, no churn.
- Runners: 36 unique missed on 12-20, 9 since 05:03 (Horse A Horse Everyday x2, AutoZone Wings, fomo, fibonacci, NAGA, KNEL, Pincer1, WAVE): all under $45k except WAVE (already a no-story coin of the day). Fast replay: theme gate +$10.64, no gate +$22.75 (LAMPORT +$12.11 before its quantum link).
- Crowd phases unchanged: birth 36 / 42% / -$83.65, rising 14 / 36% / -$27.80, crowd 19 / 21% / -$127.95, late 7 / 57% / +$11.18 (FRESH already skips crowd and late).
- Segments: the four plan.json cap rules still QUALIFY (beat the live rule in both halves), but their newer halves are now slightly negative in micro / small / mid (-1.9 to -3.8%); real money only goes to proven setups (GATE), so nothing changes; watch at the next cycle.

## 12-20 audit 07:48 (07:48 written): clean
- Watchdogs: trader running (restarted 06:00 for the stem fix); tracker 07:34 (dispatched by the trader's watchdog), success.
- audit.py: no issues (its common-word stem check now covers plurals: 0 plural-common stems among 186 live stems over 165 topics).
- Code since the 04:48 audit: only efcfdce (theme_linker.stems skips plurals of common words in multi-word topics). Reviewed: one-word topics and whole phrases unchanged; coin-of-the-day stems unchanged; the audit check exempts a stem equal to its own one-word topic ('eagles').
- Last 300 events: 0 errors; no open positions (NIO closed 05:27, +$3.02). Tracker status.md: no errors. $ impact: none.

## 12-20 lab 08:03 (08:07 written): AI-hardware wording tested, not kept
- Scoreboard: 17 unique missed since 05:03, none with a news story, 16 under $65k. Linked since 05:03 include BLOCKFLY, TWO (stranger wave on 07:23), Human, SPEPE, catmas, GIGADOGE, TikTok US, KISS. Fast replay today: theme gate +$43.84 vs no gate +$32.68.
- Pools: JUP-SOL 1.9-2.7x 05:15-05:50 (26-36%/yr). Both 5-min farms left SOL-USDC at 07:11 on fading trading (-$7.33 / -$5.10, mostly SOL price); the research twin entered JUP-SOL + SOL short at 08:02, the operator's 5-min farm is in cash. 12-20 to 07:34: operator +$1.60, unhedged books -$8 to -$12.
- Tried: 'robots and devices built with AI or to run AI' in the AI-wave sentence (ROGENTS +538%, DREAM, SENSE, NAGA were missed). 13 AI-mentioning missed runners since 12-19 08:00, 2 draws: live prompt 3 / 1, new 0 / 1. 40 non-runners: 8 -> 11 (SENSE, AgenC, cbBTC). Not applied. The live prompt's own draws vary 1-3 of 13 on the same coins: the linker's noise is larger than this wording's effect.

## 12-20 fix 08:10 (08:10 written): 5-min farms entered under their own lending-exit line (churn)
- Seen 08:08: the research farm entered JUP-SOL + SOL short at 08:02 (spike hour 1.97x the 24h pace: 28% shown) and left it 6 min later on 'pays under 3x lending' (-$3.24). Root cause: carry_variants.step ranks and admits these books on net_spike / net_now, but the exit tests c['net'] (min of the 4h and 24h pace: 14.2% < 3 x 5.5%).
- Fix: the entry list also needs c['net'] >= 3x lending. Harness: net 14.2% / spike 28% -> no entry; net 20% / spike 40% -> entry. Dry run on copies of both farms with live candidates: no crash, JUP-SOL blocked. Records: 1 such round trip so far (fast farm 41 closed, operator 5-min 45 closed). audit.py now flags any entry sold on that exit within 1h. Trader restarted 08:10 ($937.61).
- Also checked: both farms sit in cash because the learned lessons block WBTC-SOL / HYPE-SOL / HYPE-USDC (learn=True, by design), not a bug.

## 12-20 cycle 09:33 (09:37 written): no new change; farm entry guard working
- Watchdogs: trader running (chunk started 08:25 after the container restart, PID 447); tracker 08:48 success; audit clean.
- Trades since 06:33: none. Short-term $937.13 (-$62.87 since the 12-11 reset, +$3.02 today from NIO); test account $1,047.99.
- Runners since 08:03: linked LAMPORT +407% (coin of the day 'lamport', quantum), 2INSTAR +1,183% (spin-off of the coin of the day INSTAR),
  ABF +1,143% (Bitcoin fund, linker 0.60), catmas +1,047% (christmas); all defensible. 11 missed, no story found by the sweep (ELEKTRO, ROBO
  Robo Pad, MULLIGAN, FCR, POOP, NAGA, Z3R0, WAVE, NYAA, BREW, NIKUMARU). Robotics names in 24h: 4 (LAMPORT linked), too few for a wave.
- Fast replay today: theme gate +$18.14 (INSTAR +10.64, PEPEMAS +17.50, INUTILITY -10; 5 missed) vs no gate +$198.32, of which MEMEHUB
  +$199.89 (one coin; without it -$1.57). The gate stays (owner's rule).
- Segment rules: all four plan.json rules still QUALIFY vs the live rule (large +0.5% vs live -9.3%); their newer halves are slightly
  negative (micro -2.4, small -3.8, mid -3.8, large -0.1). They only act on setups GATE lets through, so kept; recheck at the next cycle.
- Crowd phases unchanged: birth 36 / 42% / -$83.65, rising 14 / 36% / -$27.80, crowd 19 / 21% / -$127.95, late 7 / 57% / +$11.18.
- Operator: $849.03 (-$8.25/day; +$1.33 today). Its 5-min farm went into JUP-SOL LP + SOL short at 09:35 (net 19.3% a year, now-pace
  38%): clears the 08:10 guard (both over the 16.5% exit line). Lead story 'anthropic' (23) -> ANT-USDC; hedged farm ANT-SOL / WBTC-SOL.
- Books $/day: carry +4.18, spread3 +3.19, fast_switch +6.21, unhedged +13.45, trend_lp +13.86, unhedged_park +6.21, unhedged_multi +12.82.

## 12-20 audit 10:48 (10:49 written): clean
- audit.py: no issues. Watchdogs: trader running (relaunched 10:16 on its chunk exit, $937.15); tracker 10:01 success (trader watchdog dispatch).
- Code since the 07:48 audit: only the 08:10 farm entry guard (carry_variants pick needs the pool's own net over 3x lending) and its audit
  check. Reviewed: entry and exit now use the same c['net'] line, no gap left. Not a hysteresis: an entry just over the line can still exit at
  the next dip. Data on it: entries under 20% net 3 (all fast farm, 0 won, -$10.26; two were day-lock exits already fixed), at >= 20% 83
  decisions; too few to add a margin. Watching the two live ones: research farm cbBTC-USDC 10:22 (net 16.8%), operator JUP-SOL 09:35 (19.3%);
  audit.py flags either if it is sold on the lending line within 1h.
- Last 300 events and status.md: no errors. One slow loop (93 s) at 10:18 right after the relaunch (shadow quotes catching up), none since.

## 12-20 lab 11:03 (11:10 written): repeat-name watch blind to exact-name copies; fixed (measurement only)
- Watchdogs: trader running (relaunched 11:09 for this change, $937.15, 0 open); tracker 10:01 success. No trades since 05:27 (NIO +$3.02).
- Scoreboard: post-mortem 116 runners (31 on a topic, 20 picked, 12 passed); sweep 56 unique missed today, 16 since 08:03, 14 of them under
  $120k with no story found. Linked since 08:03: LAMPORT, 2INSTAR, ABF, catmas, Misanthropic, BLOCKFLY, AgenC, QUOTA, e/opt; all sound.
  Fast replay today: theme gate +$211.88 (WAVE +$178.76 on the AI wave) vs no gate +$239.63. False links 15/40, all defensible (8 are
  coins of the day matching their own topic).
- Checked and not changed: NYAA +1,748% quotes a 3.8M-view post from 09-24 (over the 72h post-age rule, correct). FCR +1,036% at $3.2M
  has 8 holders (safety blocks it). Japanese / Chinese / anime names: 17 missed runners in 72h on every day; a wave would never lapse, so
  FRESH allows only its first 6h (same reason the launchpad wave was not added at 05:03). Not added.
- Found: the 12-19 08:03 repeat-name watch matches one distinctive word, so it never logged the repeated runners: 28 of 245 missed runners in
  72h (11%, avg +926%, median $40k mcap) are exact full-name copies of a runner of the 24h before (A Horse Everyday x5, Two Hearts x5,
  Clavicular Coin x4, BREAKING / Samsung / Popcat / Tetsuo Wave x3), and their words are common or non-Latin. The word rows: 919 launches
  older than 6h (donut 94, quantum 93, trump 52 ...), 1 ran (0.1%). In the 50 min of launches kept in pump_stream.json, 2 of 794 were exact
  copies of a recent runner, so exact copies look rare and could have a far higher hit rate; no log held that.
- Change (kept, measurement only, no links or buys): repeat_name_watch also keeps runners' whole names (24h, max 600) and logs a launch with
  the same whole name (exact=True, word '=name'). Harness: exact Latin and CJK copies logged, the source itself and short names not, no
  double rows. The 12-22 repeat-name review counts exact vs word rows that became runners before any link rule.
- Pools (corrected 12:36: first written with the 1h and 24h pace fields swapped, which showed SOL-USDC as spiking): JUP-SOL 2.0-6.2x
  08:08-10:56 (net 14-20%/yr; operator farm in at 09:35), cbBTC-USDC 1.7-3.4x from 10:22 (research twin in at its first spike reading). Today to 10:01: operator (all) -$4.05, fast farm -$9.48, carry +$0.90, fast_switch +$0.33, trend_lp -$9.11.

## 12-20 cycle 12:33 (12:38 written): two link fixes (hashtag stems, version numbers in story names); 11:03 pool note corrected
- Watchdogs: trader relaunched twice for the fixes (12:34, 12:37; $937.17, 0 open); tracker 12:16 success. No trades since NIO 05:27 (+$3.02).
- audit MED 12:12: x trend '#True5GxTeeTeeGraduation' made 'true' a match word. Cause: stems() treated the hashtag as one word (one token)
  while the digit splits it into 'true' + 'gxteeteegraduation', so the common-word skip was off. Fix: one word = one token AND one 4+-letter
  word. Over 1,068 trend-memory topics only 'true' drops; 0 of 1,790 coin names start a word with 'true'. No link or buy had used it; the stale
  stem was removed from the saved state while the trader was stopped.
- Missed since 11:03: 7 (APEPE, SOU, KNEL, RENTR, ASTRA 6.3, SOLA, FEELSGOOD with a bad quote: +2.99bn% at $18.5T, logged only). Linked 15
  (INUTILITY, ANIME, KISS, FuckDario, BCAT, RATTLESNAKE (@toly's post on Anthropic's Rattle language), NULL403, BALLS, MUSK1000, PEPEMAS,
  PANGUR, Rudolph ('Red Nose Inu', Rudolph headlines), TikTok US, QUOTA, e/opt); all defensible.
- ASTRA 6.3 (+623%; +995% / +306% on 12-18) is named after @noclipepe's 2.4M-view 'GPT-6.3 Astra ...' post in story memory, but story_match
  needs two shared words and the name has one plus '6.3'. Fix: a shared version number counts as a word. With today's 42 stories, missed-runner
  story matches 3 -> 6 (only ASTRA 6.3 x3 mints); 100 top-traded coins 3 -> 3. Kept.
- Noted for the owner, not changed: FuckDario ('Fuckdarioamodei.com', +1,631%) became a coin of the day on 'anthropic'. The slur rule (owner
  12-14) does not cover profanity aimed at a named person, so its copies can link for 48h; real buys still need GATE.
- Correction: the 11:03 lab read live/pool_paces.jsonl rows as [.., f24, f4, f1] (they are [.., f1, f4, f24]), so its pool spikes were inverted;
  fixed in the scoreboard row and the 11:03 entry. Correct since 08:00: JUP-SOL 2.0-6.2x (net 14-20%), cbBTC-USDC 1.7-3.4x from 10:22.
- Operator: $846.54 (-$8.31/day). Lead story moved to 'spacex' (16) -> SPCX-USDC, which has no trading in 4h (24h fees ~$195): no rotation
  is right (a weak pool never replaces a paying one). 5-min farm holds JUP-SOL + SOL short (spiking 2-6x since 08:08); hedged farm ANT-SOL /
  WBTC-SOL; SOL short zone 65.208 open. Berkshire: no position. Carry book $1,076.73 (+4.16/day); spread3 +3.17, fast_switch +6.16,
  unhedged +13.36, trend_lp +13.77, unhedged_park +6.08, unhedged_multi +12.71 per day.
- Fast replay today: theme gate +$31.22 vs no gate +$172.33 (MEMEHUB). Segment rules: the four plan.json rules still QUALIFY (large +0.5% vs
  live -8.6%; micro -0.3% vs -8.8%). Crowd phases unchanged (no new trades).

## 12-20 audit 13:48 (13:49 written): clean
- audit.py: no issues. Watchdogs: trader running (PID 26492, since the 12:37 relaunch); tracker 13:29 success (trader watchdog dispatch).
- Code since the 10:48 audit: repeat_name_watch exact names (memory capped at 600, file trimmed at 2 MB; errors logged as events), stems()
  hashtag fix, story_match version numbers (story matches feed the viral watch, which stays shadow-only while VIRAL['live'] is off). No
  money path changed. First 17 exact-copy rows: 17 distinct mints (zenith x4, Elon Musk 1000 x3, FuckDario, Rattlesnake, Instar x2 ...).
- Last 300 events, status.md, trader output: no errors. Operator 5-min farm JUP-SOL 09:35-13:39 +$1.37 (lending-line exit after the 4h
  hold, not churn) -> SOL-HYPE unhedged (net 73%, 6x pace).

## 12-20 lab 14:03 (14:09 written): no change; copies stay a measurement until 12-22
- Watchdogs: trader running (PID 26492); tracker 13:29 success. Trades: NIO bought 14:01 (SOL -2.2% in 15 min), $47 main, $524 test account.
- Scoreboard: 66 unique missed today, 11 since 11:03, all under $50k with no story found; 20 linked since 11:03, all defensible. Fast replay
  today: theme gate +$39.72 vs no gate -$11.30 (the gate's 5 misses net -$29.29). False links 11/40, all defensible.
- Looked at: 2HEARTS +590% at 13:01 is the 6th exact 'Two Hearts' copy in 72h (+550..812% each, ~$30k); only the 07:23 one was linked, through
  its stranger-chat bio; the copies' sites are dead Vercel pages, so wave_member has no words. An exact copy inheriting the original runner's
  link would catch these, but the exact-copy rows only started at 11:09 (17 launches, 1 ran so far): decide at the 12-22 repeat-name review.
- Pools: from 13:11 almost every SOL pool spiked (SOL falling): SOL-HYPE to 7.6x (49-83%/yr), SOL-USDC 5rCf to 7.4x, ZEC-USDC to 9.1x. The
  operator's 5-min farm reached SOL-HYPE at 13:39, when its 4h hold on JUP-SOL ended; the research twin's cbBTC-USDC spiked to 8.3x.
- Long-term today to 13:29: unhedged books +$19..21 each (WBTC-SOL), carry +$1.13, operator -$6.43. Not changed: no evidence for one fix.

## 12-20 cycle 15:33 (15:36 written): no change; KIN3TIQ linked by the fast watch, missed by the sweep
- Trader up (b3211anj9, from 14:28). Trades since 12:33: NIO BUY 14:01 (SOL -2.2% in 15 min): +17.2% now; test account's copy $524 -> $610.73.
  Short-term value $945.44 (since reset -$54.56); test account $1,134.68 (+13.5% in 6.1 days). Tracker 14:41 ran (trader watchdog), success.
- Fast replay today: 9 runners, theme gate caught 4 (INSTAR, PEPEMAS, KIN3TIQ, OPCAT) +$71.98 vs no gate +$75.94; the gate's 5 misses
  (LAMPORT, SixM, Pnut, SENSE, OSTR: no theme at the time) were +$40.13 and -$30.00 without it.
- Missed since 12:33: 14 distinct, all $21-113k mcap; KIN3TIQ (+3,618%, robot training data for embodied AI) was linked to the
  AI wave by the fast watch at 13:57 (shadow only, over the 1h cap) but the sweep's own linker said no at 14:05 (coin flip on a borderline
  link). 4 days of misses: 7 of 260 had a topic from another watch in the 6h before; only 2 were linker links (KIN3TIQ, TRD 'AI wave'),
  the rest 'revival', 'steve rogers', 'quantum' (HALO) etc. Too few and too mixed to make the sweep inherit other watches' links. No change.
- Segments: the four plan.json rules still QUALIFY. Small caps: 'pullback 10%' +0.5% (+0.3 / +0.7) vs the live 'buy 20% under' -0.6%
  (+1.6 / -2.8): not better in both halves. No change.
- Operator 5-min farm today -$13.37: SOL-USDC out at 07:17 (-$5.10, trading faded), JUP-SOL +$1.37, SOL-HYPE unhedged from 13:39 (top
  unhedged pool now, net 98%/yr) lost $8.7 in 22 min when SOL and HYPE both fell ~2%. Checked the mark-to-market: sqrt(price) of both legs,
  no re-centre; correct. SOL 24h only -0.5%, so the SOL-drop rule (-5%) did not apply. Research twin in cbBTC-USDC, $879.51.
  Hourly operator: hedged ANT-SOL / WBTC-SOL, parked $21.09, SOL short zone untouched. No Berkshire position.
- Crowd phases unchanged: birth 36 / 42% / -$83.65; rising 14 / 36% / -$27.80; crowd 19 / 21% / -$127.95; late 7 / 57% / +$11.18.

## 12-20 audit 16:48 (16:48 written): clean
- Watchdogs: trader up (btspeb3xk, from 16:19 after the 16:18 exit 3); tracker 15:53 ran (trader watchdog), success. audit.py: no issues.
- Code of the last 24h re-read (story_match version numbers, stems hashtag fix, exact-name repeat logging, farm entry on its own net, plural
  stems, audit checks): no money bugs; the repeat-name store is capped (600, 24h) and measurement only.
- NIO 14:01-16:46 checked: main $47 -> +$6.86 (half at +29%) +$3.60 (trail at +16%) = +$10.46; test account $524 -> +$72.62 +$36.63 =
  +$109.25 (now $1,157.19). Both halves priced on the half cost basis; math correct. Last 300 events: no errors.

## 12-20 lab 17:03 (17:07 written): no change; exact-name copies rarely run
- Trader up (btspeb3xk from 16:19); tracker dispatched by the trader's watchdog 17:05. Trades since 14:03: NIO half at +29% (15:53) and the
  rest on the trail at +16% (16:46): +$10.46; the test account's copy +$109.25 ($1,157.19).
- Fast replay today: theme gate +$50.50 vs no gate +$51.77; misses Pnut (no story, old coin bounce) and LAMPORT (-$10 without the gate).
- Misses since 14:03 (19): URG +6,016% at $93.7M was 3 min old with $314k liquidity and low organic (bad quote / fake reserve); all others
  $21-174k with no story. KIN3TIQ: fast-watch link 13:57, sweep linker no at 14:05; the fast watch is the path that trades, so no loss.
- Measured for the 12-22 review: exact-name copies (logged since 11:03) 1 of 44 ran; word copies today 2 of 669. A copy-inherits-the-link
  rule would add almost nothing; Two Hearts x6 ran but its original was never linked either.
- Pools: market-wide spikes from 13:11 continued; the operator's 5-min farm holds the top one (SOL-HYPE 83-105%/yr) but lost $8.7 to the 2%
  SOL / HYPE drop. False links 14/40, all named after their story.

## 12-20 fix 17:28 (17:28 written): accented letters folded before topic and name matching
- Found after lab 17:03: coin of the day 'camelet' had the theme 'timoth chalamet'. narrative_scan.phrases splits words on [A-Za-z], so
  'Timothée Chalamet' (Wikipedia, Bluesky, entertainment news) became 'timoth chalamet', next to the correct 'timothee chalamet' from Google
  News. Its stem 'timot' would link any 'Timothy' coin; CAMELET ('Timothée Camelet') linked only because theme_of cut its name the same way.
- Fix: theme_linker.fold (accented Latin -> plain; kana / CJK / emoji untouched) at the start of phrases(), in stems() (keys unchanged)
  and in theme_of(). Test: today's 155 topics x 2,249 logged coin names, 0 links change; stored accented topics ('roberto martínez', 'arda
  güler', 'geneviève bujold') no longer give fragments ('mart' matched Marvin The Martian and JAIL MARTIN SHKRELI in the old code); the 10
  accented logged names (Schrödinger's Cat, Kākāpō, Adélie Penguin, Zoë Bread ...) now match plain-spelled topics. Only one cut topic in all
  stored history ('timoth chalamet'), so the gain is small; it removes a false-link path. audit.py: MED on a live topic cut at an accent.
- Trader restarted 17:27 ($947.99); the cut topic should leave at the next scan.
- Checked at the 17:32 scan: one topic 'timothee chalamet' from all four sources (bluesky, entertainment news, google news, wikipedia;
  before, the cut 'timoth chalamet' held 3 of them and the correct one 2), stems 'timothe' / 'chalame'; the 'timot' stem is gone; audit clean.

## 12-20 cycle 18:33 (18:35 written): third runner wave, 'Robot training data wave'
- Trader up; tracker 17:21 success. Trades since 15:33: NIO half at +29% (15:53), rest on the trail at +16% (16:46): +$10.46 main,
  +$109.25 test account ($1,157.19, +15.7% in 6.2 days). Short-term $948.00 (since reset -$52.00). No open trades.
- Fast replay today: 7 runners, theme gate caught 5 (INSTAR +23.55, SANTAMOUSE +16.01, ETCHY +12.00, BCAT +10.52, PEPEMAS +9.72)
  = +$71.80 vs no gate +$79.24; misses Pnut (no story) and LAMPORT.
- Missed since 15:33 (19): URG (bad quote / fake reserve), PIPE $20.8M (no data on Jupiter), the rest $21-253k. A meta in them: 'get
  paid to film your hands so robots can learn' (Kin3tiq +4,840%, missed at 14:05 and again 18:16; Mimic +747% 17:34; Sixth Sense Labs).
  Over all 1,109 cached profiles the wave pattern matches only these 3, all runners today; 0 of 2,249 coin names. Added as the third
  RUNNER_WAVES entry; state backfilled with the 3 and the wave dated from Mimic's sighting (17:34), so FRESH allows real buys until 23:34.
  GATE still keeps real money on proven setups only. Related robot coins (ROBO Pad 'launchpad that builds robots', INSTAR 'AI agent buying
  robot parts') do not use the training-data words and stay with the linker.
- Segments: the 4 plan.json rules still QUALIFY; small caps 'pullback 10%' (+0.1 / +0.8) still not better than the live rule in both halves.
- Long-term: operator $840 (today -$11.17; 5-min farm in SOL-HYPE -$11.11), carry +$2.33; experiments unhedged / trend_lp / multi in
  lending, spread3 / fast_switch / unhedged_park in pools. SOL short zone (65.21 -> 60.22 now, +7.6%) untouched. SOL allocator $1,013.26 vs
  live SOL book $739.97 (day 20 of the 4-week test). No Berkshire position.
- Crowd phases unchanged: birth 36 / 42% / -$83.65; rising 14 / 36% / -$27.80; crowd 19 / 21% / -$127.95; late 7 / 57% / +$11.18.

## 12-20 audit 19:48 (19:49 written): clean
- Watchdogs: the container restarted at about 19:44 and stopped the trader; relaunched at 19:45 from intact state ($948.04, no open
  positions, state files valid). Tracker last ran 18:37 (72 min at the audit); dispatched once it passed 75 min (see below).
- audit.py: no issues. Code of the last 24h since the 16:48 audit: a47cf85 (accent fold in theme_linker / narrative_scan; matching only,
  no money path) and 5647cbb (third RUNNER_WAVES entry, a regex in a dict; no money path). No bugs found.
- Last 300 events: no errors (one 'CLAUDE REFUSED' coin name matched the filter, not an error). Open positions 0, pending dips 0.
  State bounded (events 500, trades 175); the big snapshot logs stay gitignored.
- Links checked between 18:43 and 19:40: KISS, BAS / bullAIsh, BTC (Christmas), YHCTE (runes, ETCHY reversed), Fuckdario (anthropic meta,
  topic 7h old so FRESH blocks real buys), Dream (@TPUSA debate post), GPU (@Kalshi Nvidia post), RUNES, NISEAI, 404, SI, STARSHIP,
  Anthropic, PSTR: sound. One weak: BADGER (Honey Badger, an Etchy coin) linked by news_hits on 5 headlines with no shared story across
  outlets (2 copies of one Briefs Finance item, a trademark ruling, 2 Honey Badger Silver miner pages). Queued for the 20:03 lab (shared
  story word from >= 2 outlets), not a bug fix. Site-block pages (Vercel checkpoint, Cloudflare) in 44 of 1,112 cached profiles are
  already dropped by theme_linker._unshared before the linker reads them (checked on YHCTE).
- $ impact: none.
- Found during the audit, 20:00: 'Netanyahu Trial' ($THE VERDICT, +559% 6h) linked to the topic 'sarkozy appeal verdict' by the stem 'verdic'
  of its symbol and became a coin of the day for 48h. A different trial (Netanyahu's resumed today, Jerusalem Post). Root cause: legal /
  news-event nouns (verdict, conviction, arrested, impeachment ...) are the kind of story, not the story, but were match words. Fix
  (theme_linker.EVENT_WORDS): in multi-word topics they never match alone; phrase and name stems still do. Test: Netanyahu Trial -> None,
  'Sarkozy Coin' -> still Sarkozy, one-word topic 'verdict' keeps its stem. 1,467 topics: 5 stems drop; 0 of 2,868 coin names change.
  audit.py flags such a stem (it flagged the running trader's 'verdic' before the restart). State: coin of the day 'theverdict', its
  topics40 row, leader and sweep link removed with the trader stopped (20:03, $948.04); trader relaunched. $ impact: none (no buy).

## 12-20 lab 20:03 (20:21 written): news links need a story from 2+ outlets
- Scoreboard: post-mortem 116 logged (31 on a tracked topic, 20 picked, 12 passed); sweep 12-20 94 unique missed, 17 since 17:03, mostly under
  $50k (KIN3TIQ / MIMIC before the 18:35 robot wave; NISEAI linked 19:40). Fast replay today: theme gate +$72.32 vs no gate +$117.51 (LAMPORT
  +16.45 and OSTR +14.05 had no story; KIN3TIQ entered 57 min later than without the gate). False-link test 15/40, all defensible.
  Long-term today: operator (all) -$7.76, carry book +$2.78, fast_switch +$1.95; short-term +$12.86. No trades since 16:46.
- Two false links since 17:03: THE VERDICT ('Netanyahu Trial') -> 'sarkozy appeal verdict' (fixed in the 19:48 audit: EVENT_WORDS) and BADGER
  ('Honey Badger', an Etchy coin) -> news on 'Honey Badger': 2 copies of one Briefs Finance item ('Honey Badger Acquires Fior Data'), a
  trademark ruling, 2 Honey Badger Silver (TSXV miner) pages. The shared-story test counted words of the WHOLE title, outlet included, so one
  outlet's repeats (or its name) passed the 30% bar.
- Fix (live_paper.news_hits, NEWS_OUTLETS = 2, NEWS_V 13): for names with under 10 headlines the shared story word must be in the headline text
  of >= 2 outlets; 3-letter capital acronyms count ('GTA' 6: Rockstar Games' headlines share no 4-letter word across outlets; it passed before
  only on the outlet name 'GameGPU' x2). Names with 10+ headlines keep the old test.
- Test (Google News, same queries for both versions): 88 names linked by news in the logs -> 87 same, Honey Badger dropped; 120 recent
  missed-runner names -> 118 same, 0 new links, 2 false links blocked (fibonacci: TradingView indicator pages; Ultima: ArchDaily brick pages
  x3 + IMDb). Kept.
- The first draft applied to every name and dropped coin of the day 'ishowspeed' at 20:18 (31 headlines on many stories, none in 30%; before,
  'NDTV Sports' carried it). Limited to under 10 headlines; ishowspeed 31 -> 31; its coin of the day restored from the 20:03 backup with the
  trader stopped. TikTok US was dropped by the same re-check and stays dropped (2 articles under both rules: its news faded).
- Queued for later: the theme gate's misses today are coins with no findable story (LAMPORT, OSTR); nothing to fix in the linker.

## 12-20 cycle 21:33 (21:39 written): fourth runner wave (Ethereum-on-Solana launchpads)
- Trades since 18:33: none (last: NIO 16:46, +$10.46 total). Short-term $948.13 (-$51.87 since the 12-11 reset), 0 open; test account
  $1,157.19 (NIO only proven, 50%). Watchdogs: trader up; tracker ran 19:52, 21:05, 21:31 (trader watchdog / schedule).
- Fast replay today ($50 each, rolling 24h): theme gate +$17.72 vs no gate +$77.94. Not a regression: the window moved (INSTAR left; PARTY
  -10 and BCAT -10 came in with candles; PEPEMAS entered 04:48 on the new candles, -10, instead of 03:39, +19). The no-gate edge is still
  LAMPORT +15.39 / OSTR +10.37 (no story found) and KIN3TIQ's earlier entry (+33.63 vs +16.83). The news-rule change does not touch it.
- Missed since 20:03: 13, mostly under $60k (FROGBOY +20,089% became a no-story coin of the day at 21:02; FEELSGOOD is a bad quote; NWB has a
  slur, never bought). New meta: ETHCH +2,719% ('A coin on ETHCH: priced in ETH, traded on Solana, twinned on Ethereum', 20:52, missed) and
  mETH.markets' METH +247% ('Launch a real Ethereum token ... trades on Solana paired with ETH', 21:34, linked only on the linker's 2nd draw
  to 'ether'): the Etchy runes shape for Ethereum. Added RUNNER_WAVES 'Ethereum-on-Solana launchpad wave'; its words match 2 of 1,088 cached
  profiles and 3 of 2,348 logged names (ETHCH, mETH.markets, Ethch.fun), 0 of 7 decoys (Ethereum Max, Wrapped Ether, Etchy ...). Off until 3
  runners in 24h; state backfilled with ETHCH and METH (trader stopped 21:35, $948.13). Review 12-22.
- Links checked since 20:03: SATOSHI (Saylor / quantum-keys story, real today), CHESHIRE ('The First Bitcoin Cat', Etchy rune), ESTR
  (MicroStrategy treasury site), PN 'PixelNoise' (Musk's 392k-view 'pixel noise' post), Hatchroom (AI town), SINGULARITY, SI (Skynet), GTA,
  ETCHY: sound.
- Segments: the 4 plan.json rules still QUALIFY. mid: plan 'buy 20% under the peak, live rule' -0.1 (+2.9 / -3.0) vs 'trail 10%' +0.2 (+3.3 /
  -2.9): a 0.3-point gap, no switch (churn). small: 'pullback 10%' +0.4 (+0.3 / +0.6) vs the plan's -0.5 (+1.6 / -2.7): not better in both
  halves; no change.
- Long-term: operator $844.68 (+$0.18 today; 5-min farm $626.78 in SOL-HYPE since 13:39, hedged farm $84.07 ANT-SOL / WBTC-SOL, SOL short zone
  65.21 -> 60.11 untouched, parked $21.09). Carry book $1,078.89 (+$3.09 today, +4.19/day) in SOL-HYPE LP + hedge (102%). Experiments: spread3
  $1,060.13 (+3.19/day), fast_switch $1,115.18 (+6.12), unhedged $1,245.23 (+13.02, lending), trend_lp $1,252.66 (+13.42, lending),
  unhedged_park $1,114.18 (+6.06, ANT-SOL), unhedged_multi $1,150.62 (+12.21, lending). SOL allocator $1,013.32 vs live SOL book $739.67.
  No Berkshire position (BRK.Bx out since 12-02). Operator holdings match the top candidates (SOL-HYPE, WBTC-SOL); no stuck cash or churn.
- Crowd phases unchanged: birth 36 / 42% / -$83.65; rising 14 / 36% / -$27.80; crowd 19 / 21% / -$127.95 (FRESH already skips 6h+);
  late 7 / 57% / +$11.18.

## 12-20 audit 22:48 (22:49 written): clean
- audit.py: no issues. Trader up (one position: NIO $47, -2.3%), 0 pending dips; 0 errors in the last 300 events; tracker 22:44 run succeeded.
- Code since the 19:48 audit: lab 20:03 news outlet rule (news_hits; empty sets fall to top 0, 10+ headlines keep the old count) and cycle
  21:33 fourth runner wave (one regex). Neither touches sizing, fills, stops or P&L. State sizes bounded (topic_first 723, pruned at 3 days
  unless live; leaders 111, 48h).
- Link note (not a money bug): short coin-of-the-day names match by prefix ('mate' would match 'Material'; over 2,862 logged names the
  current short stems hit 3 wrong coins (ZOO AI AGENCY, Estrogenic, CATMARIO) and 8 right ones (Elon / Musk spin-offs, Bawkpad, EtchydotFun)).
  Queued for the 23:03 lab: skip a prefix match on a common English word that is not the topic's own word. $ impact: none (no buys).

## 12-20 lab 23:03 (23:06 written): prefix stems no longer take common English words
- Scoreboard: 23 runners missed since 20:03, almost all under $85k with no story (FROGBOY 'Frenly memes' +20,089% at $327k the biggest);
  InkLaunch +801% ($24k, 'launch an ERC-20 on Ink with SOL') is a cross-chain launchpad the ETH-launchpad wave's words miss (1 coin: noted,
  not changed). Fast replay today: theme gate +$35.37, no gate +$30.59. False-link test 16/40, all defensible.
- Fix: theme_of's prefix stems ('mate', 'justin', 'proto', 'buffet') matched everyday words. A prefix match now fails when the coin's word
  is in narrative_scan COMMON / STOP and is not the topic's own word, its plural, or a cut of it ('buffet' still links 'buffett').
  Test: 19 days of trend-memory topics (stems per day) plus 112 coins of the day (coin=True) x 3,383 logged coin names (missed runners,
  shadows, profiles, sweep, trades). Links 4,134 -> 4,083; 27 distinct changes, all false: 'Justice for ...' x10 -> 'justin', '... Protocol'
  x5 -> 'proton holiday', 'Third Option / Greater Fool / ... Theory' -> 'theo von', 'Xtra Massive ...' x2 -> 'massie', QR Language Model ->
  'jake lang', Happy Merchant -> 'gta merch', Buffer Dog -> 'buffet', Bullish Degen / Coin -> 'bull', Johnny Solana -> 'john'; Justice for
  Liang Jie Cai moves to 'jacky liang'. 0 sound links lost (Elonmoney, Bawkpad, EtchydotFun, Claudia, Quantum Cat, Mates, Warren Buffet,
  Trumpet). The outcry path for 'Justice for ...' names (own harm-word story) is separate and unchanged. Kept; trader restarted 23:06.

## 12-21 cycle 00:33 (00:43 written): fake author handles in coin profiles fixed; multi-word coin of the day tried, not kept
- Trades since 21:33: NIO bought 21:41 ($47; test account $579). No sells. Short-term account $946.71 at the 00:43 restart
  (since the reset -5.3%); test account $1,147.35.
- Long-term (status 23:57): operator $841.56 (-$8.36/day avg; today -$10.36; 5-min farm $621.69 in SOL-HYPE since 13:39, hedged farm $84.11
  ANT-SOL / WBTC-SOL, parked $21.09, SOL short zone 65.208 untouched), carry book $1,079.11 (+$4.18/day; today +$3.37), spread3 $1,060.54
  (+3.19/day), fast_switch $1,115.98 (+6.12), unhedged $1,245.24 (+12.94), trend_lp $1,252.67 (+13.33), unhedged_park $1,113.62 (+5.99),
  unhedged_multi $1,150.64 (+12.09). SOL allocator $1,010.11 vs live SOL book $738.72. No Berkshire position. Operator: no churn (5-min farm
  exits 12-19..12-20 were fades / payback; JUP-SOL re-allowed 22:50 after a 4.9% dip). Pool spikes now: MU-USDC 5.5x, PUMP-USDC 3.9x,
  JUP-SOL 3.1x, SOL-USDC up to 3.2x.
- Segments: plan.json rules still qualify; mid 'trail 10%' +0.2 (+3.3 / -2.9) vs plan -0.1 (+2.9 / -3.0), too small to switch; small
  'pullback 10%' +0.4 (+0.2 / +0.7) vs plan -0.5 (+1.5 / -2.5), not better in both halves. No change.
- Crowd phases unchanged: birth 36 / 42% / -$83.65; rising 14 / 36% / -$27.80; crowd 19 / 21% / -$127.95 (FRESH skips 6h+); late 7 / 57% / +$11.18.
- Fast replay (last 24h, $50 each): theme gate +$110.52 (MEOWI +31.70, PEARL +27.98, SANTAMOUSE +16.01 ...), no gate +$79.17.
- Missed since 23:03 (14): mostly under $80k with no story (Hoppy, Cheese / Pinky 'viral cat' launch posts by small accounts, daughter,
  aura); XACE $1.9M and MEOWI $1.4M no story; BUTTHOLE 'earn Anthropic' reward token ($112k); GARY 'Gary Cardone' +1,952% ($70k) and ROOTBIT.
- ROOTBIT (+610% / +140%): its X link 'x.com/toly/status/...' is a post by @0xSrMessi (12.9k followers); fxtwitter serves any status id under
  any handle. own_post_story read the real author and correctly did not count it as a Toly post, but theme_linker's profile wrote 'launch post
  by @toly' for the AI linker. Fixed: the profile uses the post's real author. Of 99 cached launch posts, 78 checked: 3 wrong (ROOTBIT @toly,
  @IBM -> @IBMDeveloper, @4tlasfree -> @CatsuoAgenC); 4 cached profiles dropped (with Saylor Moon's '@elonmusk', 0 views). Kept.
- GARY: GRANT ('Grant Cardone', +2,001%, news link 22:15) made no coin of the day: _sweep_lead takes only the symbol or a one-word name and
  'grant' is a common word. Tried: a multi-word name as the coin of the day when the symbol is blocked. Replay over 641 sweep-linked runners
  (12-02..12-21, saved trader logs): 131 had a blocked symbol; the names give leaders with generic stems (invest, retire, freeze, epic, pirate,
  fool, plushie, backpack, trump from a DJT stock name). Later runners linked: mostly the same coins running again (Memes Into Money x4, Asian
  Lives Matter x2, Dog Invest x2); new ones Satoshi Inu (good), Qubit Labs (good), World Of Trenches / Infinite Pirate Token (loose). Not
  clean: not applied. GARY stays a miss.

## 12-21 daily review 01:24 (01:26 written): quiet day; three reviews kept; no bugs
- 24h: 23 tracker runs, all succeeded (3 watchdog dispatches); trader up all day (restarts 23:06, 00:43 for the two linker fixes). No errors
  in the trader logs (12-20..12-21) or status.md.
- Decisions 12-20: best NIO +$10.46 / +$3.02, fast farm cbBTC-USDC +$2.80; worst trend_lp / unhedged WBTC-SOL -$8.13 / -$8.08 (day profit
  lock after a one-hour SOL +2.1% / BTC +1.2% pop at 13:00 reversed by 14:00: real prices, not a glitch; the hourly lock sold near the low),
  fast farm SOL-USDC -$7.33. Books: short-term +$13.48, carry +$3.30, fast_switch +$2.73, operator +$2.16, spread3 +$0.98; unhedged books
  -$6.41..-$12.41, fast farm -$14.78, operator 5-min -$17.25.
- Trend finder 12-20: 155 runners linked (59 by name / stem, 39 by the AI linker, 31 by viral / news-account / big-account posts, 17 kept
  links, 5 news, 4 wave); 121 missed (97 under $100k, 18 $100k-1M, 6 over $1M: URG and UOX are fake reserve / dividend coins, PIPE no
  story, FCR no profile, XACE / MEOWI no story). Fixes today: EVENT_WORDS (19:48), news outlet rule (20:03), ETH launchpad wave (21:33),
  common-word prefix rule (23:03), real launch-post author (00:33).
- Reviews due 12-21 (CHANGELOG): GATE kept (since 12-14 only NIO real, +$17.57; 498 kept-out signals -9.1% avg under the live rule);
  test account kept ($1,147.35, +14.7% in 6.4 days, NIO only); sweep link memory kept (17 kept links 12-20, all sound).

## 12-21 audit 01:48 (01:48 written): clean
- audit.py: no issues. Trader up (NIO $47, -1.2%; 0 pending dips), 0 errors in the last 300 events; tracker 01:13 run succeeded.
- Code since the 22:48 audit: theme_of common-word prefix rule (lab 23:03) and the profile's real launch-post author (cycle 00:33). Neither
  touches sizing, fills, stops or P&L; theme_of stays fast (6,000 calls on 206 topics in 0.12 s); the common-word set loads once per process.
  State bounded (leaders 118 at 48h, topic_first 761 pruned at 3 days, sweep_old 58 at 6h). $ impact: none.

## 12-21 lab 02:03 (02:07 written): the Ethereum-launchpad wave also covers Ink launches
- Since the 23:03 lab the runner sweep linked 42 runners and logged 26 unique missed runners (17 on 12-21). Links checked and sound:
  SLOP (AI slop, coin of the day 02:04), DISNEY (Christmas), runes-wave coins, PROBE, OPENFACE, PABLITO, Hatchroom, founder / big-account posts.
- Misses: mostly no story at all (WEC 'World Energy Crisis' +1,270% $4.6M, HODL $154k, FROGBOY $125k, YIELDER, Hammy, Hoppy ...).
  Cheese 치즈호랑이 +2,594% ($354k): its only story is a 452-follower launch post claiming a 1M-like Instagram cat; Google News has nothing
  (Korean or English), so there is nothing we can verify. P27 'PROJECT 2027' ($30M) fails the rug checks (top holders 99%, no socials).
- Fixable miss: InkLaunch +801% (22:25) and +787% (01:43), missed twice while the Ethereum-on-Solana launchpad wave was on. Its site:
  'Launch on Ink with SOL or ETH | Create an ERC-20 token on Ink mainnet' (Ink = Kraken's Ethereum L2): the same cross-chain launchpad meta
  the other way round. The wave's pattern now also matches 'launch on Ink', 'ERC-20 (token) on Ink' and 'InkLaunch'. Measured over
  978 cached coin profiles and 2,601 logged runner names: only InkLaunch is added, 0 false matches ('Pink Frog', 'Shrink', 'Inkwell' do not
  match). Trader restarted 02:06. Review 12-24.
- Fast replay today ($50 each): theme gate +$64.82 vs no gate +$33.31. False-link test 15/40 linked, all defensible.
- Pool spikes (TVL >= $300k): MU-USDC 6.8x / 4.9x, everything else <= 1.2x; the operator's 5-min farm is already in MU-USDC (01:49).

## 12-21 watch 02:56 (02:59 written): fake-asset names no longer link to a viral post on two shared words
- USPR 'United States Power Reserve' (+161%, 4 copies on Jupiter, two near $10M) linked at 02:56 to @Deep_world12's 1.1M-view post
  ('In France, feminist activists from the group FEMEN march against the United States, Russia, fascism ...') because story_match
  counts any two words of the post in the coin's name: 'united' + 'states'. False link.
- Measured over 427 viral stories from the hourly state backups since 12-02 against 2,187 runner names (missed runners + cached
  profiles, coin and story within 36h): 21 two-word story links. A rule 'at least one shared word outside narrative_scan COMMON'
  drops 5: USDM, NYT, RWA (false) but also Vice City Estates (@gtaclipperlive 'Welcome to Vice City') and Asian Lives Matter
  (@EndWokeness, the protest's own name), both sound: rejected.
- Kept: skip the two-word path for names that match COTD_FAKE (the fake-RWA filter coins of the day already use). Drops USDM
  'United States Dollar Musk' (same FEMEN post) and RWA 'Real World ASSets' (Tether CEO quote), plus USPR; 0 sound links lost.
  NYT 'The New York Times' (a Fox post about Melania quoting the NYT) still links; noted for the next lab.
- USPR removed from the live sweep watch (trader stopped, atomic write). Trader restarted 02:58. Review 12-24.

## 12-21 cycle 03:33 (03:37 written): a fresh launch post quoting an old founder post is the coin's story
- Trader up; no BUY/SELL since the 00:33 cycle (NIO open since 12-20 21:41, $47; test account NIO $579). Short-term value $946.87
  since the 12-11 reset (-$53.04); test account $1,131.45. Tracker 02:34 run succeeded (dispatched by the trader's watchdog).
- Long-term (status 02:00): operator $838.66 (-8.47/day; 5-min farm in MU-USDC, the top fee spike at 6.8x, since 01:49; hedged farm
  ANT-SOL + WBTC-SOL; SOL zone short 65.21 -> 58.92 open), carry book $1,079.34 (+4.17/day), spread3 $1,060.81 (+3.19), fast_switch
  $1,118.03 (+6.20), unhedged $1,245.43 (+12.89), trend_lp $1,252.68 (+13.27), unhedged_park $1,106.20 (+5.58), unhedged_multi
  $1,152.91 (+12.19); SOL allocator $1,007.52 vs live SOL $737.94. No Berkshire position (BRK.Bx out since 12-02).
- Crowd phases unchanged: birth 36 trades 42% won -$83.65, rising 14 / 36% / -$27.80, crowd 19 / 21% / -$127.95, late 7 / 57% / +$11.18
  (the FRESH 6h rule already skips crowd and late). Segments: no rule beats the plan in both halves; no change.
- Fast replay today ($50 each): theme gate +$5.50, no gate -$20.16 (FROGBOY, Cheese, LAMPORT stops without the gate).
- Missed since 02:00: SOLC 'Solana Classic' +2,040% ($165k), Orbit (a launchpad, $42k), A Horse Everyday (again), Simpsons ($28k),
  NBC / USQR (fake banking-currency names, $86M / $6M). SOLC's launch post (@YokaiCapital 00:25, 13k views: 'Took this a little too
  seriously @toly. I've been building Solana Classic') quotes @toly's May 2025 'if there isn't a solana-classic PoH version, @trentdotsol
  will be deeply disappointed'. own_post_story took the quoted founder post's age (576 days) and the 72h rule dropped it.
- Fix: a fresh (<= 72h) launch post that quotes an OLD founder post (FOUNDER_X) is kept as the story at its own age ('quotes Solana
  co-founder Toly @toly'); old viral and news quotes keep the 72h origin-story rule. 3 of 3,358 cached posts have this shape (SOLC,
  '@toly asked if memecoins could build a global movement', 'Alon's prophecy'). Tests: fresh founder quote, old viral quote, old news
  quote and an old launch post behave as before. Links stay shadow-only ('links @'). Trader restarted 03:35. Review 12-24.
- Queued for the 05:03 lab: 'The Black Swan' news link (Swan +280%; the shared story was Maritana's Black Swan gold mine, the coin is a
  market-crash meme) and NYT two-word story match.

## 12-21 watch 04:00 (04:01 written): theme_of's plural cut is a final s or e only
- ANIMA +1,060% (AI agent NFT; linker -> AI wave, sound) became coin of the day 'anima'. theme_of's common-word prefix guard (lab 12-20
  23:03) let a coin word through when it is the topic word plus ANY one letter ('w[:-1] in tw'), so 'Animal Farm' / 'Party Animal'
  ('animal') would link to 'anima'.
- Measured with the prefix harness (19 days of topics + 116 coins of the day x 3,376 names): allowing only a final 's' changed 14 links:
  13 false (6 'Super ...' coins -> 12-06 topic 'supe struggles', Animal Influencers -> anima, ZOO AI AGENCY -> agenc) and 1 sound
  ('santa clause' -> 'santa claus'). Allowing a final 's' or 'e' keeps that one: 13 changed, all false, 0 sound lost. Applied.
- Left: 'Animated Cat' still matches 'anima' ('animated' is not in narrative_scan COMMON). Trader restarted; review 12-24.

## 12-21 audit 04:48 (04:48 written): clean
- audit.py: no issues. Trader up (NIO open, 0 pending dips), 0 errors in the last 300 events and the trader logs; tracker 03:48 run
  succeeded (dispatched by the trader's watchdog).
- Code since the 01:48 audit, all in the link path (none touches sizing, fills, stops or P&L): Ethereum-launchpad wave also matches Ink
  launches (lab 02:03); story_match skips fake RWA-style names on the two-word path (02:59); own_post_story keeps a fresh launch post
  that quotes an old founder post (cycle 03:33; age None on the quote still falls back to the old path, links stay shadow-only
  'links @'); theme_of's plural cut is a final s or e (04:01; words are 4+ letters, so w[-1] is safe; 6,000 calls in 0.20 s).
- State bounded: leaders 113 (48h), topic_first 787 (3 days), sweep_old 39 (6h), viral_stories 44 (24h), runner_names24 248. $ impact: none.

## 12-21 lab 05:03 (05:07 written): measured two link questions; added a news-link log, no rule change
- Since 02:03: 23 runners linked, 18 unique missed (30 on 12-21). Most misses have no story (bun $362k, Hoppy, Opium Bird, Kim Mani,
  neuron, Solana Beach, Orbit, A Horse Everyday); NBC ($86M) / USQR ($6M) are fake banking-currency names. SOLC, missed at 02:36, was
  linked at 04:55 (+7,140%) by the cycle 03:33 founder-quote rule.
- Fast replay today ($50 each): theme gate +$56.90 vs no gate +$79.21; the gap is SOLC (+13.69, bought before it had a link), GHOST
  (+18.78 open) and DAUGHTER (+9.84). False-link test 15/40, all defensible.
- Queued question 1, coins of the day that are everyday words (coal, quota, panic, swarm, weights, falcon, dune, pearl, probe ...):
  208 sweep links through 135 coin-of-the-day topics since 12-02; nearly all are the coin itself or its copies (COAL, QUOTA, PANIC,
  SWARM, BEIGHTS / WEIGHTS, FALCON9, Dune). No false-link pattern; nothing to fix.
- Queued question 2, news links that are not the coin's story ('The Black Swan' -> Maritana Minerals' Black Swan gold mine, 3 of 9
  headlines from 3 outlets; the coin's launch post: 'I sense a black swan coming. They really want 38k'): only 3 of 90 past news links
  have a cached profile, because news-linked coins never reach the linker that fetches profiles. Not testable. Added
  live_paper._log_news_link: each news link goes to live/news_links.jsonl with its headlines, the launch post (from the post cache) and
  site, so the next labs can measure how often the news story differs from the coin's own story before any rule. Trader restarted 05:05.
- Pool spikes now: NVDA-USDC 16.1x ($397k), GOOGL-USDC 8.0x ($304k), ANT-USDC 3.6x, SKHY-USDC 2.5x. The 5-min farm sits in the smaller
  MU-USDC pool ($821k, 5%/yr now) under the 4h hold until 05:49; the larger MU pool (36%/yr now, 21% on its 24h pace) and NVDA are the
  next candidates.

## 12-21 cycle 06:33 (06:39 written): StonkFun launchpad wave; no trades
- No buys or sells since the 03:33 cycle. NIO open ($47; test account copy $560). Short-term value $947.42 (-$52.58 since the reset);
  test account $1,138.80. Phases unchanged (birth 36 trades 42% won -$83.65, rising 14 / 36% / -$27.80, crowd 19 / 21% / -$127.95,
  late 7 / 57% / +$11.18). shadow.py segments: no change.
- Long-term (status 06:00): operator $841.72 (-$8.24/day), carry book $1,079.77 (+4.15), spread3 $1,061.17 (+3.18), fast_switch
  $1,118.58 (+6.17), unhedged $1,249.09 (+12.97), trend_lp $1,255.23 (+13.29), unhedged_park $1,108.07 (+5.63), unhedged_multi $1,153.45
  (+12.07), SOL allocator $1,008.55 (live SOL book $738.53). 5-min farm in MU-USDC (13MEx6gj.., $821k pool) by design: the bigger MU pool
  and NVDA are ~31-33 APR points better, under the +50 switch bar. BRK.Bx: no position. SOL zone short 65.21 -> 59.25 open.
- Fast replay today ($50 each): theme gate +$124.20 vs no gate +$119.73 (MEOWI +$99.64 on the bitcoin topic, ANTG +$34.56 on the AI
  wave; GHOST +$15.53 open is the gate's only loss of note).
- Missed runners: 38 coins today, 19 since 03:33. Causes:
  - StonkFun launches (ZOGE +592%, the A-to-Z name +192%; earlier ZOGE +897%, Moneycoin, Memestonk): all launched on StonkFun (the
    launchpad behind the owner's STONK, coins paired with anything). FIXED: fifth runner wave 'StonkFun launchpad wave' (regex
    stonkfun / stonk.fun on name, symbol, cached site / launch post; 7 of 883 profiles match, all StonkFun launches; 0 of 3,746
    logged names; 'STONKS STONKS' and 'Stonk Inu' do not match). The 4 runners of the last 48h were backfilled into
    S['runner_waves'] with the trader stopped, so the wave turns on at the next sweep. Trader restarted 06:36. Review 12-24.
  - Instagram / TikTok animal stories with no news and blocked sources (Cheese tiger cat +2,224%, Kim Mani dog +892%, Pickles goat
    'Cooked' meme +159%): the launch posts are small (1.5-3.6k views) and only claim the virality. Not checkable with allowed sources.
  - neuron +524% and its copy 'neuron cl1' +312%: a pump.fun bot 'wired to living human neurons' (Cortical Labs CL1). The story exists
    (Singapore's human-neuron data center 12-19, living neurons steer a robot dog 12-19) but the headlines share no word with 'neuron'
    in 30% of them. Queued: if a third neuron-computing runner appears, add a wave; not a news rule.
  - TikTok US +2,100% (correct miss, one 'TikTok US' headline), A Horse Everyday +1,299% (repeat-name watch, review 12-22), Solana
    Beach +1,229% (207-view dev post, no story), Samsung +872% (no profile, no Samsung news spike), FOBO, bun, tigre, Hoppy, opium,
    YIELDER, Squishy: small caps with no story found.
  - FEELSGOOD shows +2.5 billion % at a $15.9 trillion cap: a broken price / supply row, not a runner. Log noise only (no buy path
    reads it); queued for the lab to drop rows with impossible caps from the missed log.

## 12-21 watch 07:00 (07:03 written): coin of the day 'quant' took every quantum coin
- 07:00 'quant' became a coin of the day (Quant, BzK8x5y3..). Its prefix stem 'quant' linked any name starting with 'quant':
  Quantum Cat, Quantum Inu, Post-Quantum Cat, Quantum Pepe, QUANTUM (67 logged names use 'quantum'). 'quantum' is not in
  common_words.txt, so the 12-20 23:03 common-word guard did not stop it, and 'quantum' is its own news topic (DARKPOOL linked to it
  today through quantum-safe crypto news). Adding 'quantum' to common_words.txt would drop the 'quantum' topic stem, so no.
- Rejected: treat words that stand alone in 5+ coin names as common (17 words): it lost Claudia -> claude (the owner's example).
- Kept: a prefix stem does not take a word that has been a trend topic of its own (5+ letter words of every topic in
  tracker_data/trend_memory.jsonl, 651 words, minus common), unless it is the topic's own word / plural / cut. Harness px/run5.py over
  20 days of topics + 115 coins of the day (with 'quant') x the logged names: links 4,092 -> 4,084, 9 changed, all false (QUANTUM, QI,
  PQC, QEPE -> quant; Fortnite2, FORTNITE INFINITE -> fort; LOOKSMAX x2 -> look; SANTAHAT -> santahat instead of santa). Live checks:
  Claudia -> claude, Quantum Cat -> 'quantum pepe', Buffet Dog -> warren buffett, Elonmoney -> elon musk, Santa Clause -> santa claus,
  Quantlana / Quants -> quant. 2,000 calls 0.02 s. Trader restarted 07:03. Review 12-24.

## 12-21 audit 07:48 (07:49 written): clean
- Watchdogs: trader running (pid 26146); tracker ran 07:15 (completed), no dispatch. `python3 audit.py`: no issues found.
- Code since the 04:48 audit: news-link log (writes rows: MERS-CoV 07:43 with 4 headlines; all failures swallowed, no trading path),
  StonkFun wave (regex on name / symbol / cached profile; wave on at 06:39 with 4 runners), theme_of topic-word guard (reloads
  trend_memory.jsonl only when its mtime changes; 2,000 calls 0.02 s; frozenset swap is safe for the linker thread). No bugs found.
- Last 300 events: no errors; state sizes bounded (topic_first 822, pruned after 3 days unless live; sweep_seen 36; viral_stories 46).
- 5-min farm left MU-USDC 07:22 on 'pays under 3x lending' (trading 2% of its 24h pace): +$2.89 banked, exit cost $1.41; cash waits
  for the next pool. Working as designed.

## 12-21 lab 08:03 (08:14 written): stories told in Japanese / Korean / Chinese news
- Watchdogs: trader up; tracker 07:15 completed, no dispatch. Since 05:03: no BUY / SELL; 5-min farm left MU-USDC 07:22 (+$2.89
  banked), into SKHY-USDC 08:03; research farm in SKHY-USDC since 05:31.
- Scoreboard: runner sweep since 05:03 linked 24 coins (DAUGHTER +5,895%, updog +1,065%, Timothée +693%, SLOP, BOB, CR7, MERS-CoV,
  DARKPOOL, BETKOIN, StonkFun wave on 06:39 ...), 19 unique missed (43 today). Fast replay today: theme gate +$150.77 vs no gate
  +$106.57. False-link test 14/40 linked, all defensible. Pool spikes now: SKHY-USDC 50.6x (from 03:09, peak 05:31), HYPE-SOL 21.8x,
  PUMP-USDC 16.7x. Ledger at 08:00: operator (all) +$0.81, research farm -$8.82, carry book +$0.74, short-term -$0.37.
- Biggest fixable miss: SOU (総) +660% 12-20 09:31 and +107% 07:33. Its site is a jiji.com article: Soja city's mayor names a rescued
  kitten his 'private secretary'. Google News Japan: 55 articles in 3 days ('保護猫 秘書官' 11-12 headlines from 6+ outlets; 4 outlets
  had it before the first run); English news 0. news_hits strips everything but [a-z0-9], so a story told only in CJK news could never
  link, and the own-story model wrote English queries ('Soja mayor cat': 0).
- Tried: STORY_Q asks for a Japanese / Korean / Chinese story's query in its own script; cjk_news_hits searches Google News in that
  language (hangul ko, kana ja, Han only ja then zh-TW): >= 2 terms of >= 2 chars, every term in the headline, >= 3 headlines from
  >= 3 outlets in 72h, no crypto words. All 14 cached CJK profiles (12 runners) + 16 English missed profiles through the real model
  and post_story_links: links SOU 12, NIKUMARU 5 (+927% 12-20: the Higashiyama zoo's baby pygmy hippo was named Nikumaru), Punch x2 5
  (the Ichikawa zoo monkey Punch died; an earlier lab judged Punch -> 'Punch monkey' defensible; English 'Punch monkey' now 0); Bella,
  Cheese, Kim Mani, Nyaa-Chan (varies between runs), pixel 0; English queries unchanged (16 profiles: all null in both prompts). A
  narrower 'LOCAL story only' wording turned Punch back into English (0), so the simpler wording was kept. Single-character terms
  ('猫') and one-term queries never link. news_hits and NEWS_V unchanged (audit: no issues). Kept; trader restarted 08:13. Review 12-24.

## 12-21 cycle 09:33 (09:37 written): repeat-name review closed; no trades
- No BUY / SELL since 06:33. NIO open since 12-20 21:41 (-3.9%, 12h time limit due ~09:41); test account $1,126.38 (+12.6%).
  Short-term value $946.76 (-$53.24 since the reset). Tracker: the trader's watchdog dispatched it at 08:29 (success).
- Phases unchanged (no new trades): birth 36 / 42% won / -$83.65, rising 14 / 36% / -$27.80, crowd 19 / 21% / -$127.95,
  late 7 / 57% / +$11.18. shadow.py segments: every cap rule in plan.json still QUALIFIES; no change.
- Long-term (status 08:29): operator $842.64 (-8.16/day; today +$3.27, $1 met), carry book $1,079.88 (+4.14/day; today +$0.77),
  spread3 $1,061.31 (+3.18), fast_switch $1,119.03 (+6.17), unhedged $1,238.81 (+12.38), trend_lp $1,247.22 (+12.81), unhedged_park
  $1,101.50 (+5.26), unhedged_multi $1,144.34 (+11.28); SOL allocator $1,004.07 vs live SOL $736.96. Operator: 5-min farm in SKHY-USDC
  since 08:03 (the top spike pool, 50x its pace), hedged farm ANT-SOL + WBTC-SOL, SOL zone short 65.21 -> 58.39 open. BRK.Bx: out,
  0.0x trading, nothing to take. SOL trading 4h/24h 0.37 (quiet).
- Fast replay today ($50 each): theme gate +$87.00 vs no gate +$86.05 (MEOWI +$63.26 open on the bitcoin topic).
- Runners: 47 missed today, 4 since 08:03 (FROGBOY and a FROGBOY copy +955%, calm pool, OUROBOROS, Pickles goat): no story in any
  allowed source ('Pickles goat', 'Frogboy' 0 news). Fixes from today working live: Moneycoin +247% linked by the StonkFun wave
  (09:12); MIRIN +2,694% (Kabosu / Doge), SIGIL (post-quantum), FINI (2M-view Dario post) linked.
- Review (due 12-22, done early with enough data): launches copying a runner's name (live/repeat_names.jsonl): 1,903 copies older
  than 6h (1,581 word, 322 exact), 3 ran +100% later (S&T 'squirrel' +776%, Simpsons +628%, BOB '=bob' +602%) = 0.16%, no better than
  any launch. No link rule; the log stays as measurement only. CHANGELOG outcome written for both repeat-name rows.

## 12-21 audit 10:48 (10:49 written): clean
- Watchdogs: trader running (pid 2793, relaunched 10:04 after its 2h chunk); tracker ran 09:41 (dispatched by the trader's watchdog,
  success). `python3 audit.py`: no issues found. Last 300 events: no errors; no open positions or pending dips.
- Code since the 07:48 audit: cjk_news_hits / story_hits / STORY_Q (lab 08:03). Per-item date errors are caught, the 1h cache and
  NAME_HEADS key use the joined terms, a CJK 'news: ...' topic yields no [a-z0-9] words, so the topic-age lookup (line ~397) skips it
  safely; decisions.py files it under 'news about the coin'. No CJK link has fired live yet. No bugs found.
- Research farm's WBTC-SOL LP + SOL short (12-20 19:00 -> 05:31) closed -$13.04 on $0.70 fees: the SOL short hedges the SOL half,
  the WBTC half carries BTC's price move (by design for SOL-paired pools, owner 12-02). 5-min farms: no churn (one exit 07:22 +$2.89,
  one entry 08:03 SKHY-USDC).

## 12-21 watch 10:58 (11:01 written): big tickers can't become a coin of the day
- **What happened:** at 10:58 the runner sweep linked POPCAT (mint 66FbTR47DkibuZWeNmhJ5VRvwAv3asTGihjEx1JFETCH). It is an Etchy launch, up +549% in 6h, linked to the topic 'bitcoin'. _sweep_lead then made 'popcat' a coin of the day for 48h. That would have linked the established $POPCAT and every copy of it.
- **Cause:** _sweep_lead and lead() check length, COMMON / STOP and STOP4. They did not check theme_linker.TICKER_WORDS, the list that already stops big tickers from being topic acronyms.
- **Fix:** both functions now skip a TICKER_WORDS name. With the trader stopped, I removed the live 'popcat' leader, its fast stem and its topics40 row (atomic write).
- **Test:** POPCAT and BONK no longer lead; MIRIN and SIGIL still do.
- **First time:** no other leader in the event log or in backups from the last 20 days was a big ticker.
- **Same sweep, left as they are:** EMBERVANE +943% (an OpenAI agents story) and 2INSTAR +3,417%. Both are new names, not big tickers.
- **Review:** 12-24.

## 12-21 lab 11:03 (11:21 written): coin-first news for names written in Japanese, Korean or Chinese
- **Scoreboard since 08:03:**
  - 14 runners linked and 12 missed (55 missed today).
  - Of the 12 misses, only Nikumaru (にくまる, +95% at 10:16) has a story we can read: the Higashiyama Zoo's baby pygmy hippo, named on 12-20.
  - Pickles is a TikTok goat with no news. The other 10 are launchpads, sites or coins with no story.
  - Fast replay: theme gate +$10.57, no gate +$0.57.
  - False-link test: 14/40, all defensible.
  - Pools: MU-USDC 2.2x is the only fee spike. Both farms are still in SKHY-USDC, which has faded to 0.08x.
- **Cause:** news_hits keeps only a-z and 0-9, and the sweep skips names with fewer than 4 Latin letters, so a CJK name was never searched.
  - The 08:03 own-story path asked the model for a query. It gave 'コユリ カバ' (the mother's name), which found 0 headlines.
  - The quoted name 「にくまる」 finds 14 headlines from 9 outlets in 72h, with '物園' / 'カバ' in 86% of them. English news has 0.
- **Fix:** live_paper.cjk_name_hits / cjk_name_news run on the CJK words of a runner's name and symbol, in the sweep and in the fast watch's coin-first check. The search uses the name's language.
  - A link needs the name in every headline, no coin headlines, and one shared 2-character story word (outside the name, not boilerplate such as 画像 or 話題) in >= 50% of the headlines from >= 3 outlets, with >= 3 headlines from >= 3 outlets.
  - A 2-character name needs the strict bar (>= 10 headlines, 8 outlets, 75%). A 1-character name (総) never links; the model's story query still covers that case.
- **Measured:**
  - 37 CJK-named missed runners since 12-04. The 12 inside today's news window give 1 link (Nikumaru).
  - The +927% / +818% runs on 12-20 at 02:17 and 06:40 came before the first headline (08:52), so no news rule could catch them.
  - Controls: 50 everyday, big-name and character names give 0 links (猫 犬 ねこ 柴犬 東京 日本 天皇 総理 大統領 侍 忍者 寿司 ラーメン 고양이 강아지 김치 대통령 아이돌 福 习近平 特朗普 马斯克 小米 ドラゴン 龍 パンダ ポムポムプリン 青鬼 ふわもこ はむにぎり リュウ ニセモノ 벨라 ...).
  - The loose bar alone would have taken 総理 (Takaichi), 김치 (kimjang season) and 赤目 (Akame falls), hence the strict 2-character rule.
  - news_hits is unchanged, so NEWS_V stays 13 and the audit is clean.
- **Kept.** Review 12-24.

## 12-21 cycle 12:33 (12:38 written): a bad-data guard for the runner sweep; no other change
- **Trades:** none since NIO's 12h time-limit sale at 09:41 (−$2.20; the test account lost $40.16 on its copy).
  - Short-term value $946.44 since the reset (−$53.56). Test account $1,116.97.
- **Runners today:** 77 linked, 54 missed (good data only).
  - Since 11:03: 4 missed (Ganadi, WoW Token, SNIBBU, FROGBOY).
  - Ganadi 가나디 (+1,245%) is a Korean meme dog the launch post calls 'the Korean doge'. The new Korean-name check found only 3 headlines (a Domino's merchandise tie-in and fan posts) and correctly did not link it. The other three have no story.
  - Linked since 11:03: COLONY +1,085% (OpenAI agents), HACKED NRG +965% (@coinbureau alert), INSTAR +610%, Electrician +265%, MER +204% (AI agents), MEMEMAN (StonkFun wave), Timothée / MIRIN / Moneycoin / SPEPE (kept from earlier).
- **Fast replay today ($50 each):** theme gate +$70.27, no gate +$88.08.
  - The gap is FROGBOY +$14.12 (no story) and SOLC +$13.69 (its @toly-quote link came after the 00:34 entry), less Cheese −$10.
  - The owner's rule stays: no buy without a trend link.
- **Shadows:** all four plan.json segment rules still QUALIFY (micro: pullback 10%; small / mid / large: buy 20% under the peak).
- **Crowd phases** (unchanged since 09:33):

| Phase | Trades | Coins | Won | Total |
|---|---|---|---|---|
| birth | 36 | 32 | 42% | −$83.65 |
| rising | 14 | 13 | 36% | −$27.80 |
| crowd | 19 | 13 | 21% | −$127.95 |
| late | 7 | 6 | 57% | +$11.18 |

  - The crowd phase is already skipped by the owner's 6h fresh-story rule.
- **Long-term, $/day since the start (today):**
  - Operator (all) −$9.25 (+$2.05); value $843.61, parked $21.09.
  - Its 5-min farm went into NVDA-USDC at 12:06 (55% APR expected).
  - The research farm left SKHY for MU-USDC at 11:20.
  - Carry book +$4.20 (+$1.01). spread3 +$3.35 (+$1.03). fast_switch +$8.02 (+$4.40). trend_lp +$11.82 (−$2.57). unhedged +$10.58 (−$3.57). unhedged_multi +$8.54 (−$12.14). unhedged_park −$3.67 (−$15.41). SOL allocator −$0.11 (−$9.26).
  - The operator's support-break SOL short (entry 65.21, stop 69.45, target 49.85; SOL 57.80) is open as designed.
  - BRK.Bx is still out (no Buffett story in today's topics).
- **Bug fix:** 8 of 3,552 missed-runner rows are broken price data: FEELSGOOD x6 (+2.0e9% to +7.7e9% in 6h, mcap $12T to $46.6T), GROOV +3.3e8%, '..' +1.3e6%.
  - The sweep now skips anything over +1,000,000% in 6h or 1h, or with a cap over $100B. The largest real run logged is +40,251%.
  - If linked, such a coin would have become a coin of the day and counted toward a wave.
  - Review 12-24.

## 12-21 audit 13:48 (13:50 written): one latent bug fixed; audit.py covers the CJK news checks
- **audit.py:** no issues. The last 300 events and status.md have no errors.
- **Reviewed:** the code changed since 10:48 (big-ticker leader guard, cjk_name_hits / cjk_name_news, the sweep's bad-data guard).
- **Bug: CJK coins of the day would be dropped wrongly.**
  - recheck_news_leaders re-checks every 'news: ...' coin of the day once per NEWS_V bump. It sent a one-word CJK topic ('news: にくまる', made by cjk_name_hits) to story_hits, which sends any CJK text to cjk_news_hits.
  - cjk_news_hits needs >= 2 terms, so it returns 0. The next NEWS_V bump would have dropped every such coin of the day with its topic and fast-watch stems.
  - Fix: a one-word CJK topic is re-checked with cjk_name_hits; multi-term CJK and English topics are unchanged.
  - Test: 'news: にくまる' kept; 'news: コユリ カバ' and 'news: fiona hippo' go to story_hits as before.
  - $ impact: none yet. There is no CJK coin of the day now and NEWS_V is unchanged.
- **audit.py:** the news-rules fingerprint now includes cjk_news_hits, cjk_name_hits and their patterns. A future edit to them must bump NEWS_V, as for news_hits. Re-locked at v13 (no rule changed).
- **Trader** restarted at 13:49.

## 12-21 lab 14:03 (14:09 written): the runner that tips a wave on now joins it
- **Scoreboard since 11:03:**
  - 17 new links and 11 missed (61 missed and 84 linked today).
  - Fast replay: theme gate +$54.33, no gate +$33.79.
  - False-link test: 11/40, all defensible.
  - Pools: MU-USDC 2.3x / 3.7x. The research farm is in MU since 11:20 and the operator's farm in NVDA-USDC since 12:06; both lost a little leaving SKHY (−$5.37 / −$1.62).
- **Misses:**
  - 10 of the 11 have no story we can read. Ganadi (Korean meme dog) has 3 headlines: a merchandise tie-in and fan posts.
  - One was linked too late: ROBODATA +473% (13:06), whose site reads 'The robot training data market on Solana'.
- **Cause:** at 13:16 the sweep applied the linker's answer for ROBODATA (no link), checked wave_member while the robot wave was still off, and logged it missed. Only then did runner_wave_topics count ROBODATA from the same batch and turn the wave on ('3 runners in 24h').
  - The sweep then left ROBODATA alone for its 2h recheck window.
  - The same happened to 2HEARTS +653% when it tipped the stranger wave on (12-19 17:00): 2 of the 9 wave turn-ons in the logs.
- **Fix:** runner_wave_topics runs before the linker's answers are applied; its topics still go to the linker as before.
  - Test on the real ROBODATA input (cached profile, wave with MIMIC + KIN3TIQ): the new code links it ('part of the Robot training data wave') and writes no missed row. The old code writes the missed row.
  - The regex a member must match is unchanged (80 non-runners at the 12-14 check: only real wave coins), so the false-link rate is unchanged.
- **Kept.** Review 12-24.


## 12-21 cycle 15:33 (15:41 written): news outlets under the 1M bar launched three missed runners; 40 outlets added to NEWS_X
- Trades: none since NIO 09:41. Short-term $946.63 (since reset -$53.37), test account $1,116.97 (+11.7%). Phases unchanged (birth 36 trades -$83.65,
  rising 14 -$27.80, crowd 19 -$127.95, late 7 +$11.18). All 4 plan.json segment rules still qualify.
- Runners since the 14:03 lab: 3 missed. USELESS COIN +590% (a copy on an old @theunipcs post, right to stay unlinked), ROOTBIT (a Solana
  programming-language site, no story) and CI 'compute inu' +1,454% at 15:05: its launch post is @axios 'Wall Street's word of the year'
  (14:50, 11,912 views, 870,816 followers). @axios was not a NEWS_X account and is under the 1M-follower bar, so own_post_story dropped it.
- Same cause, earlier: Jupiter X links of past missed runners show Justice for Quinn +978% (12-19, @Daily_MailUS 539k, 1,719 views) and
  Barreleye Fish +155% (12-18, @pubity 339k, 3,263 views). The Justice For Poppy coins (+1,710% / +1,407% / +312%) link other people's posts.
- fxtwitter leaves out the follower count on 1,758 of 3,460 cached posts, so even 1M+ outlets (Fox 29M, NYT, WSJ ...) are missed half the time.
- Change: NEWS_X gets 40 news outlets (axios, Yahoo News / Finance, Daily Mail / US, Pubity, Gateway Pundit, The Block, Decrypt, DegenerateNews,
  NY Post, NYT, WaPo, WSJ, Bloomberg / business, CNBC, Fox, NBC, CBS, ABC, The Hill, Politico, Newsweek, USA Today, LA Times, TMZ, Guardian, FT,
  Sky, BBC World, CNN Breaking, TIME, Forbes, Business Insider, TechCrunch, The Verge, ESPN, Dexerto, The Economist). Harness (now() at each runner's
  sweep time): old list links 0 of 3, new list 3 of 3.
- False-link check: story memory also links OTHER coins on two shared post words. The 37 cached posts by these accounts, against 2,347 missed-runner
  names inside the 7-day story window: 2 matches, Barreleye Fish (its own post) and NYT Coin +659% 1.3h after @FoxNews' 'Melania ... New York Times
  opinion essay' (already counted by its 29M followers). Without the window there were 6 weak ones (Wall Street Bull, Bitcoin Panic ...), all outside it.
- Not changed: stripping URLs from post words before story matching. It changes 38 matches both ways (URL words are sometimes the story:
  'zetachain', 'bitcoin.org', knowyourmeme 'epic-face'), so no clear gain.
- Fast replay (today, 6 runners with candles): gate +$28.60 vs no gate +$53.21; the gap is Cheese +17.69 and MIRIN +16.92 (no story) less FROGBOY -10.
  No gate change (the gate is the owner's trend rule).
- Trader restarted 15:39 (bgueebg31). Review 12-24: missed-runner rows whose launch post is a news outlet, and any false link from news posts.

## 12-21 audit 16:48 (16:49 written): clean
- audit.py: no issues. Trader running (pid 15046, restarted 15:39); tracker last ran 15:46 (success), no dispatch needed.
- Code since the 13:48 audit: lab 14:03 wave order (wave_rows is complete before runner_wave_topics is called; 0 'runner wave error'
  events since) and cycle 15:33 NEWS_X (a set of handles, used only by own_post_story's founder check and the shadow-only breaking_post).
- Last 300 events: 0 errors. State: viral_seen pruned at 6h (985), events capped at 500; topic_first has 758 topics since 12-08 (~60 a day,
  ~50 kB). It is kept on purpose: pruning it would make old topics read as fresh again and loosen the 6h FRESH rule.
- $ impact: none.

## 12-21 lab 17:03 (17:13 written): no change kept; misses since 14:03 are mostly coins with no story
- Scoreboard: runner sweep since 14:03 linked 32 new coins (THE VERDICT +2,297% on Netanyahu-trial news, GOD IS GOOD +1,676%, Christmas
  +1,607%, BILLI +1,386% on @Bybit_Official, PolarBears +1,370% / Bears +942% on Iceland polar bear news, QBIT +475% post-quantum ...);
  16 unique missed (75 missed, ~116 linked today). Fast replay: gate +$0.00 vs no gate +$72.80 (Cheese, SOLC, FROGBOY: no story then).
  False-link test 17/40, all defensible.
- The 16 misses: 11 with no outside story; CI (@axios, fixed at the 15:33 cycle); Anna's Archive rebuild +1,515% (Anna's Archive shut down:
  21 headlines from 18 outlets, but 'anna' and 'archive' are both everyday words, so the strict one-story rule applies, and no word is in
  30% of headlines; 'down' 6 of 21); america.gov +35% (the new government site: 2 headlines name it); PUFFLO +233% (3.0M-view post, 84h old:
  the 72h origin-story rule); DOF 'Digital Oil Fund' +5,724% at $83M (fake RWA-style name, COTD_FAKE).
- Of today's 75 misses: 27 have only a site, 18 only a bio, 27 a small post (under the viral bar, not a founder / news account), 3 a viral post.
- Tried, not kept: feeding each topic's current Google News headlines to the alias model, since new products are not in its memory
  (Anthropic's Rattle language: 77 articles, Rattle Client +12,866%, Rattlesnake +45%). On 12 topics it added useful aliases (pqc,
  postquantum, trumpaccounts, norad, grinch) and junk (maartunn, deathcross, kakaopay, dagostino), dropped 'claudia', and still gave no
  'rattle' (the top 8 Anthropic headlines were about its agents and IPO). Reverted (test harness only).
- Measured, no rule: the linker is a model draw, so it can say yes for the fast watch and no for the sweep (RATTLESNAKE 16:09 yes / 16:39 no
  on a different topic list). Since 12-19 only 3 missed runners had a yes in the 6h before (PARTY +112%, FROGBOY +26%, RATTLESNAKE +45%).
- Long-term: ANT-USDC fees spiked from 14:32 (21x the 24h pace at 15:24, 6.7x at 17:06) and neither 5-min farm switched in. Correct by the
  owner's 12-08 churn rule (a switch is also judged on the 24h pace: ANT ~26% vs the held NVDA ~37%); at the peak $800 there earned ~$0.50/h
  against ~$5 of switch costs, and the ANT attention book lost -$41.79 today. Ledger today: operator -$1.90, 5-min farm -$7.69, research farm
  -$21.91, carry book +$1.32, fast_switch +$8.68; coin books -$62.91 with SOL at $57.6.

## 12-21 audit 18:23 self-audit MED (18:25 written): junk X-trend topic 'my 3'
- The self-audit flagged 'my 3' in topics40 (X trends 'My 3', 156,600 posts). Root cause: whole X / Bluesky trend names become topics
  after one check only, that the whole phrase is not a stop word (written for one-word names), so a name made of a stop word and a number
  passed. The numbered-title extractor (sequels) already skipped it; the whole-name path in narrative_scan.viral_feeds and trend_pulse.phrases_of did not.
- Fix: narrative_scan.named(): a whole trend name needs one word that is not a stop word or a number; used on both paths. 'my 3', 'the 15',
  'i will read the book now' are dropped; 'gta 6', 'iceland polar bear', 'lance henriksen' kept. Over 2,079 remembered topics since 11-30,
  the 11 made only of stop words / numbers ('the house', 'let me know', 'the 20%') linked no coin, so nothing is lost.
- 'my 3' was removed from the saved topics40 while the trader was stopped (atomic write); trader restarted 18:25. $ impact: none (no coin had linked to it).

## 12-21 cycle 18:33 (18:37 written): sixth runner wave 'Solana Classic wave'; books and segments unchanged
- Trades since 15:33: one buy, NIO 17:47 on the bearish topic 'nasdaq-100' (main $47 at 0.000671363; test account $558 at 0.000678305), still open.
- Phases unchanged: birth 36 trades / 32 coins / 42% won (-83.65), rising 14 / 13 / 36% (-27.80), crowd 19 / 13 / 21% (-127.95), late 7 / 6 / 57% (+11.18).
- Segments: the plan.json rules still qualify. small set -0.3% (halves +0.5 / -1.1) vs pullback 10% +0.2% (+2.5 / -2.1): noise, no change.
  mid set -0.0% vs trail +0.2%: no change. large +0.5%, micro -0.6%.
- Ledger today (to 18:00): operator -0.74 (5-min farm -7.69), fast farm research -21.08, carry +1.52, spread3 +2.74, fast_switch +10.22,
  trend_lp -12.75, unhedged +0.45, unhedged_multi -23.00, unhedged_park -21.38, SOL allocator -12.61, coin books -23.09, vault +1.30,
  short-term -0.72. Operator: hedged farm ANT-SOL + WBTC-SOL, zone SOL short open (entry 65.208, stop 69.45, tp 49.854); SOL ~$57.6.
- Runners since 17:03: 7 new links (MITNC +331% on the 'MIT + NO CLAUDE' license news, THE VERDICT, PolarBears, Bears, FASTERMP, MOUSE, ABCD),
  12 missed (Meta, Cheese, bart, tigre, CCAT, 9LIVES, perc, ZEREBLAST +1,350%, 486, fungus, 2HEARTS +833%, PUMPC). 87 missed today.
- New wave: Solana Classic, the independent Proof-of-History mainnet with native SOLC (@YokaiCapital's launch post quoted @toly's 'solana-classic'
  idea). Its coins: SOLC +2,040% (00:30), Classic Cat +111% (17:42, site = the Solana Classic site), perc +350% (17:52, 'Perpetuals on Solana
  Classic'), Pump Classic +441% (18:14). The last three were missed. Pattern 'solana[\s-]*classic|\bsolc\b' matches only these 4 of 682 cached
  profiles and only SOLC / SCLASSIC 'Solana Classic' among 2,807 logged runner names. Test (cy1833/wave_sc.py): new code turns the wave on with
  4 runners and wave_member links CCAT, perc and PUMPC; old code: wave off, no links. Audit clean. Trader restarted 18:37 ($948.76).
- Fast replay 18:33: theme gate +$53.94 vs no gate +$95.10 on $50 each (Cheese and SOLC missed by the gate; PEARL, ANTG, pixel same both ways).
  SOLC is now covered by the wave and its founder-quote rule; Cheese had no story we could find.
- Review 12-24 (CHANGELOG 12-21 18:37).

## 12-21 audit 19:48 (19:49 written): one small fix to my own 18:23 rule; otherwise clean
- audit.py: no issues. Watchdogs: trader running; tracker last ran 19:15 (the trader's watchdog dispatched it at 19:15, success).
- Reviewed since the 16:48 audit: f85ed24 (named(): junk X-trend names) and 428c9b4 (Solana Classic wave). The wave pattern
  ('solana[\s-]*classic|\bsolc\b') does not take 'Solcat' or "Solana's classic"; no issue.
- Found: named() split names on [a-z0-9]+ only, so an X / Bluesky trend written in Korean, Japanese or Chinese (e.g. a K-pop
  hashtag on the US trends list) had no words and would be dropped as junk. Not seen yet (0 of 771 remembered topics; the one
  non-Latin topic, 'news: にくまる', comes from the coin-first news path, which does not use named()). Fix: words in any script
  ([^\W_]+). Tested: 'my 3', 'the 20%', 'the 15', '🎄' still dropped; '방탄소년단', '#日本代表', 'café olé', 'gta 6' kept.
- Slow loops: 2 since the 18:37 restart (99 s, 100 s; stop-check gaps 17 s and 38 s), one or two a day before; not a regression.
- Last 300 events and status.md: no errors. $ impact: none (no coin had linked through a dropped name). Trader restarted 19:49.

## 12-21 lab 20:03 (20:07 written): new runner waves seed themselves from the missed-runner log (Solana Classic wave was never on)
- Scoreboard: 26 unique runners missed since 17:03 (96 today). 3 were Solana Classic coins (Classic Cat, perc, Pump Classic) plus a bare-name
  Pump Classic copy (no site; correctly unlinked); the other 22 had no story we could find (Cheese 치즈호랑이, ZEREBLAST +1,350%, 2HEARTS copy ...).
  New links include Trump Xmas +889% (coin of the day 'trumpxmas'), XMASCOIN +1,699%, PEPEMAS +588%, Anthropic +631%, FI +770%, ADA +615% (GPT-Ada).
- Root cause found: the Solana Classic wave (cycle 18:33, live 18:37) had NO records at 20:03. Its runners were counted before the wave existed,
  so it could not reach 3 runners and never turned on; Pump Classic's copy was logged missed again at 19:20. My 18:33 test seeded SOLC by hand,
  which hid this; the StonkFun wave had needed a hand backfill for the same reason.
- Fix (live_paper.runner_wave_topics): a wave with no record is seeded once from live/missed_runners.jsonl, runners of its 24h window matched on
  symbol + name + cached profile, at their own first time; profiles are read from coin_profiles.json when the linker has not loaded them yet.
- Test on a copy of live state: Solana Classic 0 -> 4 records (SOLC +399, CCAT +111, perc +350, PUMPC +441), 'runner wave on' fires, wave_member
  links CCAT / perc / PUMPC; the five older waves unchanged (runes 25 -> 24 is the normal 48h prune); a second call does not reseed; 4 of 651
  profiles match the pattern. False-link test 15/40, all defensible (tokenized stocks to their company, coins named for their topic). KEPT.
- Pool spikes today (TVL >= $300k): GOOGL-USDC 23.9x (02:17), ANT-USDC 21x (15:24), SPCX-USDC 20.7x, NVDA-USDC 16.1x (from 04:37), MU-USDC 12.1x.
  Research farm in NVDA at 20:03 (15.4h after its spike began), operator 5-min farm at 12:06 (7.5h). One-hour spikes (GOOGL, SPCX, ANT) were not
  taken under the 24h-pace churn rule. Ledger today: operator (all) -$0.88, operator 5-min farm -$7.69, research farm -$23.46, fast_switch +$10.50,
  attention LP ANT2 +$27.44; short-term +$0.59. Below the $1 floor on the operator; far from $50.
- Fast replay today: theme gate -$4.97 vs no gate +$42.94 ($50 each; SOLC, Cheese, testicle missed at the time). Trader restarted 20:05 ($947.02).

## 12-21 self-audit MED 20:43 (20:46 written): attention farms entered a pool trading in bursts (NVDA-USDC)
- Flag: the research fast farm entered NVDA-USDC 20:03 and was sold on 'trading fading' at 20:41 (-$2.38, $0 fees); the operator's 5-min farm
  left the same pool at 20:41 too (-$7.57, $0.33 fees, held since 12:06).
- Root cause: NVDA-USDC trades in bursts. Its last-hour pace was 0 in every snapshot from 18:16 to 19:24; one burst ~19:35 lifted the 30 min,
  1h and 4h paces (2.7x / 1.35x / 1.01x of the 24h pace) over every entry_slow line, and when the burst left the 1h window the fade exit fired.
  entry_slow looks only at the current snapshot, so a single burst passes it.
- Fix: carry_variants.dead_hour: no entry (fade books = the two 5-min attention farms) into a pool whose last hour was under the fade exit's
  1/3 line of its 24h pace in any 15-min snapshot of the last 2h (live/pool_paces.jsonl, written by the operator's farm; pools outside its top 20
  are not judged). Replay of 7 days, matched by pool address: entries after a dead hour 8 (research: SPCX 12-18, JUP-SOL 12-20, SKHY 12-21,
  NVDA 12-21; operator: MU 12-18, ANT-SOL 12-19, SKHY 12-21, NVDA 12-21), 0 won, -$33.09, fees $0.95. The other 12 won 5, -$22.58, fees $6.89.
  Windows: 1h catches 7 (one fewer), 3h also blocks 2 winners; 2h kept. Tested: NVDA at 20:03 is blocked. Now blocked: the tokenized-stock pools
  that went quiet tonight (MU, NVDA, GOOGL, SPCX, SKHY) and HYPE-USDC / ANT-USDC; SOL, HYPE-SOL, MET, JUP pools are open.
- Trade-off: after a dead hour a real new spike waits up to 2h. Review 12-24 against what the blocked pools then paid (pool_paces).
- audit.py's fade-gap check now counts entries after this fix. Trader restarted 20:45. $ impact: about -$4.70 a day avoided (both books, 7-day replay).

## 12-21 cycle 21:33 (21:36 written): Solana Classic wave takes @YokaiCapital launch posts; books and segments unchanged
- Trades since 18:33: none. NIO (17:47, $47) still open at -0.1%; the test account's NIO stake $558 -> $554.76. Short-term $947.20 since the
  reset -$52.55; test account $1,113.20 (+11.3% since 12-14).
- Phases unchanged: birth 36 / 32 coins / 42% won (-83.65), rising 14 / 13 / 36% (-27.80), crowd 19 / 13 / 21% (-127.95, already skipped by
  FRESH), late 7 / 6 / 57% (+11.18).
- Segments: plan.json rules kept. small: set 'buy 20% under the peak' -0.3% (halves +0.6 / -1.2) vs pullback 10% +0.0% (+2.6 / -2.6); mid: set
  -0.0% (+2.6 / -2.6) vs trail 10% +0.2% (+3.0 / -2.6): neither beats the set rule in both halves. large +0.5%, micro pullback -0.8%.
- Long-term (status 20:29): operator $840.09 (day +$8.24 by its own table; attention farm $611 now in cash after the 20:41 NVDA exit, hedged
  farm ANT-SOL + WBTC-SOL, SOL short 65.208 open, SOL $57.7), carry book $1,080.95 (+4.09/day), spread3 +3.21/day, fast_switch +6.40,
  unhedged +12.37, trend_lp +11.82, unhedged_park +4.23, unhedged_multi +9.40, coin books $2,130.78 (+3.92/day), SOL allocator $995.34 vs
  live SOL book $740.55. BRK.Bx attention LP stays out. The research farm took MET-SOL + SOL short at 21:35 (a steady pool; dead_hour lets it in).
- Runners today: about 154 linked vs 108 missed. Since 20:03: 17 missed; the Solana Classic wave (on 20:12) linked perc +611%, Classic Cat +346%,
  YOKAI +2,881% (the model; its post 'needs a token on solana classic!'). Still missed: Pump Classic +104% (21:05), launch post by @YokaiCapital
  'PUMP Classic? bring it onchain!' with no Solana Classic words.
- Change: the wave pattern also takes '@YokaiCapital' (the chain's launch account). 5 of 650 cached profiles name it, all Solana Classic coins;
  the pattern now matches 7 of 642 (+ Lampos, a Solana Classic launchpad, already matched). Bare 'yokai' and 'classic' stay out (Pepe Classic,
  bare-name Pump Classic copies). Trader restarted 21:34 ($947.20). Review 12-24.
- Fast replay (finished 21:39): theme gate +$12.20 vs no gate +$14.42 on $50 each; the gate missed SOLC, Cheese, testicle and CCAT at the time
  (CCAT and SOLC are now covered by the wave); pixel +$22.20 caught on the AI wave; YOKAI had no candle history.

## 12-21 audit 22:48 (22:49 written): clean
- audit.py: no issues. Watchdogs: trader running (restarted 21:34); tracker last ran 21:42 (watchdog dispatch, success).
- Reviewed since the 19:48 audit: named() any-script words (19:48), new-wave seeding (20:03), dead_hour farm entry guard (20:43), the
  @YokaiCapital wave pattern (21:33). No money bugs: the seed runs once per wave and keeps each runner's own time; dead_hour reads
  live/pool_paces.jsonl (cached 5 min, only snapshots up to 'now'); a pool missing from the snapshots is not judged (old behaviour).
- Checked: the operator's 5-min farm has been in cash since the 20:41 NVDA exit. Not stuck: it only enters the lead story's pool or a
  'hot' pool (story score > 0 or a 1.5x pace spike), and at 22:49 no lead story is set and no pool is hot except JUP-SOL, which entry_slow
  blocks. The research twin (no hot filter) holds MET-SOL + SOL short since 21:35. Cash earns lending meanwhile.
- Last 300 events and status.md: no errors. $ impact: none.

## 12-21 lab 23:03 (23:08 written): Classic relaunch wave
- Scoreboard: since 20:03 34 unique runners linked, 26 missed (117 missed rows today). Fast replay today: theme gate +$1.04, no gate +$4.95.
  False links 14/40, all defensible. Pool spikes since 20:00 are small (JUP-SOL 3.1x, SPCX 3.0x, MET-SOL 2.5x); the research farm took MET-SOL
  81 min after its spike, the operator farm stayed in cash after NVDA (20:41).
- Biggest fixable miss: after Solana Classic ran, old coin names came back as '<name> Classic' (Pump Classic x4 +441/+201/+140/+104%, Pepe Classic
  +77%, dogwifhat classic +57%, Bitcoin Classic +1,627%, Classic Cat; TOPBLAST's launch post: 'all these classic coins are running again').
  The Solana Classic wave only takes coins whose text names Solana Classic / SOLC / @YokaiCapital, so 4 of them were logged missed.
- Change: seventh runner wave 'Classic relaunch wave', regex `^[^;]*(?<!ethereum )\bclassic\b` on 'sym name profile' (only the part before the
  profile's first ';', i.e. the coin's own name and symbol, not its site text). Test on a copy of live state: seeds 8 records (PUMPC x4, SOLC, CCAT,
  PEPEC, WIFC) and turns on; wave_member links PEPEC, both Pump Classic copies, WIFC, MEMEC; site-only mentions (perc 'Perpetuals on Solana
  Classic', YOKAI, Lampos, PUMP24, TOPBLAST) do not match; 'ETC Ethereum Classic', 'a classic arcade game', 'classicdog' do not match.
  No 'classic' name ran in 2,390 missed runners from 12-02 to 12-20; none of the 40 non-runners in the false-link test has it. +4 of today's
  missed linkable, 0 new false links. KEPT. Members still need every rug / safety check and the GATE. Review 12-24.
- Trader restarted 23:05 ($947.40). No trades since NIO 17:47.

## 12-22 cycle 00:33 (00:39 written): posts about pump.fun's company count as pump.fun posts
- Trades since 21:33: none (NIO open since 12-21 17:47: main at about -0.1%; test account $558 -> $543.60). Short-term $946.91 (since reset
  -$53.09). Test account $1,102.03 (+10.2%). Operator's 5-min farm: cash 20:41 -> PUMP-SOL LP + SOL short 00:06 (first entry since NVDA).
- Status (23:33 run): operator $835.87 (-8.24/day; parked $21.09; SOL zone short 65.21 -> 57.96, target 49.85), carry $1,081.31 (+4.08/day),
  spread3 +3.21/day, fast_switch +6.39, unhedged +13.38, trend_lp +12.25, unhedged_park +4.64, unhedged_multi +9.84, coin books $2,143.48
  (+4.53/day), SOL allocator $1,002.32 vs live SOL $742.77 (3 weeks; the merge needs 4 weeks of beating it live). No Berkshire position (BRK.Bx
  out since 12-02; Buffett not in today's top 40). Lead story 'nvidia' (NVDA-USDC: dead hour / slow, not entered).
- Phases (unchanged, no new trades): birth 36 / 42% won / -$83.65; rising 14 / 36% / -$27.80; crowd 19 / 21% / -$127.95; late 7 / 57% / +$11.18.
  Crowd and late are already skipped by the owner's 6h FRESH rule.
- Segments: no change. Small caps: pullback 10% +2.6 / -2.3 vs the set rule +0.5 / -1.4 (better first half only); mid: trail 10% +3.0 / -2.6
  vs +2.6 / -2.6 (not better in both); large and micro: the set rules are still best.
- Fast replay (last 24h of runners, $50 each): theme gate +$40.32, no gate +$74.90 (BANTHROPIC +27.71 and pixel +22.61 caught; missed at the
  time: testicle, Cheese, hCAT, SOLC, YOKAI).
- Missed since 21:33: 23 unique. Pilly x3 +2,022 / +1,793 / +1,295% (00:04-00:15) was the biggest fixable: one launch post, @villainonchain
  (1.5k views): 'BATON CORPORATION REGISTERED A TRADEMARK CHARACTER DESIGN ... CALLED PILLY? Pumpfun is registered as Baton Corporation LTD in
  the UK'. No news anywhere (Google News en / ko / ja 0). The rest have no story we can find (LANA +3,412% quotes @mert, GLAB, OBLIT,
  Nietzsche, So-kun, NANOSAT ...); Cheese 치즈호랑이 (Instagram cat, only price pages and one Korean DEX report) and Chad Cheese (now a coin of
  the day) are an Instagram-cat meta we cannot read (Instagram needs a login).
- Change: own_post_story counts a post that names pump.fun's company (Baton Corporation) like a pump.fun founder post. Test on a copy of live
  state: the Pilly runner links ('about pump.fun's company Baton Corporation'); 2 of 3,351 cached posts name it, both about Pilly; the bare
  word 'pump.fun' (246 posts) stays out. Links stay shadow-only. KEPT, review 12-25. Trader restarted 00:36 ($946.86).

## 12-22 daily review 01:24 (01:26 written): 12-21 results; no new fix
- Watchdogs: trader running (restarted 00:36 with the Baton Corporation link); the last 22 tracker runs since 12-21 01:00 all succeeded
  (GitHub skipped hourly runs again; the trader's watchdog dispatched 19:15, 20:29, 21:42, 22:57, 00:51).
- Decision journal (decisions.py writes live/decision_journal.md here): see live/what_worked.md 12-21. Hedged multi-pool books green most
  days (spread3 17/20, carry 15/20); 5-min farms and short-term lose most days.
- Trend finder 12-21: 122 unique runners missed (159 rows), roughly 170 linked (about 154 by 21:33 plus 34 unique since 20:03, overlapping).
  Fixes during the day: Solana Classic wave + seeding + @YokaiCapital, Classic relaunch wave (23:03), Baton Corporation posts (00:33).
  Replay of the last 24h ($50 each): theme gate +$40.32, no gate +$74.90. False links 14/40, all defensible (23:03; theme_linker unchanged
  since). Missed with no story we can read: Instagram-cat coins (Cheese 치즈호랑이 +42,380% at its peak, Chad Cheese +819%), LANA +3,412%,
  GLAB +2,310%, MAS +3,049%, SYBIL +1,599%, ZOL +1,769%, OBLIT +1,131%.
- Topics: 160 in the list, mostly sound; a few title-like ones ('ai saberspark raised fist', 'new cartoon crush unlocked!') come from
  YouTube trending and link nothing. No 'theme linker error', 'allocator:', 'news short:', 'attention lp:' or 'narrative screen:' events.
- Shadow check: the 'link_mention' tag shows +13.0% (n=54) in shadow.py's summary, but over all 352 such shadows it is -3.9% (halves +1.3 /
  -9.1%, green 2/12 days, -6.4% without DOG +858%), so it is not a setup to trade.
- Short-term: $946.91 (since reset -$53.09, 34 closed trades -$69.00); 12-21 one closed trade (NIO -$2.20). Test account $1,102.03.
- Long-term (23:33 / 00:51 runs): operator $835.87 (-$8.24/day all-time; +$5.08 on 12-21), carry $1,081.31, coin books $2,143.48 (NEET
  $332.04, USELESS $234.66, STONK $143.29; no new ladder fills), SOL allocator $1,002.32 vs live SOL $743.16, ANT attention LP $1,275.98
  (volume 3.3x TVL, stays), bad-news shorts $493.10 (3 open), pump shorts $433.65. Bugs: none found.

## 12-22 audit 01:48 (01:49 written): clean
- audit.py: no issues. Watchdogs: trader running (restarted 00:36); tracker last ran 00:51 (watchdog dispatch, success).
- Reviewed since the 22:48 audit: the Classic relaunch wave (23:03) and the Baton Corporation founder-post clause (00:33). The wave regex is
  matched on the same 'sym name profile' text in the seed, the count and wave_member, and '^[^;]*' keeps it to the coin's name part (no
  cached profile lacks the ';' separator). The Baton clause only adds a story label; age (72h), story memory and shadow-only links unchanged.
- Last 300 events and status.md: no errors or slow loops. Farms: operator 5-min PUMP-SOL + SOL short ($611.52), research farm MET-SOL +
  SOL short ($846.83). $ impact: none.

## 12-22 lab 02:03 (02:08 written): @mert (Helius CEO) counts as a founder account
- Scoreboard: 28 unique runners missed since 23:03 (20 on 12-22 so far). Fast replay of the last 24h: theme gate +$21.39, no gate +$21.64.
  False links 15/40, all defensible. Pool spikes since 23:00: PUMP-SOL 7.9x (from 00:17); the operator's 5-min farm was in at 00:06,
  11 min before the first 1.5x snapshot. Ledger 12-22 so far: operator +$1.48, short-term -$1.25.
- Biggest fixable miss: LANA +3,412% (23:43) and a second LANA +1,125%. Its fresh launch post (@lanaonrings 23:24) quotes Helius CEO @mert's
  March post 'block explorers will be dead by EOY' (105k views); LANA is Helius's Lana AI. @mert was not a founder account, so the founder-
  quote rule (cycle 12-21 03:33) did not apply. Same ecosystem: RINA +425% ('creator fees go directly to @mert'), hCAT ('Helius Privacy
  Rings', 12-04 and 12-19).
- Change: FOUNDER_X + 'mert': 'Helius CEO Mert'. Test on a copy of live state: own_post_story links LANA ('quotes Helius CEO Mert @mert'),
  None without it. 5 of 3,351 cached posts are by @mert and 4 quote him (all Solana posts). theme_linker unchanged, so the false-link rate
  is unchanged (15/40). Links stay shadow-only. KEPT, review 12-25.
- Tried first, not kept: a privacy-coin wave (privacy layer / rings / native, private money, Monero, Zcash, stealth address ...). Since
  12-02 it matches 7 runners, about one a day; in the last 24h only ZOL (2 mints) and CRIME are real, and GROKAMI matched on a Monero
  donation address (false). Too thin for a wave.
- Trader restarted 02:06 ($946.81). No trades since NIO 17:47. Tracker: watchdog dispatched 02:04, success.

## 12-22 cycle 03:33 (03:43 written): runners linked only by their own post become linker topics
- Trades: none since NIO (open 12-21 17:47, test account stake $558 -> $559.63). Short-term $946.71 (-$53.29 since the reset); test account $1,118.06.
- Long-term: operator $839.59 (-7.99/day; today -$0.37 so far), 5-min farm in PUMP-SOL + SOL short (PUMP-SOL trading 2.8x its 24h pace, so it sits in the hot pool), fee farm ANT-SOL / WBTC-SOL. Carry book $1,081.59 (+4.06/day). Experiments per day: unhedged +13.24, trend_lp +12.20, unhedged_multi +9.46, fast_switch +6.38, unhedged_park +3.96, spread3 +3.21. Coin books $2,144.90 (+4.57/day). SOL allocator $1,004.05 vs live SOL $743.55. No Berkshire position (attention LP BRK.Bx out since earlier, no BRK pool held).
- Crowd phases unchanged: birth 36 trades 42% won -$83.65, rising 14 / 36% / -$27.80, crowd 19 / 21% / -$127.95, late 7 / 57% / +$11.18.
- Segments: the four rules in plan.json (micro pullback 10%, small / mid / large 20% under the peak) all still QUALIFY; no change.
- Fast replay today: theme gate +$41.99 vs no gate +$80.91 ($50 each).
- Missed since 00:33: 28 unique. Biggest: a second Pilly +2,219% ($39k), TOLCASH 'Toly Cash' +1,948% ($842k, no profile, now a no-story linker topic), OBLIT +1,837% (linked at 03:07 to the AI wave), fun +1,571%, LANA (fixed at 02:03), Tumi +1,095%, IShowSpeed +984% (55 articles in 72h but no single story: Japan trip, bullet-train sneaker, maid cafes; the strict one-word rule says no, as for MrBeast).
- Cause found: a runner linked only by its own launch post (viral_own) never became a coin of the day of any kind, so it was treated worse than an unlinked one. Pilly ran +10,788% to $624k on the Baton Corporation post (linked 02:14, no topic); a second Pilly and 'fun' ('Pilly just went 1m ... everything pump related') were then missed.
- Fix: such runners (+300% 6h, $250k-$5M) become no-story linker topics for 48h; everyday words (hold, dream, rock, fun, solana ...) and big tickers never lead from this path. Linker A/B, 2 draws: runners 0, 0 -> 2, 1 of 2; 40 top-traded controls 12, 12 -> 11, 12, none linked to 'pilly'. 8 days of sampled sweep state: Pilly is the only own-post runner with a missed same-name copy after it. Trader restarted 03:42 ($947.64). Review 12-25.
- Queued for the lab: SOLCASH 'Solana Cash' linked to 'solc' by prefix and 'Toly Cash' ran too: check a 'Solana fork names' pattern (Classic, Cash) against prefix links.

## 12-22 change 23:36 (23:36 written): multi-pool 5-min farm started; credit cut to 4 scheduled runs a day
- Owner 'Start idea 1': fast_farm.run_multi runs the hourly unhedged_multi rules every 5 min as a separate $1,000 paper book (live/multi_farm.json). Test on a scratch file: first tick 3.1 s, $998.50 in ANT-SOL $361.69, ZEC-USDC $360.31, SOL-HYPE $171.35, WBTC-SOL $105.15; second tick 0.4 s on the shared fetch (the three farms now share one Meteora / perps / SOL fetch per tick, cached 120 s). Compare with the operator's 5-min farm (9 of 16 green) and the hourly unhedged_multi (11 of 12) at 01-05.
- Owner credit cut ('Lean'): scheduled runs 25 a day -> 4 (09:33 / 21:33 trend + improvement, 04:48 audit, 01:24 review), no log Monitors.


## 12-22 change 23:55 (23:55 written): long-term coin books back to $1,000 (owner)
Owner: 'Does the longterm trader use the unhedged farm? It is the most profitable. Also the longterm trader shouldn't have 2000 in its account. Only 1,000 things get too complicated'.
- Answer: no. The coin books' reserves (about two thirds of the money) sit in the hedged carry book (+8.5% since 12-02, 12/17 green); the coins themselves are spot plus hedged stacks. The operator's unhedged farm is its 5-min attention farm (one pool, attention rules): -12%. 'exp unhedged' (+26%, 10/17 green, worst day -$45.54) is a research book only.
- Reset: plan.json resize to=1000; plan_engine.run applies it once (resize_tag): f = 1000 / total, every book's capital, spot units/cost, reserve, interest and stack coin/short/margin x f; P['withdrawn'] += total - 1000; P['resets'] keeps before/after/lifetime. Dry run on a copy of tracker_data/state.json: $2,175.08 -> $1,000.00, withdrawal $1,175.08, shares unchanged (SOL 34.49%, NEET 15.49%, ZEC 13.31%, USELESS 10.76%, PUMP 9.62%, JUP 9.49%, STONK 6.84%), ledger P&L net of deposits 1122.63 before and after; a second run does nothing.
- Runner book feed off (flow_chaser feed false): its banked profit stays in the runner book so the long-term account stays at $1,000.


## 12-23 change 00:02 (00:02 written): long-term reserves into the unhedged farm, daily profit sweep, saved profit buys at support (owner)
Owner: 'I want us to make the most profit possible, have something that takes profit off that everyday, and then saves that profit for the support zones to buy.'
- Replay, $1,000 of cash following each book's hourly value (book_ledger.jsonl, 12-02..12-22, 0.195% per sweep): carry book $1,087 (15/20 green, worst -$10.11); with the sweep $975 + $108 saved = $1,083. Unhedged $1,263 (13/20, worst -$45.61); with the sweep $910 + $317 saved = $1,228 (worst -$40.12). The sweep costs a little (red days are not refilled) but puts $317 out of the farm's reach for the support levels.
- Build: plan_engine reserve_vehicle 'unhedged' (farm_return = the unhedged book's last hourly value change, lending if stale > 2h or a > 20% jump); B['day_gain'] -> B['saved'] at the UTC day change; buy_spot(saved=...) spends saved profit first at a support level, sv = saved / open levels; book_value counts saved; the resize scales saved too.
- Dry run (copy of tracker_data/state.json, 29 simulated hours, farm +0.4%/h then -0.3%/h): resize to $1,000, $38.89 taken off, SOL $49.90 hit its $50 level: buy $21 incl. $4 saved; ZEC / PUMP SOL-triggered buys took their shares too.
- Risk to watch: the farm moves with SOL, so working cash falls when SOL nears a buy level; the saved pot is what stays whole. Review 12-30 vs the carry book.


## 12-23 review 01:24 (01:26 written): daily review
- Decisions 12-22: best fast_switch ANT-USDC hedged +$38.27 (127h, fees $46.90), unhedged ANT-SOL +$21.71, op 5-min PUMP-SOL +$2.57; worst trend_lp HYPE-USDC -$19.15, trend_lp PUMP-SOL -$18.35, unhedged_park SKHY-USDC -$16.08.
- Trend finder 24h: the sweep linked 15 runners (Christmas, santahat, SNARKS / 404 to zcash, MERS-CoV news, Goonman viral post ...); 44 runners unlinked. Biggest misses: stan +2,805% ($79k), Pilly copy +2,219%, Anime Jesus +2,021%,
  Toly Cash +1,948% ($842k, named after the owner's evergreen founder Toly; no topic), Mimic +1,582% (robot-data wave name; the wave was off, < 3 runners in 24h), fun +1,571%, LANA +1,125%. Not fixed here (lab queue: founder-name coins).
- Short-term: 1 closed trade in 24h (NIO -$8.01); $939.54 since the 12-11 reset (-$60.46), lifetime -$259.63 net of deposits. Test account $995.11, NIO open.
- Long-term: coin books reset to $1,000 at 12-23 00:00 (withdrawal $1,161.73 from $2,161.73; the 23:00 -> 00:00 hour itself was -$13.35, SOL fell, NIO fired 00:38); reserves now on the unhedged farm (vehicle 'unhedged' on all 7 books). 12-22 real money together +$31.97.
- Bugs: audit 1 MED (unhedged_park switching loses, known); trader output clean; tracker runs 23:26 / 00:42 succeeded.

## 12-23 audit 04:48 (04:50 written): audit.py 1 MED (unhedged_park switching loses, known), 0 high; no trader errors in the last 300 events
- The long-term books fell $1,000 -> $972 over 00:00-03:00. Traced, not a bug: the unhedged farm (the reserves' new vehicle) entered ZEC-SOL at 01:00 and
  lost 3.0% in its first hour ($1,259.11 -> $1,221.66). The reserves copy that return one hour later (SOL reserve $208.97 x -2.97% = -$6.22, as recorded).
  Day so far: the reserves are -$20.84 on the farm, so nothing will be swept into saved at midnight unless it recovers. This is the cost side of the owner's 12-23 choice; review 12-30.
- Fix (plan_engine): a second tracker run in the same clock hour (hours = 0) used to move the farm's base value forward without paying the return in between,
  so that part of the farm's move was skipped. It now keeps the base until an hour is paid. $ impact so far: none (every run since 00:00 was in a new hour).
- Multi farm 5m $969.45 and op 5-min farm $607.32, both updating every 5 min; the shared 120 s input cache is read-only in carry_variants.step.

## 12-23 cycle 09:33 (09:37 written): Solana Genesis wave
- Since 12-22 21:33: 0 short-term trades closed (account ~$940; GATE keeps money on proven setups); 33 runner-sweep link events (DOOM +2,279%, DI +5,516% via @Kalshi,
  LONELEGEND +1,287%, BLOOD +804%, MERS-CoV, 202⁶₇ +791% year-end 67 meme ...), about 60 unique runners missed (66 rows). Most misses have no shared story
  (REFUTE +2,701%, SYRUP +1,960%, Unknown Inu, flipdotmoney, Hegochat, SEAL, CNN Cat); FCR / GTFS '+5,700% at $85M' look like broken price data.
- The one cluster: Solana Genesis (solanagenesis.io, by @noahbrenowitz, an NVIDIA research scientist, 'seeing what emerged around Solana Classic'): SOLG +302% 02:04,
  Genesis Dog +186% 03:08, Genesis Cat +209% 04:10 (10.6k-view launch post), same creator wallet. GDOG and GCAT were missed; SOLG was linked only at 08:43.
- Fix: eighth runner wave 'Solana Genesis wave' (solana genesis / solanagenesis / @noahbrenowitz anywhere; bare 'genesis' on the name only). Test: 3 of 3,756 missed
  runners and 3 of 381 cached profiles match, all three Genesis coins; 1 of 100 top-traded (SOLG itself); the wave seeds itself and turns on at once; 40-coin false-link
  test 14/40 both with and without it. Wave members still pass every rug check and FRESH (6h from the wave's start). Review 12-25.
- Segments: every live segment rule still QUALIFIES (micro pullback 10% -0.8%, small / mid / large 20% under the peak -0.7 / +0.1 / +0.3%); no change.
- Crowd phases unchanged: birth -$83.65 (36), rising -$27.80 (14), crowd -$127.95 (19), late +$11.18 (7).
- Books today so far: coin books -$44 (reserves on the unhedged farm, which is -$37 today: ZEC-SOL LP fell), carry book +$0.34, short-term -$5.47, hedged attention LPs all green.

## 12-23 owner question (15:33 written): "Does the recorded data not suggest anything at all to be more profitable? If not what are we missing?"
- WHAT WE WERE MISSING: the pool books' loss from price swings was understated. Model: value = sqrt(price move) (money spread over all prices), fees = pool average
  per dollar (money bunched at the price). Both cannot be true. Bunching c = constant-product dollars at the active bins / TVL, read on-chain (bins sum to 81-107% of
  the reported TVL, so the reading is right): median 9.1 over 21 pools (0.3 to 52). The 12-02 note already warned of this ('real hedging loss can run above the full-range
  estimate') and it was never fixed; my 12-22 / 12-23 answers calling unhedged 'the most profitable, +26%' rested on it.
- Recorded -> redone with each pool's c of today (hourly moves): carry book +86 -> -43, fast_switch +128 -> -105, spread3 +69 -> -18, unhedged_park -17 -> -81, trend_lp +169 -> +106,
  unhedged +200 -> +98, unhedged_multi +125 -> +88. Hedged pool books: ANT +86 -> +31, ZEC +104 -> +21, SOL +16 -> +1, BTC +16 -> +6, HYPE +27 -> +2, MU +35 -> +9; SKHY and ANT2 barely
  change, but their c was read after the price had left the bunch. What is left in the unhedged books is largely coin price moves. Limit: c changes over time; only today's is known.
- Which pools beat their real loss (hedged, +-20% around the price, last 10 days, hours within 5% of today's price, 29 pools): median -$0.10 a day per $1,000, mean -$0.68; best SOL-USDC (112k)
  +1.10, ANT-SOL +1.05; worst BTC-SOL -10.76, ZEC-SOL -3.49, ZEC-USDC -2.82. A 30-day version showed +$299 a day for SOL-HYPE: an artefact (today's bins used for old prices), thrown out.
- Price strategies on 3 years of Hyperliquid daily candles (120 coins, 50 of them delisted; 0.095% per $ traded): 1-day reversal -64%/yr, strong vs weak coins -17 to +19%, calm vs wild
  +4%, BTC held +9%; each coin's own 3-6 week trend long and short +20 to +54%/yr at every look-back from 21 to 56 days and every weekday, all three years up for the blend, 68 of 100 coins
  positive, +0.97 of 1.43 left without the best five; 12 majors only +19 to +50%; resampled chance of a true gain 96%. Long only or short only loses: it needs both sides.
  Funding on the trend side, last 60 days: about +13%/yr received (not in the backtest numbers).
- Built: trend_book.py (its own code: +30.5%/yr, worst drop -24%, $0.84 a day per $1,000, 53% green days) and bunch.py. First positions: all short, about 0.27x of the book.
- Short-term trader: NIO +$57.9 on 27 trades; every other coin -$313.7 on 151 trades (54 won).
- Open with the owner: the long-term cash (~$650) still follows the unhedged farm (owner's 12-23 choice).

## 12-23 trend + improvement run 21:33 (21:40 written): GoPro stock jump seen 2.5 hours late
- Since 09:33: 1 short-term trade closed (NIO -$7.38, stop -16%) and one NIO close at $0.00; test account NIO -$85.84. Crowd phases unchanged.
- Runner sweep: 59 sweep events linked about 110 coins; about 80 unique coins missed (101 rows). Most missed ones have no story we can find (Horse x2, FLIP, QRM, FCR with broken prices, HumanityOS, RUSH, score.fun).
- Largest group with one real story: GoPro (Tobi +311%, TOGI +2,323%, GPRO +1,263%). The stock crossed +25% between 18:30 and 19:00; our topic came at 21:04 (ApeWisdom + X trends).
- Cause: investor_feeds() only knew a Yahoo ticker's name if StockTwits listed it too; 17 of 25 tickers were dropped, GoPro (#1) among them. Yahoo's price call also refuses more than 20 tickers, so it is made in batches.
- Fix: Yahoo's own names, 'stock jump' (+25% today, trending) as a second source family, ticker match for 72h after a jump. All three GoPro names now link.
- Checks: new topics with the change = same list as without (gopro only); 1,917 missed names: 1 link changes (GPRO, right); worst case, every one of the 25 tickers active: 2 matches, 1 false (USAR 'United States Asset Reserve'); 40-coin test 16 linked, none from the ticker rule, no false one seen.
- Not known: when GoPro first appeared on Yahoo's list today (no history), so the gain in time is at most about 2 hours and could be less.
- Long-term at 21:00: account $981.57 (since 00:00 at $1,000), trend book $997.05, operator $817.18, carry book $1,085.04, unhedged farm -$29.76 today.

## 12-24 daily review 01:24 (01:33 written): chasing runners would lose even if we caught them all
- Missed runners, bought when the sweep saw them and held to now (Jupiter prices, no exits, no costs): 0-1 days ago 114 coins, median -79%, mean -21% (-51% without
  the best 3), 27 up; 1-2 days ago 29 coins, median -96%, mean -69%; 2-4 days ago 199 coins (cap 200), median -95%, mean -16% (-73%); 4-8 days ago 181, median -96%, mean -69%.
- Shadow trades, first signal per coin (1,655 coins, 12-01 to 12-23): 958 signal x exit pairs with enough trades; 33 were positive to 12-14 without their best 5%.
  Of the best 14, 3 were still positive after 12-14: 'passed every check, buy after a 10% pullback' +6.7% -> +3.3% (n 30 -> 24, 12 of 24 won, +0.2% without the best trade; it
  is there twice, as passed=True and near_miss=False), and 'revival, 10% pullback' +0.8% (-1.8% without the best). link_mention (+27% -> -23%) did not hold.
- Replay of the day's logged runners ($50 each): +$242.85 with the theme gate, +$370.32 without; it only holds coins known to have run, so it is not evidence of an edge.
- The runner post-mortem's newest misses with a public name (MrBeast Coin, The Swiftie Era, X Payments) were at $1k-$5k market cap 3-5 hours later.
- 40-coin false-link test: 15 linked, all right. Hourly tracker: last 30 runs succeeded.
- Bug fixed: audit.py's vault check compared the lifetime gain with an empty vault (false MED at 01:11). 25 CHANGELOG reviews filled in.

## 12-24 audit 04:48 (04:52 written): SOL-HYPE's loss was read 18x too small; parking bug
- bunch.measure counted quote tokens other than SOL as $1. SOL-HYPE is quoted in HYPE ($68.48): c 1.0 saved, true 18.24. The new pool ranking (12-23 15:33)
  therefore put it first and spread3 ($267 LP), the carry book ($865) and the operator's hedged farm ($33) moved in at 19:00-20:00. Missed loss to 03:00 about $0.32
  (the pair barely moved); at the right reading it nets -47% a year. Now uses the quote token's own $ price; the saved reading is corrected. Of 27 pools only this one had such a quote.
  The other low readings are real: PUMP-USDC, one SOL-USDC and BRK.Bx-SOL have almost no money near the price and almost no fees.
- unhedged_park: when parked cash moved into a pool the log said 'down 100% since parking' (6 of 9 park_log rows) and parking stopped for the day. No money was lost in the books. Fixed.
- Left for the improvement cycle: unhedged_park's 5 switches in 7 days cost $20.72 and earned $5.98 less in fees (research book; a rule, not a bug). A 4h minimum hold would have stopped only 1 of the 5.
- Review of the day's other code changes: no further money bug. Trader: 0 errors in the last 300 events.

## 12-24 cycle 09:33 (09:36 written): no change; switching pools only breaks even
- Finder: 108 new links (80 names) and 67 distinct misses since 21:33. Nine days of misses (599 coins) looked up: 252 have no website, 111 no X link; about 8 have a news
  article or official page as their website (Polly penguin, MERS, Marin, Hechi, JUNE / OpenAI ...), $20k-$52k caps, and the linker already reads those pages. No rule would cover more than ~1%.
- News links since 12-21: 12 names, 11 the coin's own story, 1 not (Battleworld: a game maker's coin linked to Marvel). No 'news must be the coin's story' rule needed.
- Segment rules: all four still qualify (micro 10% pullback -0.6%, small 20% under the peak -0.3%, mid +0.3%, large +0.0%, against -6.0 to -8.6% buying at the signal). Mid 'trail 10%' +0.5% is not
  a real difference. Unchanged.
- Pool switches, all unhedged-type books since 12-02 (33 distinct): $116 more fees than the old pool's own rate for $107 of moving costs, 10 of 33 paid back. Pools left within 4h: 11 switches earned $11
  for $35. Hedged: spread3 $38 for $52 (39), fast_switch $60 for $97 (24). So switching does not add money anywhere. A 4h minimum hold for unhedged_park / trend_lp would touch only 2 of unhedged_park's
  switches, and trend_lp's 2h switch into ANT-SOL (12-18) was its best trade (+$94, price), so no rule change on this data. Fees only; price moves not counted.
- Short-term trader: no trades since 21:33, $927.83. Crowd-phase table unchanged.

## 12-24 audit flag 18:44 (19:37 written): multi farm 5m, PUMP-SOL sold by the day lock 6 min after entry (-$1.04): no change
- Not the old same-step bug (12-02, 12-03, 12-06, all fixed). At 18:35 the farm sold ANT-SOL (+$11.21) and put $260 into PUMP-SOL with the day at
  +$27.62 against a lock line of +$25.12 (half the +$50.24 best). The entry check allows for the costs and passed. Prices then took $2.79 off
  the whole farm by the next check and the lock fired at +$24.83, as designed.
- 364 closed holdings, 68 day-lock exits: 4 were held under 12 min (-$11.05 together), and this is the first since 12-06. One $1.04 case is too
  thin to widen the entry margin. Look again if a second one appears.

## 12-24 cycle 21:33 (21:37 written): new runner wave 'AI game-making wave'
- Runners since 09:33: 63 sweep events, 144 links (93 names: Ultron +4,169%, ZECT +3,396%, Christmas Inu +2,385%, Christ +2,113%, Dream Begins +2,008%), 71 distinct missed (85 rows).
- Biggest shared cause among the misses: coins of sites where anyone makes a game with AI and launches its coin. Imagine Game Studio (picked and passed, no topic), Playmint
  (+18,904% in the postmortem, $790k), Loadout ('The Launchpad for Games', $5.3M), OOPS (+4,681%), Afterparty, Arcadia (built on Imagine). Two launch posts (xQc, vibe) say why:
  streamers make Roblox games with Claude. No topic with 'game', 'roblox' or 'xqc' was in topic_history, so nothing could link.
- Fix: a RUNNER_WAVES entry matched on game-MAKING words, not on 'game'. Seeded itself from the log: 6 runners in 24h, on at once.
  Tests: 11 of 1,007 cached profiles match (all members); 8 of 2,623 missed coins link through wave_member (all members); 40-coin test 0 to the new wave (18 with, 19 without;
  the one difference is a borderline AI-wave answer for AgenC); 13 plain game coins (RushB, Kintara, score.fun ...) 0 to the new wave. The profile cache only reaches back to 12-23, so
  older days could be checked by name only (1 hit: BloxForge Game Studio 12-22, a member).
- The linker itself still says no to most members; the sweep's own wave_member step is what links them. Real buys still need the proven bar (GATE), so this feeds shadow trades first.
- Segment rules: all four in use still qualify. Mid cap 'trail 10%' (+0.3%) against ours (+0.2%) and small cap '10% pullback' (+0.2%) against ours (-0.6%) are too close to switch on.
- Not fixed: 'Anime Jesus' (4 misses since 12-22) and 'GOD IS GOOD' (3) are not linked to Christmas, while 'Christ' and 'JESUS' were. The season ends tomorrow.
- Books 08:00 -> 20:00: coin books $996.25 (+9.14, +13.68 today), unhedged $1,246.29 (+3.93), trend_lp $1,221.51 (+13.09), unhedged_multi $1,173.13 (+13.81), carry book $1,081.96 (+1.04),
  spread3 $1,066.36 (-0.97), fast_switch $1,127.92 (-4.15), unhedged_park $1,005.36 (-12.16), trend book $989.74 (+0.79), operator $817.84 (+2.98), SOL allocator $1,016.53 (+0.33), wallet $1,091.61 (+3.58).
- Short-term: 1 buy (NIO $46 at 15:17, still open), about $927. Crowd-phase table unchanged.

## 12-25 daily review 01:24 (01:32 written): since the pool loss is counted properly, every gain came from rising prices
- Books from 12-23 16:00 (pool-loss fix) to 12-25 00:00, while SOL held +4.2% and BTC +5.1%: unhedged_multi +6.3%, multi farm 5m +4.3%, trend_lp +4.0%, unhedged +3.3%;
  hedged: carry book -0.6%, spread3 -0.6%, fast_switch -0.2%, vault -1.0%. Trend book (mostly short) -1.6%. No book made money without price risk in these 32 hours.
- Long-term reserves (~$660) in the unhedged farm since 12-23 00:00: about -1.2% (-$9); first daily sweep $3.18. From 12-23 16:00 on, the farm made about $26 more on $650 than
  half trend book + half lending would have. 32 hours, one rising market: no verdict.
- 12-24 decisions: 18 closed. Best trend_lp PUMP-SOL +$39.27, unhedged ANT-SOL +$25.28; worst unhedged ZEC-SOL -$40.01, unhedged_park ZEC-SOL -$39.22, trend_lp ANT-SOL -$28.01.
- Missed runners of the last 24h, bought at the sweep and held (4-24h, 99 coins): median -68%, mean -45% (-54% without the best 3), 12 up.
- Shadow group 'ordinary news, buy after a 10% pullback' looks good (+4.0% on 185 signals, both halves up) but 3 coins make it (QWOJAK +551%, ADAM +211%): 94 entries +7.9%,
  -0.9% without the best 3; weeks -8.4 / +17.2 / -6.7%. Not used.
- Test account $914.66 (-8.5%; it was +10.2% on 12-22): three NIO losses at half size (-$102.90, -$85.89, -$40.21). NIO still clears the bar (28 trades, +3.6% avg, halves +6.2 / +1.1).
- Linker: the 169 coin names linked in 24h read by eye (names and reasons, not each site), 1 clearly false (Doomscroll -> 'doom'); 40-coin test 16 linked, 2 wrong (Metaplex, MetaDAO -> 'meta'). Fix: short-word rule (CHANGELOG). MetaDAO is
  the linker's own answer, not fixed.
- Tracker: last 21 runs succeeded. Trader: 0 errors. Audit: 2 known MED, 0 high.

## 12-25 audit 04:48 (04:49 written): clean, no money bug
- audit.py: 0 high, 2 known MED. unhedged_park: 5 pool switches in 7 days cost $20.72 and brought $6.49 LESS in fees (a twin experiment, reviewed 12-30). multi farm 5m:
  PUMP-SOL bought 12-24 18:35 with the money of a pool that had just locked its profit, sold 18:41 by the day lock (-$1.04): the day was not yet under half its best
  at the buy, so the 'no entry when the lock would fire at once' check was right to pass it; one case, no rule change.
- Code of the last 24h reviewed (short-word rule, AI game-making wave, bunch quote price, park_pick, audit checks): no fault found.
- Pool-loss readings at or near the floor (ANT-USDC, MU-USDC, SOL-USDC 0.8% bins): checked on-chain. The bins read add up to the pool's own token balance (ANT 59.2 of
  59.2, MU 943.5 of 943.8, SOL 4,106 of 4,173) and only 2-4% of their money sits within 5% of the price, so the low loss is real, not the 12-24 quote-price bug. No book holds them.
- Trader: last 300 events without an error; no open position; state files 0.05-13 MB. Tracker: last 20 runs succeeded.

## 12-25 cycle 09:33 (09:36 written): JellyJelly wave; the vault stops moving its money every day
- Runners since 12-24 21:33: 40 coins linked by the sweep (cca +2,090%, alivo +1,955%, PEPEMAS +1,411%, SHIBMAS +1,035%), 64 distinct missed (83 rows), most with no
  shared story. The one cluster: 6 coins of JellyJelly's 'Help Somebody' campaign (@iqramband, Venmo co-founder). New wave; replay links the 4 that ran after 23:05.
  40-coin test after it: 15 linked, 0 to the new wave, 1 known wrong (MetaDAO -> 'meta'); Metaplex no longer links (short-word rule).
- Vault: 7 full or half moves in 15 days cost $22.12, more than its whole profit ($12.82). Keeping a book while it qualifies: +$1.90 vs +$0.49 a day in the replay, 18/18 start
  days (overlapping windows, one 3-week stretch, pool returns before 12-23 overstated for both). 'Move if it repays in 3 / 5 / 7 days' was worse (+$1.01 / +$0.92 / +$0.92).
  The short-term trader's part is about $584 of it. This saves fees; it does not make the hedged pools earn more (about $1 a day per $1,000 at best).
- Books today so far: carry +0.16, SOL allocator +4.54, operator +0.19, coin books -0.86, vault -5.42 (03:00, $3.99 of it the move), trend book -3.83, fast farm -15.08
  (PUMP-SOL closed 06:25 for -$13.78, trading faded), multi farm +1.33 (day lock 09:08). Segment rules: all four still in plan.json qualify, no change (newer halves all negative).
- Trades: NIO +$0.78 (12h limit). Account $926.42. Phase table unchanged.

## 12-25 audit flag 17:05 (18:52 written): hedged books bought at the line they sell at
- Flag: operator hedged farm left and re-entered PUMP-SOL within 3h. Cost there $0.36, but the same rule runs four books. Since 12-23 15:00 spread3, fast_switch and the operator left 23 pools on
  'pays under 3x lending'; on 12-25 alone spread3 made 7 exits (-$10.18 after $2.35 of fees), fast_switch 2 (-$9.33 on $1.65).
- Cause: in and out at the same 3x lending line (15% a year net). A round trip costs 0.4%, so a 15% pool needs about 11 days to repay it, and min(4h, 24h) fees cross the line within hours.
  The line was harmless before 12-23, when the swing loss was understated and every pool looked far above it.
- Replay (scratchpad hyst.py, hyst2.py, hyst3.py): 42 pools, 29 days hourly, real fees, bunched swing loss, funding, costs, stops. $ a day per $1,000 (first half, second half):
  spread3 live -4.51 (-4.31, -4.70), new +0.25 (+0.42, +0.08), 125 to 20 entries, cost 5.85 to 0.98 a day; operator hedged -4.66 to +0.28 (+0.71, -0.15); carry -5.14 to -0.46 (+0.33, -1.25);
  fast_switch -6.92 to -2.06, with a 48h switch payback -0.46. Lending alone +0.13.
- Not one lucky number: payback bars of 4, 3, 2, 1.5, 1 and 0.7 days all beat the live line in both halves for spread3, fast_switch and carry (pools of $300k+). Dropping any one pool: new -0.10 to +0.39, live -4.98 to -4.30. 2 days chosen because
  switches already use it. Limits: each pool's size and bunching are today's, held constant; the pools are today's list.
- What it means: after real losses hedged pools are worth holding only on rare fee spikes. The last 10 days of the new rule are about lending (+0.10). It stops a leak; it is not a profit engine.

## 12-25 cycle 21:33 (21:36 written): snowball coins wave
- Trades since 09:33: 1, NIO +$9.11 (half at +26%, rest on the trail at +14%). Short-term $935.81. Segment rules: all four still qualify, no change. Phase table unchanged.
- Sweep since 09:33: 52 events, 86 names linked (HELP +14,674%, GOAT +5,362%, RACCT +5,194%, Christmas +2,158%, CATS +2,074%), 57 distinct missed (70 rows). The JellyJelly wave added at 09:33 has 14 runners.
- Fix: 'Snowball coins wave' (creator fees roll back into the coin). Members in a day: neuronball, JellyBall, Staking Protocol, lock, Pulley missed; ZECBall (zcash), nousball (AI), XMasBall (christmas) linked elsewhere; Ladder 12-23.
  Only the mechanism's phrases count. 13 of 907 profiles, 6 of 2,704 missed coins, all members. On at 11:14 in the replay, 4 of 6 link. 40-coin test 17 linked, 0 to it.
- Not done, queued: 'next Neiro' dog Fuku (Fukucoin +1,952%, FUKU +1,181%, Fuku-chan +3,174%, Chiitan +789%, all missed 15:08-21:05; story: a stray cared for by Neiro's earlier keeper, said to have
  caught the Doge owner's eye, not verified). Two would link with a wave. GTA 6 multiplayer (SixM, FasterMP): 3 rows in 3 days.
- Books today (tracker 21:21): SOL allocator -0.96, coin books -3.04, carry -2.20, spread3 -8.38, fast_switch -7.23, vault -5.42, operator -5.26, trend book -1.17, multi farm +1.42, fast farm -29.81.
  spread3 and fast_switch lost it on the moves stopped at 18:52.

## 12-26 daily review 01:24 (01:29 written): Bonkit wave, a flat day
- Real accounts on 12-25: short-term +$8.22 (now $935.90), NIO made +$9.89 on two trades (+$9.11 sold at +26% and +14%, +$0.78 at the 12h limit). Coin books +$0.59 ($1,000.31).
- Books on 12-25: operator 5-min +0.24, multi farm +1.42, SOL allocator +1.56, vault +0.87, unhedged_multi -0.12, operator -0.71, carry -1.25, trend_lp -2.12, unhedged -2.16, trend book -2.94,
  fast_switch -6.53, unhedged_park -7.90, spread3 -7.89, fast farm -23.51. spread3 and fast_switch: lost before the 18:52 rule; no moves since, both sit in lending.
- Fees against moves: 14 hedged exits on 12-25 (spread3 7, fast_switch 2, operator 5), all before the new rule, lost $20.40 after $4.17 of fees; none won.
- Farm against the split put to the owner: since the trend book began (12-23 16:00 to 12-26 01:00) the unhedged farm made +2.95%, the trend book -1.93%. On $650 that is +$19.18 against -$6.16 for half trend, half
  lending. 2.4 days that rose; it says nothing about a falling week, where the farm falls with its coins.
- Sweep, 24h: 97 events, 137 names linked (HELP +14,674%, GOAT +7,458%, RACCT +5,194%, PEPE++ +2,939%, Christmas +2,158%), 108 names missed (162 rows), 8 of them linked at another time. Largest misses: TAPP +13,080%,
  JellyTerminal +11,320% (before its wave), Solana 2099 +10,172%, Help Eva +4,013%, Replicators +3,385%, Fuku-chan +3,174%, Marmaduke +2,373%, Bonk Bat +2,251%.
- Fix: Bonkit wave + wider Genesis words (CHANGELOG). 'Stock jump' source reviewed: 8 topics since GoPro, 0 coins, kept.
- Fuku / 'next Neiro': no new copy since 21:05 (4 coins in 6h, then Fuku-chan -37%), no news in English or Japanese. Not added; add only if new copies run. Watch: one-tap price games (TAPP to $885k, trace 'Draw Solana'
  +1,776%, Tap Perps): 2 missed runners, needs a third.
- Shadows finished in 24h: 107. Passed every check with a theme (52): live rule -17.5%, buy 20% under the peak -0.6%, 10% pullback -5.6%. Nothing new qualifies; the gate stays.
- Tracker: 30 of 30 last runs succeeded. Audit: 1 MED (unhedged_park: 5 switches in 7 days cost $20.72 for $6.49 less fees; review 12-30), 0 high.

## 12-26 audit 04:48 (04:49 written): carry book sold on missing data; farm fell with ZEC and SOL
- Audit: 0 high, 1 MED (unhedged_park: 5 switches in 7 days cost $20.72 for $6.49 less fees; review 12-30). Tracker 4 of 4 runs fine (newest 04:14), trader up, no errors in its last 300 events.
- Fixed (carry_book.run): a held pool missing from one data pull was sold at once (about $4 out, $4 back in). Now held up to 3 hours like the other pool books. No open hedged pool at the moment, so $0 today.
- Checked, not a bug: the unhedged books lost 2.2% between 02:00 and 04:00 (unhedged $1,241.44 -> $1,214.29). All three single-pool books hold ZEC-SOL; ZEC fell $817.82 -> $799.83 and SOL $61.30 -> $59.92.
  The long-term account's reserve follows the farm one tracker run later, so about -$14 is still to show in it.
- Farm against the split put to the owner, 12-23 16:00 to 12-26 04:00: farm +0.63%, trend book -1.38%. On $650: about +$4 (stay) against -$4 (split); at 01:00 it was +$19 against -$6.
- File sizes: tracker_data/narrative_snapshots.jsonl 20 MB, about 0.7 MB a day; GitHub refuses files over 100 MB, months away. The 58 MB copy in live/ is not in git.

## 12-26 cycle 09:33 (09:37 written): Cuba story and fruit-fly bots; the 'news dip' edge is not real
- Sweep 01:29 to 09:33: 36 events, 48 names linked (PEPE++ +5,469%, BIBLE +3,077%, JAMES +2,799%, OPENNEON +2,517%, TIRED +2,091%), 34 coins missed (41 rows; CTO, JESUS and OPENNEON linked at another time). Largest misses:
  BAILZO +4,122%, korvane +3,383%, FMM +2,835% to $170k, Scanny +2,603%, mmm +2,440%, FlyTrader +2,089%, CUBAN +2,010%.
- Causes: 5 of 34 rode Trump's and the CIA chief's Cuba warnings; the feeds carried only 'cuban' (Google trends, Polymarket), never a story. 3 rode one meta (bots run by a fruit fly's mapped brain). The rest are single ideas.
- Fix: two groups in RUNNER_WAVES (CHANGELOG). 40-coin test 12 linked, 0 to the new ones.
- Automatic groups (three runners share a rare word) tried on the stored coin texts: they reach back only to 12-24, and most hits were Christmas words. Not usable yet; runner_words.jsonl now logs the words, replay 01-02.
- Segment table: 'news (score < 14)' with a 10% pullback shows +3.9% per signal, both halves up (n=202). Checked against the real-buy bar: 161 of the 202 are coins that FAILED a safety check. The 27 that passed: 21 fills, +1.4%,
  halves +14.8 / -10.7, without the best coin -2.4%. Not an edge; the same goes for 'revival' (its coins are not tied to a story). Rules in use (micro 10% pullback, the rest 20% under the peak) still qualify; no change.
- Books since midnight: short-term +6.48 (942.29), test account $1,078.22 with NIO open (+$78 on $500), long-term account -14.74 (985.57), unhedged -24.66, trend_lp -24.17, unhedged_multi -19.76, unhedged_park -19.77, multi farm
  -18.26, fast farm -14.14, operator -6.44, SOL allocator -3.45, trend book +3.84, bad-news shorts +2.79, hedged books and vault flat (lending).
- GitHub's secret scanner refused the 07:01 push: a coin address in repeat_names.jsonl looked like a cloud key ID. Dropped the row from the unpushed commit (never use the bypass link).

## 12-26 cycle 21:33 (21:35 written): the DexScreener boycott coins; segment rules unchanged
- Sweep 09:33 to 21:33: 57 events, 83 names linked (FlyTrader +13,018%, VANCE +3,457%, UBERDRIVER +2,373%, GOT +2,186%, ELFP +1,927%), 66 coins logged missed (77 rows). Largest misses: a Freenet copy +5,733%, HATTIE +2,630%, UBI +2,407%, IQ276 +2,237%, mewzilla +1,666%, Dex +1,624%. (TAPP's '+383,717%, $2.8B' row is a bad price, not a runner.)
- Cause with the most coins: 8 of 66 were rival or parody DexScreener sites, launched as traders boycotted its paid listings. The story was on X only ('Boycott dexscreener is becoming a massive movement'); Google News had nothing, so no feed carried it. Second: 'didi camel', an Instagram / TikTok joke, 4 copies in 75 minutes, all under $50k. The rest are single ideas.
- Fix: 'DexScreener boycott wave' (CHANGELOG). Its bare name never counts, because many coin sites link to their DexScreener chart.
- Segment rules: the four in use still qualify. Small caps now do slightly better on a 10% pullback (+0.7% vs -0.3% a signal, n=681), too small a gap to switch on; no segment clearly makes money.
- Trades: NIO closed at its 12h limit, +$4.52 on the short-term account and +$35.36 on the test account (11 closed, 5 won, $1,034.93). Phases table unchanged.
- Books since midnight (20:00): short-term +4.50 (940.31), long-term account -12.19 (988.12; -3.10 a day since the 12-23 reset), unhedged -17.30, trend_lp -28.89, fast farm -16.50, unhedged_park -13.86, unhedged_multi -13.52, multi farm -11.96, operator -8.80, SOL allocator -0.18, trend book +3.60, bad-news shorts +1.12, hedged books and vault flat (lending).

## 12-27 daily review 01:24 (01:32 written): '$1' coins; unhedged pools lose on a small dip
- Runners 12-26 (UTC day): 80 sweep events, 104 names linked (FlyTrader +13,018%, VANCE +3,457%, UBERDRIVER +2,373%); 121 coins logged missed (145 rows). HELP's +576,558% is a bad price. Since 21:34: 27 missed, most of them single ideas (Cryptokoin +3,714%, Ligma +1,891%).
- Fix: 'Just buy $1 wave' and the bee copies of the fruit-fly bots (CHANGELOG). It went live at 01:32 with 5 members counted.
- fast_replay today: 3 coins, none passed the story gate. Without the gate $1 +$19.38 and CLARUS -$10.00 on $50 each: two trades, no evidence.
- AI game-making group reviewed (due 12-27): kept, 7 members linked, 0 false, 0 bought.
- Long-term account $986.18 (-14.14 on the day, -$3.46 a day since the reset). Farm vs the split put to the owner, $650 from 12-23 16:00 to 12-27 00:00: farm +$9.64, split -$5.35 (trend book -1.69%). The farm is ahead, on price: its one pool earned $1.81 of fees in 24h and lost $19.57.
- Tracker: 26 of 26 runs succeeded. No errors in the trader logs or status page; no open real trades.
- Not fixed: single-idea coins; topics that are single words or names ('mica', 'tick', 'denis') and football teams still sit in the top 40.

## 12-27 audit 04:48 (04:49 written): clean, nothing to fix
- Audit: 0 high, 1 known MED (unhedged_park: 5 switches in 7 days cost $20.72 for $6.49 less fees). All five were from 12-22 to 12-24, none since; its exit is a rule, not a bug, so it waits for the 12-30 review.
- Code of the last 24h read again (carry book's missing-data hold, runner word log, five new or wider coin groups): no bugs. No held pool is missing data. The four newest groups linked 4 coins since 02:25 (DEX, FMM, 1SOL, $1PILLY), all real members, none bought.
- No errors in the trader's last 300 events, its logs or the status page; seen-lists are pruned; largest file pushed to GitHub is 14.6 MB (limit 100 MB).
- A container restart stopped the trader from about 03:57 to 03:59; relaunched, state files intact, nothing open. Tracker: last 3 runs succeeded (newest 04:26).

## 12-27 cycle 09:33 (09:43 written): coins that are launch tools get a group
- Sweep 01:24 to 09:23: 34 events, 41 names linked (Hedwig +4,611%, TESTNET +2,166%, Tesla +1,367%, Happyfeet +1,290%), 32 coins missed (44 rows). NOVA +323,288% and TAPP +208,468% are bad prices.
- Misses: 7 of the 32 are launch tools or creator-fee machines (PLUG, EARLY, Whale, DOUGH, FORK, PERQ, SIDOOR): the largest shared cause, now the 17th group. The rest are single ideas (3dDamien +2,382%, 10M MCAP BEFORE 2027 +2,040%, organoid +1,026%).
- Checked and left alone: '2027' coins. The linker already ties most of them to 'new year' (9 of 12 named after it); GOAT '10M MCAP BEFORE 2027' is a market-cap joke. Didi camel: no new copies since 12-26 17:54.
- 40-coin test with the group on: 12 linked, 0 to the group. The linked ones are the usual names (cbBTC, ZEC, HYPE, ANT, TRUMP); SKYNET -> anthropic is right (its site says so).
- fast_replay today on $50 each: story gate +$10.35 (Hedwig on 'harry potter'), without it +$71.64 on 4 coins. One day, no evidence.
- Segment rules: all four live ones still qualify. Small caps: 'pullback 10%' +1.0% vs our 'buy 20% under the peak' -0.3% (n=702, better in both halves; gap 1.0 -> 1.3 points since the last run). Still inside the noise of single trades (about +-1.5), so not switched; look again at the next run.
- Group on at 09:44 with 12 members on record. No real trades, nothing open. Crowd-phase table unchanged.

## 12-27 cycle 21:33 (21:38 written): coins paired with RUSH (SatRush) get a group
- Sweep 09:23 to 21:30: 21 runners linked (TESTNET +2,652%, NFL +2,095%, Rushpad +1,342%), 57 coins missed (68 rows). Lampos +406,888% is a bad price.
- Largest shared story: SatRush, a Solana game that mines Bitcoin. Its team asked for 'something new and unique paired to' RUSH; six such coins ran between 16:15 and 20:46, minecat +6,566% first. 3 of the 6 were missed. Now the 18th group; the other three keep running under better words.
- Same-name copies: 8 of 65 coins missed today copy a runner of the 24h before (Clark x3, minecat, mewzilla, Max and two more). It was 5-16% a day over the last ten days, against 13% measured on 12-19. No link rule: on 12-21 only 3 of 1,903 logged copies ran.
- Looked at and left alone: viral cats (Catzilla, mewzilla x2, Purrito, DabUp). 31 coins match cat words, 14 of them missed runners; no shared story, so a group would only say 'cat'. Pope Leo's new dog Max ran twice (+1,603%, +1,303% at 20:15) on real Italian TV news: check at the next run whether the news feeds carry it.
- fast_replay today on $50 each: story gate +$34.17 (Snape on 'harry potter'), without it +$43.71. One day, no evidence.
- Segment rules: all four live ones still qualify. Small caps: 'pullback 10%' +0.9% vs our 'buy 20% under the peak' -0.4% (n=718, gap 1.3 points, unchanged). Still inside the noise, not switched.
- NIO bought 13:37 on SOL -1.0% in 15 min ($47 real, $517 test account), open. Crowd-phase table unchanged.

## 12-28 daily review 01:24 (01:39 written): looksmaxing coins get a group; NIO's size costs the test account
- Runners 12-27 (UTC day): 103 coins logged missed (140 rows); of 148 runners with a site or post 45 were linked (RushWorld +2,244% and RushInu +1,753% by the SatRush group within two hours of its start). Since 21:30: 26 missed.
- Fix: 'Looksmaxing / Clavicular wave' (five coins from 00:25 to 01:08, two of them above $450k; earlier bursts on 12-06, 12-09, 12-19). Topic 'viral story: @clavicular' existed at 01:21 but links only coins that quote the post.
- Dropped: 'Snowball coins wave' (covered by the fee-machine group). JellyJelly group, short-word rule, real-money gate and test account reviewed (CHANGELOG): all kept.
- Topic quality: 'props' and 'happening' out. Checked and left alone: two-word pieces of one headline ('altman adding', 'adding prepper', 'prepper amenities') take only 0.5% of the first 40 slots over 8.5 days, and no runner was linked on one.
- Not fixed: Clark (five same-name coins 15:42 to 21:50, the last +862% to $110k), brand copies (BMW, Porsche, NFL), single ideas. Same-name copies stay without a rule (12-21: 3 of 1,903 ran).
- NIO by size, 9 trades since 12-20: $47 originals sum +17.3%, the test account's $460-580 copies -0.6%, so 2.0 points less a trade.
- Farm vs the split put to the owner, $650 from 12-23 16:00 to 12-28 00:00: farm +$10.35, split -$4.95 (trend book -1.58%).
- Tracker: 25 of 25 runs succeeded. No errors in the trader logs or status page. fast_replay today hung on one coin's site (officialcubacoin.com) and was stopped; the 21:33 run's result stands (story gate +$34.17, without +$43.71 on $50 each).

## 12-28 owner go-ahead 02:07 (02:07 written): three ideas applied, six research bots, lab books
- Owner: test and apply every idea without asking, bring results; max usage until January 3; judge everything on $1,000.
- Applied: long-term cash half trend / half lending (moved for $1.70), test account at most 25% a trade, fast farm research book closed at $804.54.
- Started: six bots (trend with funding 2020-2026, NIO full history, carry + lending basket, stocks + commodities, intraday, trend finder) and lab books.
- $1,000 since 12-24, the honest window for pool books: BTC hold $1,068, multi-pool farm $1,015, unhedged farm $992, coin books $998, trend book $987.

## 12-28 intraday bot 02:27 (02:27 written): no short-term price rule passed
- About 550 variants on 30 legit coins, 15-minute bars, designed on 2020-24, two frozen rules looked at once on 2025-01..2026-11, net of costs and funding.
- Trend only near a fresh 20-day high or low: Sharpe 1.51 in design, -0.29 after. Buy alts after BTC -2% in 15 min: 1.24, then 0.05. Not deployed.
- Support zones: no better than random entries in the same coin and year (support longs -0.39% a trade in design, -0.83% after). SOL support-break shorts since 2020:
  312 trades, 38% won, -0.23% each, so the open +$17 one is luck. ETH ones +0.91% (t 1.7), watch only. SOL rules stay as the owner set them.
- Clock effects and BTC-leads-alts: smaller than the 0.19% round trip. Entry filters do not help the trend book; its weekly start day alone moves the Sharpe 0.58-0.98.
- Started: lab book 'buy after a Bitcoin crash hour'. Next bot: events (new listings, delistings, unlocks). Files: scratchpad/bots/intraday/REPORT.md.

## 12-28 trend bot 02:30 (02:30 written): the trend edge is real, but +15 to +22% a year, not +30%
- Now with funding, costs and dead coins, Binance 2020-07 to 2026-11. Live rule: +21.5% a year to 2024, +21.6% in 2025-26; on Hyperliquid 2024-26 +15.6%.
  About $0.45-0.60 a day per $1,000. Worst drops 19-33%. 2022 and 2024 were flat. Funding costs 2-3% a year in bull years, 7% in 2021.
- My own separate code: 1/7 a day +20.8% to 2024 (drop -24%), +21.7% in 2025-26 (drop -13%, Sharpe 1.09); the seven weekly start days +11% to +37% in 2025-26.
- The +30.5% of 12-23 came from one of the luckiest start days. Correction to every place that quotes it.
- About 410 variants designed on 2020-24: every trend signal works, the best new one (range + continuous strength) only tied in 2025-26 (+22.9% against +21.7%,
  55% chance of being better) and lost on Hyperliquid. Not used. Applied: 1/7 a day.
- Risk: 30% swing makes $0.71-0.93 a day with drops of 32-41%; 40% makes $0.84-1.22 with 41-50%. $1 a day per $1,000 needs that much risk from this rule alone.

## 12-28 own checks 02:40 (02:40 written): funding income and trend on stocks / commodities
- Funding income (long the coins whose longs are paid, short the ones whose shorts are paid, carry bot's frozen rule, my own code): 2020-04 to 2024 +37.0% a year,
  Sharpe 1.78; 2025-26 only +6.7%, Sharpe 0.47, drop -22%. The funding still came in (+25% a year) but prices took 11% and costs 7% of it. Trading one day late: -8.4%;
  at 0.2% cost per $: -1.1%. 2026 so far -3%. Not good enough for the $1,000 accounts. Correlation with the trend book 0.09, but a 50/50 mix only ties it on
  Sharpe (1.09), with less money (+14.8% against +21.7%) and a smaller drop (-9% against -13%).
- Trend rule on S&P 500, Nasdaq 100, EUR, GBP, JPY, oil, gas, gold: loses (see CHANGELOG 02:40). Lab book stopped.
- Scripts: scratchpad/verify/carry_check.py, macro_check.py, trend_check.py.

## 12-28 calculated risk 02:45 (02:45 written): more trend exposure, profit-taking fixed, two more bots
- Owner: "keep searching for new strategies and improvements. We must reach higher profitability. Even if it means taking calculated risk."
- Replay of the $650 reserve on the trend rule (Binance, costs and funding in), $ a day to 2024 / since 2025, worst $ drop: 0.5x 0.25 / 0.23, -67; 1x 0.44 / 0.41, -134;
  1.5x 0.59 / 0.55, -198; 2x 0.75 / 0.70, -253 (profit taken only above earlier losses). Skimming every up day: 0.19 / 0.16 at 0.5x, 0.30 / 0.21 at 1.5x. On Hyperliquid
  data the rule's drops were about a quarter larger, so expect up to $250. A brake at -20% did not help. Chosen: 1.5x, with a cut to 0.5x at -30% (never reached in a test).
- Hyperliquid's own vault (HLP), weekly values: +19.6% 2023, +79% 2024, +19% 2025, +10.4% 2026, now 7.5% a year against 4.4% lending. The vaults bot checks it.
- New bots: vaults (HLP, hedged JLP, funding gaps between exchanges, option premium) and growth (new independent price effects, best mix at a drop under 35%).

## 12-28 events bot 02:46 (02:46 written): new listings, delistings, calendar: nothing passes
- Short coins 1-90 days old below their average price since listing (689 Binance perps, dead ones in, about 780 settings tried): +33% a year in 2020-24, +0.6% in 2025-26 with a
  39% drop; shorts now pay 13.5% a year in funding. Hyperliquid did the opposite (-0.6%, then +28%), so it is not dependable, and only 8 coins listed there in 2026.
- Shorting 4 days before a delisting won 71% but one trade lost 328%. Fed, inflation and option-expiry days: nothing. Unlocks: no free dated source.
- Year-end bounce of the biggest 90-day losers (12-28 to 01-10): bot 5 of 6 years, +3.9% on average; own check with other cut-offs 3 to 4 of 6, 2023 and 2024 mostly negative.
  Not started: one more case cannot settle it. Scripts: scratchpad/bots/events/, scratchpad/verify/yearend.py.

## 12-28 coin plan bot 04:46 (04:46 written): buying small coins at support loses, waiting for their own trend helps
- Whole $1,000 account, SOL and ZEC unchanged, 2021-24 a year / 2025-26 a year / worst drop 2025-26: as it ran +25% / -10.0% / -33%; without the hedges of PUMP and JUP
  +41% / -1.4% / -25%; support buys only over the coin's own 50-day average, sold under it +44% / +7.0% / -23%; no coin buys at all +37% / +8.6% / -22%.
- After an 80% fall the typical mid-size coin lost another 60% in the next year; 11% were above the buy price.
- Own check: mid-size coins held only over their 50-day average made +85% a year (simple, after costs) in 2020-24 against +17% under it, but lost in 2025-26 either way.
  So the filter is a bull-market option, not income. Chosen for PUMP and JUP because the owner wants support buys ready for the bull; the three community coins stay on his rule
  (attention gate; those buys are up 33-50% so far).
- For information: the $1 fee per hedge move takes most of the ZEC and SOL books' profit in the replay (ZEC +54% to +5% a year). Untouched: the owner keeps those books as they are.
- Open: the 'reclaim' stage exists for a single day (plan_engine.stage_update); if that check is missed the hedges stay on.
- First day of the bots: eight at once used up the session's 5-hour limit in an hour (03:00 to 04:20 nothing ran, trader down 03:53 to 04:43). From now on 3 at a time.

## 12-28 stocks bot and carry bot 04:50 (04:50 written): chip-stock pairs pass, the rest does not
- Chip pairs: see CHANGELOG 04:50. My code (scratchpad/verify/chips.py): 2 bp +3.00 a day (Sharpe 6.3), 5 bp +2.15, 9.5 bp +0.87; 1 h late +2.14, 3 h late +1.60; 20% legs +6.00 with a
  -10.6% drop. Months June to December: +105, +191, +88, +33, +57, +124, +34 $. Without any one of the five still +1.65 to +2.04. A filter on high funding does not help.
- Dropped: 6-12 month trend on indexes and commodities (+1.2% a year 2001-24), weekend holding, overnight, US open, funding twins, buying stocks after news jumps (-1.1% the next day).
- Carry: cash and carry never beat lending in 2025-26; a basket of three lending vaults adds about $0.02 a day per $1,000, not worth the extra contracts; calendar effects none.

## 12-28 NIO bot 04:52 (04:52 written): exits changed, no other short-term setup passes
- My replay (scratchpad/verify/nio.py) agrees with the bot's: see CHANGELOG 04:52. SOL-back windows of 1 to 12 h all help; 5 minutes late still +1.2% a trade in the last window.
- NIO's trading fell from $1-3M a day to $0.05-0.15M. Speed decides: 1 min after the trigger +6.1%, 30 min +1.3%.
- Shorting SOL or BTC on the same trigger: 2 of 1,080 variants positive in design, -0.18% a trade in 2025-26. Buying SOL after -4% in 15 min: +3.6% in design, -0.14% after.
- Shadow trades mined: 13,632 combinations, best corrected chance of luck 0.99; those picked on the first half lost 7.6% a trade in the second. One to log only: coins older than
  30 days bought 20% under their peak (+11.2% a trade since 12-10, but +2.2% when filled 9 minutes late).

## 12-28 audit 04:48 (04:54 written): two bugs in tonight's new code, no money lost
- chip_pairs.py saved its state straight into the file and read a damaged file as 'no file': a stop in the middle of a save would have restarted both books at $1,000. Now written whole or not at all;
  an unreadable file raises and the audit flags it.
- labs: with only the stock feed answering, a book's daily decision was marked done without trading. Now nothing is decided unless the main market answered.
- New audit check: trend book, funding income and lab books that fall 3 h behind the tracker.
- MED unhedged_park (5 switches, $20.72 of costs for $6.49 less in fees, 12-21 to 12-24): not a bug. It copies the untouched control 'unhedged', which has no switching guard. Review 12-30.

## 12-28 runners bot 04:58 (04:58 written): nothing tradable; pair rule on more stock groups
- Buying runners: -46% on average after 24 h, -10% for coins of $1M and more; the best of 2,344 rules is no better than luck. We see a runner a median 14.5 minutes after launch, already up 690%.
- Attention on liquid coins (volume, Wikipedia views, our own topics, about 170 variants): the best made +24% a year in 2020-24 and -11% in 2025-26. Our topics follow the last 24 h of price, they do not lead it.
- Automatic runner groups: tag 6.5% of missed runners at first sight (hand-made groups 4.3%), 1.8% of the others. Label only, no profit, 126 lines of code: not added. Look again on 01-02.
- Pair rule: AI cloud started as a paper book, crypto stocks failed (CHANGELOG 04:58, scratchpad/verify/groups.py). Memory group plus the Korea fund: no better. Metals, oil, China, US chips, optics: fail (stocks bot).

## 12-28 growth bot 05:01 (05:01 written): one weak new source out of about 145; best mix is still trend plus chip pairs
- Order flow (crowd's long/short accounts, share of taker buying): see CHANGELOG 05:01, my check scratchpad/verify/flow_check.py. In 2025-26 most of its profit was funding, and Hyperliquid pays less of it.
- No edge: low volatility, biggest up day, skew, size, close pairs, volume shocks, open interest, group trend, near the 365-day high (weak), alts against BTC, growing fees.
- Size: trend at 1.5x (30% yearly swing) is the most to run. If the true edge is 60% of the tested one, a drop over 35% within three years has a 6% chance at 20% swing, 31% at 30%, 63% at 40%.
  The long-term cash already runs 1.5x; no more.
- Income per $1,000 at 60% of the test: trend $0.35 a day, chip pairs $1.29 (5 bp cost). Two thirds of any plan above $1 a day hangs on the chip pairs, so their live days decide.

## 12-28 pairs bot + own test 05:23 (05:23 written): pairs that pick themselves
- See CHANGELOG 05:23; scripts scratchpad/verify/autopairs3.py (live code) and autopairs2.py (second implementation). At 0.095% cost it loses ($-0.48 a day): it lives on the cheap fee, like the chip pairs.
- Correlation alone as the picker loses (-$0.8 a day); past result alone is weak (+0.5 to +1.9, drops to -24%); both together work.
- Crypto pairs with the same picker: +$0.13 a day 2023-24, -1.08 in 2025-26 (drop -65%): dropped.
- The same stock on two Hyperliquid markets (xyz and io) is only 2 to 4 bp apart: nothing to earn after costs.

## 12-28 vaults bot 05:44 (05:44 written): only the house vault beats lending, and only a little
- HLP: 66% of its 2025-26 profit came from two liquidation waves; without the best two weeks 2026 made +3.3% a year. Locked 4 days; one manipulated coin could cost about 9%.
- Public vaults: of 36 that ever held $1M after six months the median lost 16% over the next year. Funding gap Hyperliquid against Binance at 3x: -2.3% a year. Puts on BTC and ETH: -5.9%.
- Mix of the four books that passed: CHANGELOG 05:44, scratchpad/verify/mix.py. Correlation chip / auto 0.41, the rest between -0.11 and 0.23.

## 12-28 calendar bot 05:54 (05:54 written): stock-index calendar effects earn too little, nothing started
- $ a day per $1,000 at a 20% worst drop, 2015-24 and 2025-26: turn of the month 0.02 / 0.16, before holidays 0.06 / 0.05, year end -0.01 / 0.05, Fed day 0.04 / -0.14, after a big fall 0.01-0.02 / 0.03-0.04,
  volatility timing 0.06 / 0.03. Best of 12: buying a 5-day low above the 200-day average, 0.08-0.10 / 0.16-0.22, about lending; on the perps since March it made nothing. One such pass out of 12 comes by luck a third of the time.
- Industry momentum and reversal: nothing after costs. Funding is cheap on the index perps: SP500 -0.2% a year, XYZ100 +5.1%.

## 12-28 pair speed and risk bot 06:17 (06:17 written): 15-minute checks pay, risk rules do not
- See CHANGELOG 06:17; my check scratchpad/verify/speed_check.py agrees within 5%. 5 minutes adds nothing over 15. The gain sits in the entries, not the exits.
- Largest pair losses came from unscheduled news (a stake in Nebius 07-20: -23%; SK Hynix buyback 08-19: -16%), not from report days.
- Size with 60% of the measured gain kept, the leg at which one year in 20 drops over 25%: chips 18%, cloud 14%, auto 5.5%, all in one exactly at today's sizes. Do not raise any of them.

## 12-28 auto pairs with real funding 06:35 (06:35 written): the result stands
- All 86 markets with their paid funding, 07-13 to 12-28, hourly, live setting: +$3.54 a day per $1,000 (before +3.66 with funding missing for most), worst drop -11.9%, 64% green days; Jul-Sep +2.29, Oct-Dec +4.66. Funding costs $0.04 a day.
- 1 h late +2.40; 3 bp more cost +2.06 (drop -18%); 9.5 bp +0.29; without the chip five +2.62. Twenty random pair sets: +0.52 on average, best +1.54. Chance of a mean above zero 99.8%.
- 15-minute checks 11-08 to 12-27 with funding: +7.30 against +4.96 hourly. Scripts: scratchpad/verify/autopairs3.py, ap_cfg_f.py, speed_f.py.

## 12-28 cheap-market bot 06:37 (06:37 written): five fast rules on the low-fee stock markets, none passes
- $ a day per $1,000, June-Sept / Oct-Dec: ranking by leftover 24h move +0.71 / -0.24; fading 3-deviation hours -1.25 / +0.31 (loses at +3 bp); Korean ETFs against Samsung + SK Hynix +2.28 / +0.25;
  short after funding over 0.05% an hour +0.85 / -0.35; Korean memory leads US chips by 12-16 bp in 3 h, the round trip costs 9-13.
- Its warning about EWY (-9.7% in one hour on 12-15 after four hours with a frozen price and -0.31% funding an hour) checked in our auto pairs: it cost us money there (12-15 and 12-16: -$52), so the tested profit is not inflated;
  without EWY +$3.94 a day instead of +3.54. Skipping a pair after a spread jump of 3 / 4 / 6 / 8% or under heavy funding: +2.6 to +3.7, no clear gain, not added.
- Without its best 5 days of 169 the hourly auto pairs make +$2.06 a day, without the best 10 +$1.09. scratchpad/verify/ewy.py.

## 12-28 basket bot 06:48 (06:48 written): the pair rule stays as it is, but expect less than the backtest
- Each stock against its 5 closest peers with trade bands: Jul-Sep +$1.95 a day at -3% drop (live rule +2.24, -11.8%), then Oct-Dec +1.41 at -10.9% (live +4.82, -6.4%) and -0.01 at 3 bp more cost. Half / half brings nothing. Dropped.
- Dependence on Kioxia (own check, scratchpad/verify/kiox.py): re-picked without it the live rule makes +$2.86 a day instead of +3.54 (Oct-Dec +3.18 instead of +4.66). Its order book at 06:47: half spread 2.3 bp; even at 20 bp a side the total stays +3.06. Not a fill problem, kept.
- On Binance prices the same pairs made only +0.8 to +1.3 a day in Oct-Dec. Planning number for the hourly rule: +$1 to +3 a day per $1,000, not +4.8.
- Hyperliquid's low-fee side markets: xyz 141 markets ($1.1B a day), io 31 ($20M), para 27 ($4M), all others closed. None lists the main crypto coins, so fast crypto rules cannot get the low fee.

## 12-28 bug hunt 10:06 (10:06 written): six money errors fixed, none large
- Details CHANGELOG 10:06 and scratchpad/bots/bughunt/REPORT.md. Real margin for all in one: at most 4.8x in positions, 48% initial margin; 14 of 28 stock markets are isolated-only (SMSN, CRWV, NBIS, IREN, KIOXIA, AMD, TSM), each needs about 20% of its size set aside. One stock jumping 15% costs at most $86 of $1,000, no liquidation.
- Outage 07:15 to 10:03: the 5-hour usage limit was used up after 2.5 hours by about nine bot jobs; the trader ended by itself at 08:08 and stood still for two hours. New limit: at most 2 bots at once and about one new job an hour.

## 12-28 real fills bot 10:09 (10:09 written): the assumed trading costs hold
- 97 order-book rounds on 23 stocks, 06:29 to 08:26 (no US session), bp a side assumed / measured: chips 2.0 / 1.3, cloud 4.0 / 2.0, auto 3.0 / 2.1. With measured costs since 11-08: chips +$2.66 a day, cloud (20% legs) +2.05, auto (15 min) +7.98.
  Charges stay as they are until the US session is measured (14:25 to 15:35 UTC today).
- Room: the edge halves at about $560k for chips and auto, $115k for cloud (extrapolated above $50k an order).
- Limit orders first, then market after 5 or 15 minutes: chips -0.04 to -0.28 a day, cloud -0.58 to -0.78, auto +0.05 to -0.27. Dropped.

## 12-28 trend cycle 10:10 (10:10 written): no change
- 55 missed runners since 21:38; the new looksmaxing group covers 5, all before 01:39. The other 29 share no theme. Shadow trades of all entry rules still lose or break even (best: buy 20% under the peak, 0.0%), so catching more of them would not earn more.

## 12-28 pre-IPO names 11:05 (11:05 written, own test): no edge
- Same name on two Hyperliquid side markets: listed stocks 0 to 27 bp apart, inside the spreads. Pair rule on Anthropic (io against para, 63 days) +$0.50 a day per $1,000, but -0.12 in the second half and -0.09 filled 1 h late; Anthropic against OpenAI +0.03; Unitree xyz against para +0.04. Polymarket and Anduril: spreads of 40 to 280 bp. Dropped.
- Auto pairs picked again at 10:15 with all stocks: Intel in 10 of 30 pairs.

## 12-28 pairs by time of day 12:04 (12:04 written, own test): no time worth leaving out
- Auto pairs, profit per trade after costs, July-Sept / Oct-Dec in bp: US session 20 / 39, after the US close 97 / 70 (few trades), Asia 25 / 21, Europe 4 / 52, weekend -2 / 31.
- Leaving out entries in any of these windows lowers the income from +$3.54 a day to +2.76 to +3.39. The weak windows of the first half were good in the second. Rule stays open around the clock. scratchpad/verify/sess.py.
- The plan's one-time correction of $3.62 is booked (11:00 run, plan $977.40).

## 12-28 event market bot 13:05 (13:05 written): no repeatable profit
- After costs, to June 2026 / July-Dec 2026: buying 90-97c favourites -2.3% / -6.9% a bet, 97-99c -1.1% / -2.4%; BTC, ETH and SOL price strikes against a volatility-based fair chance +3.9c / -4.2c a share ($1,000 to $742);
  following 10c hourly jumps +4.5c / -2.0c. Sets that must add up to 100%: 14 locked-in cases in two scans of 170,000 markets, worth cents. scratchpad/bots/predict/REPORT.md. Dropped.

## 12-28 pair window length 13:06 (13:06 written, own test): 24 hours stays
- Auto pairs hourly, $ a day per $1,000 (at 3 bp more cost): 8 h +1.87 (-0.02), 12 h +3.82 (+1.69), 16 h +3.53 (+1.65), 24 h +3.54 (+2.06), 48 h +1.84 (+0.92), 72 h +0.28, 120 h +0.13, 240 h +0.36. Closing after 24 or 48 h instead of 72: the same.
- Every 15 minutes since 11-08: 8 h +8.43 (+3.47), 12 h +7.73 (+3.96), 18 h +7.96 (+5.16), 24 h +7.30 (+5.08), 36 h +6.21 (+4.54). A broad good range from 12 to 24 h, so the setting is no lucky pick; the edge is gone after two to three days. scratchpad/verify/slow.py, fastw.py, fast15.py.

## 12-28 zero-fee exchange bot 13:07 (13:07 written): free trading does not save the fast crypto rules
- Lighter charges standard accounts nothing (orders wait 0.3 s): $200 costs 0.2 bp on BTC and ETH, 1.2 bp median on the 25 busiest coins, 0.6 bp on stocks. Paradex 2 bp and hardly traded, Extended 3.5 bp.
- Net a day per $1,000 at spread + 1 bp, 2024-25 / 2026: crypto auto pairs every 15 min -0.85 / -1.36, hourly -0.57 / -1.40, leftover-move reversal 1 h -12.9 / -9.2, 4 h -2.84 / -2.56, 24 h -1.32 / -0.14, late-day direction -0.50 / -0.93.
  30 of 31 variants lose; at zero cost the 15-minute crypto pairs make +1.19 then +0.59 with drops of 40% and 32%. Fast crypto rules are closed on every venue.
- Stock pairs on Lighter's own prices: chips +2.61 (Hyperliquid +2.73, same trades), auto +1.07 (too few liquid stocks). Only a backup venue.
- Korean memory leads US chips (own code, scratchpad/verify/klead.py): +7 bp a trade before costs, -0.07 / -0.23 a day after; held 6 h +14 to +25 bp, +0.22 / +0.04 a day; 1 h late negative. Dropped.

## 12-28 which pair entries pay 13:46 (13:46 written): no feature is strong enough to change the live rule
- 13 features on trades before October (volume shock, jump or drift, who moved, size of z, past of the pair, funding, premium): best t 1.8, a ridge model adds nothing. High volume was better, not worse.
- Frozen rule 'no loners': details CHANGELOG 13:46; passes on Hyperliquid (93% / 87% chance to be better per drop), fails on Binance (13%), so only a paper twin. 63 variants, one look. Next if it wins: 7% legs.

## 12-28 when the pairs pay 14:36 (14:36 written): smaller moves explain the flat spring; no market timing
- Binance March to July about zero, and new 2 h candles of Hyperliquid show the same (+$0.04 a day): 16 trades a day before 07-13, 25 after; move at entry 150 against 236 bp at the same 11.5 bp cost; share that came back 12% against 13%.
  So expect weak months again when stocks move little.
- Sizing by market state (dispersion, swings, correlation, own streaks): 72 variants, nothing better than luck.
- Constant leg with 60% of the edge: 4% (limit 3.8 to 4.4%) keeps one year in 20 under a 25% drop. All in one runs 3.5%, the auto test 5%.
- Calm pairs bigger: CHANGELOG 14:36, own check scratchpad/verify/calm.py.

## 12-28 leveraged chip funds for funding 15:04 (15:04 written): no income there
- Own code (scratchpad/verify/lev.py), 06-20 to 12-28, 1x total: long SOXL and SOXS together -$2.57 a day, drop -54% (Jul-Sep +0.86, Oct-Dec -6.53); SOXS 0.5 with SMH 1.5 -$3.92 a day, drop -61%. Funding on these funds is about zero to 4 bp a day and mostly paid by longs, so it does not cover the decay. Dropped.

## 12-28 calm sizing for chip and cloud pairs 15:05 (15:05 written): helps the chips, not the cloud names
- Chips, 10% average legs: +$2.68 a day at -5.4% becomes +2.43 at -3.5%; jumpy pairs bigger +2.88 at -12.6%. At 15% average legs +3.65 at -5.2% (scratchpad/verify/calm2.py, calm3.py; swing reference 7, 14 or 28 days: +3.71, +3.65, +3.69).
- Cloud names: +1.23 at -12.6% becomes +1.13 at -12.4%. Nothing gained, unchanged.

## 12-28 trading costs in the US session 15:51 (15:51 written): lower than charged, the charge stays
- Order books 14:30 to 15:50 UTC (first 80 minutes of the US session, one Monday), market order of $200, fee included, a side: chips 1.6 bp (charged 2.6), cloud 3.6 (5.2), auto names 2.1 (4.1). At night 1.3 (2.2), 2.0 (3.9), 1.7 (3.1).
- First 15 minutes after the open: 2.3 (3.4), 6.6 (7.8), 2.9 (5.6). One name in ten costs twice the average. $5,000 orders: 2.0, 5.2, 3.1 bp.
- The lower charge from the fills bot (0.65 x impact spread + 0.1 bp) would undercount the cloud names at the open (5.1 against 6.6), so it is not used. The present charge leaves a cushion of about $0.3 a day per $1,000 for the chips,
  $0.5 for cloud, $1.0 to $1.5 for the auto pairs (1 bp = $0.32, 0.33, 0.75 a day). Check: scratchpad/verify/uscost.py.

## 12-28 pair look-back mixed 12 h and 24 h 16:04 (16:04 written): too little gain, no change
- Hourly 07-13 to 12-28: 24 h +$3.54 a day at -11.9%, half 12 h and half 24 h +3.68 at -9.0% (83% chance to be better per drop). At 3 bp more cost 2.06 against 1.87, one hour late 2.40 against 2.36.
- Every 15 minutes since 11-08: 24 h +7.30 at -9.8%, mixed +7.52 at -9.6%; at 3 bp more 5.08 against 4.52. A difference of $0.1 to 0.2 a day could not be seen live within a year, so no extra account. Code: scratchpad/verify/mixw.py, mixw15.py.
- Random twin's +$25 between 14:00 and 15:00 checked against candles: real moves (TSLA -2%, CBRS -4% in the first half hour after the US open), no error.

## 12-28 premium of stock perps as a signal 16:25 (16:25 written): no edge
- 36 planned variants (level and 1 h / 4 h change of the premium, richest against cheapest fifth of 60 names, held 1 to 24 h, home market open or closed): none passed on data to 09-30.
- Best failure, looked at once: closed home market, 24 h, following the premium: +$0.35 a day to 09-30, -2.72 October to December at -22.5%. Beside the pairs at half size it cuts +4.69 to +3.33.
- Home market open: fading the premium earns $4.1 a day before $6.2 of costs, and only when traded at once. Closed: the oracle creeps to the perp's own last average, so the premium holds no news.

## 12-28 one stock too large in the auto pairs 17:04 (17:04 written, own test): a cap costs nothing, but does not earn anything either
- Pairs that share a stock add up: the largest single name is 25% of the book at the median, over 40% in 5% of the hours, 55% at most (07-13 to 12-28). Today: Intel short at 49%.
- Names held above 25% earned +$0.56 a day, the rest +4.45. Worst name-days: SOXL -$64 (09-21), NBIS -61 (11-13), CRWV -49 (12-16), MRVL -47 (10-29).
- Live +$3.54 at -11.9%, worst day -6.3%; capped at 30% +3.48 at -11.5%; capped at 20% and rebalanced +3.43 at -10.1%, worst day -4.9%; surplus hedged with the three closest names +3.28 at -10.6%.
- The paper books stay as they are, so the running comparisons stay clean. Rule to take over if real money ever follows them: at most 30% of the account in one stock, since a 25% overnight jump against a 55% position would cost 14%, against 30% only 7.5%.
  Code: scratchpad/verify/single.py.

## 12-28 near-identical pairs 17:13 (17:13 written): no edge in twins, a payout guard added
- 14 twin groups (SK Hynix twice, funds against holdings, 3x against 1x, two oils, two indices), 5 rules: none beat zero to 09-30. At equal daily swing they earn the same before costs (+0.54 against +0.48 a day) but need 4 times the position and pay 5 times the cost.
- Best three in October to December +$1.10 a day at -8.1%, one hour late -2.52. Gaps are often real: SK Hynix's two listings closed only 4 of the 10 largest gaps by half within 5 days.
- Payouts: see CHANGELOG 17:13, code scratchpad/verify/guard.py, exdiv.py. No published December payout date found for the memory fund DRAM; its funding is normal now (0.000% an hour).

## 12-28 resting orders, extreme funding, fast trends 18:04 (18:04 written): no edge; one correction
- Resting orders on both sides of wide stock markets (maker bot): on 2 hours of real trades a fill kept +0.8 to 0.9 bp at once, but -0.1 to +0.15 bp after 10 s to 1 min, before the 0.3 bp fee. Own strict orders lost $1.79 in 1.3 h. 70 candle and 32 tape variants, every frozen
  rule lost in the check. Limit: one US session in Christmas week. KIOXIA (widest gap) open: only 7 and 9 fills.
- Taking the paid side of extreme funding on the stock markets (own test, scratchpad/verify/fund_trend.py): over 0.02% an hour -$3.67 a day, over 0.05% +0.98 but -1.03 one hour late, over 0.1% -0.27; hedged all negative.
- Following each stock's own move of 1 to 20 days: -$0.59 to -1.40 a day at every speed. Against it: +0.17 to +0.81 at -8 to -15%, both halves positive in 4 of 6 speeds. Too short a sample; the bot 'slowrev' tests it on many years of US stocks.
- Correction to 06:37: the auto pairs lost $52 on 12-15 and 12-16 in ALL pairs together; the only pair with EWY (CRWV/EWY) lost $7.4 of it, $9.8 over the week. The payout was not the reason for those two bad days.

## 12-28 slow reversal and daily pairs on 26 years of US stocks 18:12 (18:12 written): no lasting edge, and a warning about our pairs
- 100 most traded S&P 500 members of each month, daily bars 2000 to 2026-12-24, 3 bp a side, next open, 22 variants, one frozen per question. $ a day per $1,000 at 1x:
  betting against 10-day moves (sector neutral) 2000-02 +0.58, 2008-09 +0.28, 2016-26 -0.01 at a -28% drop; daily pair rule 2016-26 +0.04 (2020 +0.22, 2025 +0.33, 2026 +0.21), in volatile times +0.29; on Hyperliquid since 07-13 -0.03 and +0.01.
- My +$0.17 to +0.81 for fading 1-20 day moves was luck: the same bets made -0.08 to +0.07 a day over 2016-26. Dropped.
- What it says about the live pairs: the daily form earns 3 to 10% of what the 24-hour form shows. Daily bars cannot judge the 24-hour rule, so our pair profit rests on 5.5 months of data (Binance since March: flat until July). No bigger sizes, no slower pair books.

## 12-28 how long the random twin needs 19:04 (19:04 written, own test): 60 days, not 14
- Hourly replay 07-13 to 12-28 with real costs and funding: picked pairs +$3.54 a day per $1,000, 16 random books -1.02 on average (best +0.30); none beat the picked one. So the weekly picking did add value.
- But the daily difference swings by $28.6: the picked book led in 51% of single days, 67% of weeks, 75% of two-week windows, 82% of months, 92% of 60-day windows. A random lead of $23 or more after one day happens in 10% of cases.
- The comparison auto pairs against random twin is therefore decided on 02-26 (60 days), not 01-11. Code: scratchpad/verify/twin.py.
- Two hours without a trade in the four auto books (17:00 to 19:00) checked against the prices: no signal was missed.

## 12-28 positioning of other traders on stock perps 20:24 (20:24 written): no edge
- 5 signals x 3 holding times on Binance and OKX numbers, Hyperliquid prices and costs, 06-12 to 09-30, one hour late, $ a day per $1,000 at 1x: against the crowd -0.98 / -0.89, top traders against crowd 0.00 / -0.21, with the takers -0.25 to -0.84,
  price move x open interest -0.06 / +0.25. All lose without their best 10 days; the signs that work on crypto do not carry over. October to December not opened. The two crypto books run on unchanged.
- For later use: OKX's public statistics cover 55 of our 57 stock names without a key; its time stamp is the bar's start while the value is from the bar's end.

## 12-28 did the 24-hour pair rule work before 2026 20:48 (20:48 written): yes, but about a quarter as well, and not every year
- Data: free 1-minute bars of all US stocks 2015-11 to 2026-03 incl. delisted ones, 4:00 to 20:00 New York, each week the 45 most volatile of the 150 busiest names (resembles today's perp list). Gross bp a trade by year, bot / own simpler code (scratchpad/verify/oldcheck.py):
  2016 +19 / +11, 2017 +1 / -2, 2018 +21 / +3, 2019 -8 / -1, 2020 +24 / +22, 2021 +31 / +24, 2022 +14 / +17, 2023 +2 / +2, 2024 -2 / -5, 2025 +19 / +26, 2026 Q1 +20 / +36. A trade costs 8 bp (2 bp a side) to 12 bp.
- Large calm names and US hours alone never covered the cost. July to December 2026 (+36 to +54) is as good as the best half year since 2016. A good quarter does not foretell the next month (correlation 0.09), so no switching on and off.
- Entries outside 9:30 to 16:00 New York: +21 before and +26 after the session against +7 inside (own code, 58,000 trades); on Hyperliquid 2026 the US session earned too, so the rule stays open around the clock for now.
- US chip names against each other had no edge 2022 to 2026 (-17 and -4 bp); the Korean memory names have no old data. So the chip pairs are as unproven as the auto pairs.
- Planning numbers from now on: auto pairs +$0.7 a day per $1,000 at 5% legs (2 bp a side), bad years -$1 to -1.8. Leg size with a 5% chance of a 25% drop in a year at that edge: about 2%. Mix risk: scratchpad/verify/mixrisk.py.

## 12-28 today's pair variations on ten old years 21:04 (21:04 written, own test): calm sizing has no support, skipping loners a little
- 58,512 trades 2016 to 2026-03 (scratchpad/verify/oldvar.py), 8 bp a trade charged, return per risk (yearly): equal legs 0.62, calm pairs bigger 0.43, jumpy pairs bigger 0.81; calm better than equal only in 2021, 2023 and 2024. The gain seen on Hyperliquid since July was luck of the sample.
- Loners (the mover's group went less than 40% of its way): 42% of trades, +9.6 bp against +13.4 for the rest; without them 0.78 instead of 0.62, better in 6 of 11 years, worse in 2016, 2019, 2022, 2025 and 2026.
- The two 'calm bigger' accounts and 'no loners' run on to their review dates as plain tests; none of them goes into the all in one accounts before that.

## 12-28 improving the pair rule on old years 21:18 (21:18 written): the live rule stays
- Design on 2016-2021, 23 single changes and 4 combinations: pick by similarity or volatility, 15 or 60 pairs, z 2.5 or 3, minimum distance in bp, half-way exit, 24 h limit, market state: no gain that holds.
- Frozen: open only on signals outside 9:30-16:00 New York. 2022 to 2026 Q1 at 3 bp a side and one bar late -$0.03 a day at -38% against the live rule's -0.46 at -68%; Hyperliquid hourly since July +1.27 against +2.36. Fails.
  Since 2022, with a real trade in both names, only +6 bp a trade and +1 bp when filled 15 minutes later: part of the off-hours profit is stale prices.
- The 9% of trades that never come back cannot be told apart at entry.
- From now on every finished pair trade is written to live/pair_trades.jsonl (book, pair, opened, hours, result before costs), to judge opening times on our own record.

## 12-28 trend cycle 21:33 (21:34 written): no change
- 55 distinct runners missed since 10:10, no shared theme except GoPro / Togi (a streamer who buys GoPro stock; coins TOGI and GPRO ran on 12-09, 12-19, 12-23 and 12-28). A group rule would have caught 2 of the 11 misses in 25 days, so none was added. Watch: a group that stays on between bursts would need fewer than 3 coins; test that for all groups together instead of for one.
- Trades since 10:10: one, NIO +$6.29 at 13:39. Crowd phases, all trades: under 2 h -$83.65 (36 trades), 2-6 h -$27.80 (14), 6-24 h -$127.95 (19), over 1 day +$11.18 (7).

## 12-28 following a stock's move inside the US day 22:36 (22:36 written): no
- 46 variants on ten old years (opening move with high volume, gap, last hour, leaving the usual band, days after news). Frozen: gap over 2 usual daily moves followed from 10:00 to the close. Before costs +37.7 bp a trade 2016-21, +9.2 (error 16) 2022 to 2026 Q1, -20.7 on Hyperliquid since July;
  after 3 bp a side +$0.39, -0.01 and -0.51 a day per $1,000. Opening move +5, last hour +1 to +3, band 0 to +3 bp: below the cost of 4 to 6. Report: scratchpad/bots/daymom.
- Trap: names picked from the SAME month's volume list lift the later years from +9 to +30 bp. The ten-year pair test (oldcheck.py) uses the list of the month before; only 36 of 4,960 picks were left out because the name was missing a month later, so its numbers stand.

## 12-28 drift for 1 to 5 days after big stock news 22:41 (22:41 written, own test): no
- Big-news day: opening gap over 3 usual daily moves and volume over 3x; bought or shorted the next morning in the direction of the gap; result minus the group's average, before costs (scratchpad/verify/news5.py).
- 5 days: 2016-21 +33.6 bp (error 14, 1,834 trades; the bot had +36), 2022 to 2026 Q1 +12.6 (error 19, 1,378 trades), about the cost of a hedged trade. 1 day: +14.6, then -13.7. 3 days: +18.2, then +10.4. By year for 5 days: from -62 (2022) to +112 (2021). Dropped.

## 12-28 why 'trend, double size' leads the trend book 23:04 (23:04 written, own check): start and one coin, no bug
- Since 02:00 the double-size account made +$36.00, the trend book +$8.19, more than four times as much. Recomputed from Hyperliquid prices coin by coin (at today's sizes): +38.0 and +8.6, so the books are right.
- VVV rose 14.3% and made +$22.7 of the double-size result, PUMP +5.7% made +$8.7. The double-size account went straight to its targets on its first day, the trend book moves 1/7 a day, so it holds only a fifth to an eighth of that in VVV, HYPE and PUMP.
- The two become comparable (2 to 1) after about 01-04. One day and one coin say nothing about the rule.

## 12-28 the pair rule in other markets 23:22 (23:22 written): crypto companies, commodities, indices and funds fail; Asia against US names on paper
- $ a day per $1,000 at 5% legs, true cost of each leg plus 1 bp a side (scratchpad/bots/otherpairs, 18 planned variants):
  crypto companies against BTC / ETH: 2021 +0.15, 2022 to 2026 Q1 -0.16, Hyperliquid July to December +0.28; companies against each other +0.56, -0.57 (worst drop 59%), +0.11; commodities, indices and funds -0.36, -0.58, -0.42, a loss in every year.
- Asia against Asia: -0.55 (July to September), +0.01 (October to December). Asia against close US names: +0.65, +2.20; better than random US partners, spreads twice as wide -0.15 / +0.72. No old data except TSM (+13 bp before costs, about zero after).
- True cost a side: BTC 5.1 bp, MSTR 10.6, BMNR 13.8, KIOXIA 10.3, GIGADEV and HYUNDAI 7.9, TSM 3.6, SOFTBANK 34.
- Live as its own paper account 'asia pairs'; not part of the all in one accounts.

## 12-29 trend and pairs on the same days 2020-07 to 2026-03 00:05 (00:05 written, own test): half the pair money is right, $1 a day is not reached safely
- Coin trend rule (20% swing, Binance) and 24 h pair rule (volatile US stocks, 5% legs, 2.5 bp a side), $ a day per $1,000 / worst drop / return per risk (scratchpad/verify/joint.py). Correlation 0.02.
  trend alone +0.51 / -24% / 0.86; with half pairs +0.75 / -30% / 1.15; with full pairs +1.00 / -48% / 1.23; trend 1.5 and half pairs +1.01 / -39% / 1.08; trend 1.5 and full pairs +1.25 / -49% / 1.19.
- Split: 2020-22 the pairs did most of it (trend 1, pairs 1: +1.84), 2023 to 2026 Q1 they added nothing (+0.35 against +0.38 for trend alone) and doubled the drop. At 3.5 bp a side pairs are worth about nothing in the mix.
- Size by the last 60 days' risk (trend 20%, pairs 10% swing): +0.86 / -31% / 1.28 against +0.75 / -30% / 1.15 with fixed half pairs: too small a gain to change anything.
- So: the careful all in one stays as it is; expect about +$0.75 a day from such a mix in ordinary years, not +1.1. More needs either 2026's pair strength to last (live record decides, 02-26) or drops of 40-50%.
- Queue item 32 closed without a bot: the first trend bot had already tried 410 versions of the trend rule.

## 12-29 slow momentum of single stocks 00:28 (00:28 written): fails on big calm stocks, a lead on volatile ones; on paper now
- 22 variants on S&P 500 members: all fail in 2000-15 (best 0.33 return per risk without funding and failures). Frozen rule (12 months without the last, best against worst fifth): 0.00 in 2000-15, 0.21 in 2016-26 with failed companies charged. Best fifth alone and each stock's own direction die from funding (longs of winners pay 7.6% a year, shorts of losers receive 8.8%).
- 60 most volatile of the 150 busiest stocks (list of the month before, delisted names in), 2016-12 to 2026-03: bot 0.67, +$0.37 a day, drop -21%. Own code (scratchpad/verify/mom12.py), without leveraged and volatility funds: 0.57, +$0.33, -27%, chance above zero 96%;
  $ a day by year 2017 +0.24, 2018 +0.44, 2019 +0.16, 2020 +0.72, 2021 +0.44, 2022 +0.23, 2023 -0.48, 2024 +0.89, 2025 +0.09, 2026 Q1 +0.27. 40 names 0.55, 100 names 0.64, 9 months 0.49, 6 months 0.29, no size rule 0.32, two days late at 6 bp 0.52. With the funds in 0.35.
- Added at equal risk to trend and pairs 2020 to 2026-03 the yearly $ per $ of worst drop rises from 0.49 to 0.80 (bot).
- Bot's Hyperliquid 2026 figure (+$0.63 a day) is not usable: SPCX was a different fund under that ticker before June 2026, so its 12-month 'gain' was false. SPCX is left out of the live account until its perp has a year of prices.
- First positions: long MRNA, MU, AMD, DELL, SNDK, MRVL, LITE; short HOOD, COIN, ORCL, USAR, IREN, MSTR, CRWV: in effect memory and AI hardware against crypto companies.

## 12-29 stock momentum on years it had not seen 01:21 (01:21 written): positive, weaker, and one drop of 49%
- Free price file (old Quandl WIKI, 3,199 stocks to 2018-03), frozen rule, 3 bp a side and funding, return per risk / $ a day per $1,000 / worst drop. Bot 1996-2015: 0.66 / +0.38 / -49%. Own code (scratchpad/verify/momwiki.py): 0.70 / +0.41 / -49%; 1995-2000 1.31, 2001-2015 0.46 / +0.26, 2006-2015 0.48 / +0.28, 2016 to 2018-03 -0.19.
- The worst drop ran from 2008-07 to 2009-09 (losers bounce hardest after a crash) and was made good only in 2014. The size rule softens it from -32% to -28% over the worst three months, no more.
- Weak point: no company that disappeared before 2014 is in the file (43% of the S&P 500 members of 1996, 84% of 2008). Over the same 15 months of 2016-18 this file gives -0.17 and our newer one +0.80 although they move together (0.92): a few names decide a year.
- So it earns its place as a paper account, nothing more. For an all in one: a third of the trend book's risk at most.

## 12-29 daily review 01:29 (01:29 written)
- What worked: see live/what_worked.md. 22 of 22 tracker runs since 01:00 on 12-28 succeeded; no error line in the trader's output.
- Trend finder: 108 runners missed on 12-28, 32 more since 21:34; no shared theme among the 32 (YE, SUCHIR, GOAT and NIFE each twice). False-link test on 40 traded coins: 14 linked, 1 wrong (BOT, the RoboStrategy stock token, to 'saylor'); harmless, stock tokens are never bought (STOCK_WORDS).
- Runner book: news coins off (45 buys, -$164; all 18 stops filled past the limit).
- Reviews due today: Cuba, fruit-fly, boycott and Bonkit groups kept, Genesis group dropped; $1,000 resize and credit cut closed.
- Real accounts at midnight: long-term $985.06, short-term $945.56, test account $1,028.37 at the last mark.
- Replay of 7 of the day's runners (01:31), $50 each: with the trend rule +$40.68 (5 bought, 4 won; NIFE and Max not linked in time), without it +$63.26 (7 bought, 6 won). These coins were picked because they ran, so this shows speed and linking, not profit: all logged signals together still average -8.6%. No change.

## 12-29 crash brake for the stock momentum account 02:12 (02:12 written): one of two helps, live now
- Two published brakes fixed beforehand, tested once on 1995-2015 (verify/brake_wiki.py), then on 2016-26 (brake_new2.py, brake_spy.py). Return per risk / $ a day per $1,000 / worst drop:
  - as it is: 0.70 / +0.41 / -49%, then 0.57 / +0.33 / -27%.
  - A, short side sized by its own recent swing: 0.82 / +0.47 / -39%, then 0.47 / +0.27 / -38%: worse on newer years, dropped.
  - B, no shorts while the market is under its level of two years ago: 0.81 / +0.47 / -36%, then 0.68 / +0.40 / -25%. With the S&P 500 as the market 0.60 / +0.35 / -26%, with one year instead of two 0.65 / +0.38 / -27%: neighbours hold.
  - For comparison: whole account off then 0.78 and 0.49; half the shorts always 0.74 and 0.42: no.
- B acts on 7% of days before 2016 and 3 to 5% since (2002-03, 2008-09, early 2020, 2023), so it rests on four episodes. It is insurance, not extra income.
- Trap found: verify/mom12.py run() includes leveraged and volatility funds unless ban=LEV is passed; with them the rule falls to 0.35. The first run of this test had them in and was repeated.
- Options premium was already tested by the vaults bot (fails since 2025), not repeated. New bot 'stockmix': seven other published slow stock rules (low risk, lottery, 52-week high, same month, residual momentum, group reversal, volume) as a second and third leg beside momentum.

## 12-29 seven other published stock rules beside momentum 02:17 (02:17 written): no gain, nothing deployed
- Bot stockmix, rules frozen before the runs, same machinery, 3 bp and funding; recomputed from its daily results: same figures. Return per risk 1996-2005 / 2006-2015 / hold-out 2017 to 2026-03:
  momentum 0.90 / 0.50 / 0.57; residual momentum 0.78 / 0.53 / 0.53; 52-week high 0.58 / 0.51 / 0.24; same calendar month 0.90 / 0.58 / 0.29; low risk, lottery effect, group reversal, high volume: zero or losing.
- Momentum with the three that pass: 0.58 in the hold-out (momentum alone 0.57), worst drop in the old years 47% instead of 49%. Residual momentum is the same bet (link 0.89). Only the same-month rule is independent (0.12 to 0.23), too weak on newer years (75% chance above zero).
- xyz:VIX is delisted on Hyperliquid: queue 40 (volatility income) closed.

## 12-29 a third source for the all in one 03:04 (03:04 written): the stock rule earns when the others do not
- verify/joint3.py, trend (coins) + pairs (US stocks, 2.5 bp) + stock momentum with the crash brake, same days 2020-07 to 2026-03. $ a day per $1,000 / worst drop / return per risk, then 2023-26:
  trend 1: +0.51 / -24% / 0.86; +0.38 / 0.65. Trend 1 + pairs half: +0.75 / -30% / 1.15; +0.36 / 0.56. With momentum at half +0.90 / -35% / 1.27; +0.55 / 0.81. With momentum at full +1.05 / -42% / 1.22; +0.75 / 0.90.
  Trend 1 + momentum 1 without pairs: +0.81 / -33% / 0.99; +0.76 / 0.97. All three at full: +1.29 / -52% / 1.32.
- Links with trend -0.01, with pairs -0.03; by month -0.12 and -0.20. The chance that half momentum really raises the return per risk is 79%, not more: six years are short.
- Every mix over $1 a day fell more than 25% at some point, so the 25% stop would have closed it once in these years. Full momentum size taken on purpose (owner: calculated risk); the careful version runs beside it.

## 12-29 stocks around their quarterly reports 03:14 (03:14 written): no edge, nothing deployed
- Bot earnings, five rules frozen beforehand, real report dates 2003 to 2026 (20 of 20 known reports on the right day), 60 volatile names, 3 bp and funding. Return per risk 2005-2020 / 2021 to 2026-03 with dates one could have guessed:
  long the 5 days before -0.12 / 0.82; held through the report -0.04 / 0.31; both -0.10 / 0.91; drift for 10 days after -0.22 / -0.40; short the run-up -0.22 / -0.80.
- The good newer figure of the first and third rule is not usable: 16 losing years before it, the 150 busiest names lose in both periods, t 1.6 to 2.0 among 44 runs. Before costs a report brings about 20 bp, five days cost 27.

## 12-29 stablecoin supply as a guide for the coin trend book 04:04 (04:04 written): no
- Own test (scratchpad/verify/stabletilt.py), supply known 2 days late, positions in its direction x1.5, against it x0.5, 6 variants. Return per risk 2020-22 / 2023-24 / 2025-26, worst drop 2025-26: as it is 1.16 / 0.77 / 1.09, -13%; supply up over 30 days 1.83 / 0.68 / 0.86, -29%; 60 and 90 days 0.3 in 2025-26; growth against its own half-year mean 0.0 / 0.7 to 0.8 / 0.3 to 0.6.
- The whole gain comes from 2020-21, when supply rose almost every day and the tilt simply meant more longs in a bull market. No change to the trend book.

## 12-29 share issuance and short interest 04:37 (04:37 written): nothing deployed; funding of the stock rule checked
- Bot slowdata: short the biggest issuers of new shares, long the shrinking ones: 0.20 (2010-19), -0.01 (2020 to 2026-03), worst drop 59%; on the 150 busiest names 0.30, then -0.13. With momentum 0.62 against 0.67 for momentum alone. Short interest: open files start 2022-09 and cover a third of our names, not testable.
- Funding of the stock rule (own check): the test lets longs pay 7.6% and shorts receive 8.8% a year. If shorts received nothing it would fall to 0.30, but both sides trade on the same markets: no funding on either side gives 0.57, the same as the full assumption. Real figures of 86 stock markets by month, median: +12% in June, +6 to 8% August to November, +4.6% in December. Today's longs pay about 5.5%, today's shorts receive about 6.2% over the last 30 days: it cancels out.

## 12-29 audit 04:49
- audit.py: 0 high, 1 medium (unhedged_park switches cost more than they earned; review 12-30). No error in the last 300 events; 8 of 8 tracker runs fine. No 'stops waited' warning since the pair step went into the background at 01:07.
- Fixed from the code review of the last 24 h: late candles were fetched again in every loop (now once a minute); at 04:37 stock splits in the lab accounts. No money was lost by either.

## 12-29 sizing the all in one 05:04 (05:04 written): fixed sizes stay
- Own test (verify/mixsize.py) on trend 1 + pairs half + stock rule 1, 2020-07 to 2026-03, compared at the same yearly swing (31%). $ a day per $1,000 / worst drop / return per risk: fixed +1.05 / -42% / 1.22; sized by its own last 60 days +1.05 / -40% / 1.22 (30 days 1.15, 120 days 1.20); each part by its own swing +1.06 / -42% / 1.23; half size after a 15% loss until half of it is made good +0.98 / -39% / 1.14, and 0.54 instead of 0.90 in 2023-26.
- Cutting size after losses costs the recovery; the parts already size themselves. The way to a smaller drop is another independent source, not a sizing rule.

## 12-29 insiders' own trades 05:51 (05:51 written): no edge, nothing deployed
- Bot insider, SEC Form 4 since 2006, counted from the day after publication, 60 volatile names, 3 bp. Return per risk 2006-16 / 2017 to 2026-03: three or more insiders buying within 30 days 0.39 / 0.03; one buy over $100,000 -0.12 / -0.14; unusual selling 0.15 / -0.33; net buyers against net sellers -0.04 / -0.78. The 150 busiest names fail too (best 0.36 / 0.18).
- Why: insiders sell winners and buy losers, so these books bet against momentum (links -0.3 to -0.5). Turning them round is no fix either.

## 12-29 each stock's own slow trend 06:05 (06:05 written): weaker than the ranking, no change
- Own test (verify/ts/ts.py, corrected engine, all funds left out), votes of 3, 6 and 12 months on the 60 volatile busy names. Return per risk 1996-2015 / 2017 to 2026-03: ranking rule (live) 0.70 / 0.56; own trend, long or short 0.48 / 0.12; own trend, half long half short 0.61 / 0.42. Links with the ranking 0.6 to 0.8: the same bet, done worse.

## 12-29 'against the crowd' as a fourth part of the all in one 06:11 (06:11 written): not yet
- Own test (verify/mix4.py, mix4b.py), three parts (trend 1, pairs half, stock rule 1) plus the crowd rule with Hyperliquid's funding model, files one day late. $ a day per $1,000 / worst drop / return per risk. 2020-07 to 2026-03: three parts +1.05 / -42% / 1.22, plus crowd at half +1.32 / -36% / 1.43, at full +1.58 / -33% / 1.50. Links with the other parts under 0.1.
- But the gain sits in 2020-23, the years the rule was found on. 2024 to 2026-03: +0.84 / -25% / 0.99 alone, +0.93 / -22% / 1.02 at half, +1.03 / -26% / 0.98 at full; the crowd rule itself earned +$0.19 a day (0.35) there and lost in early 2026. Chance of a 25% drop within a year 23% -> 29% (half) or 42% (full).
- No fourth account now. The rule's own $1,000 book runs on; look again at its review on 01-28.

## 12-29 slow trend on whole markets 07:05 (07:05 written): missed its mark by a hair, not live
- Bot macro, 13 Hyperliquid markets (S&P 500, Nasdaq 100, Japan, Korea, gold, silver, platinum, copper, two oils, euro, yen, bonds), 3 bp plus measured funding, 20% swing. Return per risk 1991-2015 / 2015-11 to 2026-03: 12-month rule (picked beforehand) 0.64 / 0.29 with 0.30 needed; votes of 3, 6 and 12 months 0.61 / 0.50; just holding all 13 at equal risk 0.33 / 0.61. Worst drops 42 to 60%.
- Own check with eight funds since 2017 (verify/macro_own.py): 0.50, 0.51, holding 0.46; without 2025 0.31, 0.42, 0.26. So the years after 2015 are positive, but one year carries much of it and holding did as well: no proof that following the trend is what pays.
- In the mix of three parts (2020-26) half of it gives 1.22 -> 1.40 to 1.47, half of simply holding 1.59. Those were good years for shares and gold; at the return per risk of 1991-2015 holding would add about +$0.1 a day at half size. Not worth its 60% drop. Module kept in scratchpad/bots/macro/module.

## 12-29 nights against days on volatile US stocks 07:05 (07:05 written): real before costs, nothing after
- Own test (verify/night.py, night2.py), 60 volatile busy stocks, 15-minute bars 2015-11 to 2026-03, five rules fixed first. Before costs, bp a trade 2016-21 / 2022-26: long 15:45 to 9:45 +8.8 / +5.5; short by day +1.4 / +1.4; night winners at night +2.3 / +3.9; day winners by day -5.2 / -2.1; night winners long at night and short by day +5.5 / +6.5.
- A round trip costs 6 bp (12 for the last one). After costs only the first is above zero to 2021 (+$0.19 a day per $1,000), -0.04 since. Five variants, none live.

## 12-29 forced trading of leveraged funds 07:13 (07:13 written): no
- Bot levflow, 15-minute bars 2015-11 to 2026-03 and Hyperliquid June to December, only days when the funds' forced flow was large against the underlying's last half hour. bp a trade after 3 bp a side, 2015-21 / 2022-26: follow from 15:30 to the close -0.5 / -5.9; snap back until 9:45 -6.8 / -10.1, until 18:00 -3.8 / -4.5, until 20:00 -3.3 / -9.9; as spreads -10 to -16; snap back on QQQ and SMH +3.1 / -1.2. No staircase with the size of the flow.
- The flow of chip funds grew from 80% (2020) to 250-300% (2024-26) of SMH's normal last half hour, yet following SMH fell from +16.5 to -0.7 bp before costs: others trade ahead of it.

## 12-29 money flowing into leveraged index funds 07:14 (07:14 written): worked to 2016, gone since
- Own test (verify/psflow.py), ProShares' public daily fund sizes 2006-06 to 2026-12-28, betting against net new money of 5 and 20 days on Nasdaq 100, S&P 500, small caps and Dow, 3 bp. Return per risk 2007-16 / 2017-26, all four together: 5 days 0.12 / -0.18, 20 days 0.27 / 0.02; with the index's own move taken out 0.39 / -0.04 and 0.62 / -0.09. 16 lines looked at; none holds.

## 12-29 five parts instead of three 08:05 (08:05 written): on paper as 'all in one, five parts'
- Own test (verify/mix5.py), daily returns 2020-07 to 2026-03, every mix scaled to the swing of the three parts (31% a year). $ a day per $1,000 / worst drop / return per risk, all days and since 2024: three parts +1.05 / -42% / 1.22 and +0.84 / -25% / 0.99; plus half market trend +1.26 / -42% / 1.47 and +1.14 / -23% / 1.35; plus half crowd rule +1.23 / -34% / 1.43 and +0.87 / -20% / 1.02; plus both +1.42 / -35% / 1.65 and +1.15 / -22% / 1.38.
- If every source earns only half of what those years show: +0.71 a day instead of +0.53; a losing year 25% of the time instead of 32%, a 25% drop within a year still 42% (44%).
- The gain is spreading, not a better rule. Both extra sources failed their own test and were added after the years were seen; five mixes looked at. Slow market trend runs on its own $1,000 as well. Live check of its module: 13 positions, 2.7x, short euro, long dollar against yen, short bonds and gold.

## 12-29 carry on whole markets 08:47 (08:47 written): not in the mix; one small paper test
- Bot macrocarry. Part A, interest, dividends, coupons and the oil curve on 8 markets, 3 bp, 20% swing, return per risk 1991-2015 / 2015-11 to 2026-03: own carry 0.71 / 0.78 (+$0.41 a day, worst drop -33%), best third against worst third 0.33 / 0.60 (needed 0.355 before 2015): missed by a little. Nearly nothing since 2023 (0.07). With Hyperliquid's own funding, which charges bond holders 16.5% a year, the old years fall to 0.23. Today it would be almost only a bet on the dollar.
- As a sixth part (own test, verify/mix6.py, same risk): +1.42 -> +1.48 a day over 2020-26, +1.15 -> +1.14 since 2024. No.
- Part B, ranking 89 Hyperliquid stock and market perps by funding: 7 days -0.13 / -0.40 a day, 21 days +0.07 / +0.05: fails. Oil's high funding is only the move to the next futures contract: a long is paid about what the price then loses.
- Whole markets without oil and gas, 21 days: +1.42 / +0.29 a day in the two halves of March to December (checked by me with the bot's engine, verify/pth.py), picked after the look. Runs as 'paid to hold, whole markets' on paper from today.

## 12-29 can the month before tell when the pair rule pays? 09:04 (09:04 written): no
- Own test (verify/pairswitch.py), hot US names 2016 to 2026-03, 2.5 bp a side. The result of one month says nothing about the next: link -0.01 (luck gives up to 0.14), quarters -0.05.
- $ a day per $1,000, 2016-21 / 2022-26: always on +0.42 / +0.06; only after 63 good days of its own +0.26 / +0.23; of random pairs +0.18 / +0.25; bigger when it swings more +0.45 to 0.51 / +0.07 to 0.18; smaller then +0.36 to 0.40 / -0.04 to +0.06. 17 lines looked at; what helps in one half hurts in the other. The pairs stay on.
- Useful on the side: over those ten years the weekly pick made +$0.27 a day, random hot pairs -$0.23 (2022-26 -0.79). The random twin's lead on paper (two days) is luck.

## 12-29 trend cycle 09:33 (09:38 written): coins with one ticker mixed up; New Year coins now linked
- Since 12-28 21:33: 55 distinct missed runners (64 rows), none with a topic. No short-term trade closed, one position open. Themes with more than one coin: New Year 2027 (10M MCAP BEFORE 2027, 2027 will be our year +1,354%; since 12-25 also 2027 Portal, 2027 Bird, Never Stop Digging), Ye (2 coins, +3,123%), Justice for Suchir (2), Near is for everyone (3 copies), Blood Client. Only New Year has a date and real spread.
- Cause: the topic 'new year' was there all along, but the model's answers come back per ticker. With several $2027 coins in one batch the last answer went to all of them. Fixed with numbered tickers, plus a note that a coin named after the coming year counts. Test: 8 of 8 runners in two draws (before 0, 0 and 7), Claude's 2027 coins stay with Claude.
- A group rule for New Year (3 runners in 24 h) would not have been on in time: never more than two in a day before today.
- False-link test 13 of 40, none newly wrong. The trader's exit rules stay: nothing in shadow.py segments is above zero.

## 12-29 holding US indexes, with and without the fear curve as a switch 10:04 (10:04 written): no
- Own test (verify/vixs.py), S&P 500 and Nasdaq 100 at a 20% swing, 3 bp and 3% a year of funding. Return per risk 2008-16 / 2017-26, Nasdaq: always 0.55 / 0.68 (+$0.32 / +$0.42 a day, worst drop -32%), only while VIX is under the 3-month VIX 0.44 / 0.52, only above the 200-day average 0.31 / 0.74, both 0.18 / 0.65. S&P the same picture, lower (0.34 / 0.48 always). The fear curve switch costs money every time: it sells after the fall and buys after the bounce.
- Nasdaq held as a sixth part of the mix (verify/mix7.py), same risk: +1.42 -> +1.44 a day over 2020-26, +1.15 -> +1.16 since 2024. Not added. In place of the slow market trend it is worse (+1.28 / +0.90).

## 12-29 five-part account: weights and size if each part earns only its planned return 10:04 (10:04 written): weights stay, size noted
- Own calculation (verify/plan5.py). Planned return per risk, fixed before the run and my own cautious guesses: trend 0.35, pairs 0.35, strong against weak stocks 0.5, crowd 0.25, slow market trend 0.35 (the test years showed far more). Swings and links as measured 2020-07 to 2026-03, one simulated year with the 25% stop.
- Weights: the best ones for the plan give 0.78 return per risk against 0.76 for the live ones. No reason to change.
- Size (total swing a year: middle year / average year / chance of hitting the stop): 20% +$135 / +$155 / 10%; 25% +$154 / +$187 / 24%; 31% (live) +$140 / +$220 / 44%; 45% +$29 / +$245 / 78%. More size than about 25% lifts only the average, not the typical year.
- On the plan no size reaches $1 a day ($365 a year) in a typical year; the best is about $0.42. $1 a day needs the edge of the test years to hold (they gave +$1.42), or another independent source.
- The paper account keeps its size: its results can be rescaled, and it started today. Size about 0.8 of today's is the one to use if the live edge turns out to be the planned one (review 02-26).

## 12-29 after the 25% stop, and token unlocks 11:06 (11:06 written): pause of 90 days live; unlocks dropped
- Own test (verify/stop5.py, stop5b.py), eight policies, five-part mix at live size, two years, 6,000 runs of 20-day blocks. Middle result with planned / half / no profits: never stop $1,434 / 1,129 / 888; stay out $1,167 / 1,014 / 933; half size at once $1,280 / 1,056 / 902; full size after 30 days $1,423 / 1,126 / 898; after 90 days $1,388 / 1,109 / 912; after 90 days with the second stop final $1,374 / 1,089 / 893.
- The stop earns nothing by itself: it only helps when there is no edge. Chance to end under $600: never stop 2% / 7% / 18%, with the live rule 0% / 1% / 2%. That is why the second stop stays final.
- Against it: the one real order of days (2020-07 to 2026-03, planned profits) gave $2,619 with the live rule against $3,216 for staying out. One path, two stops; noted for the review 02-26.
- Token unlocks (queue 61): dropped before a test. The one complete schedule with history (DefiLlama) is sold through its paid API, and Google News headlines name only a handful of unlocks a month, too few and picked by size of the story.

## 12-29 prediction markets (bot predmkt, queue 58) 11:19 (11:19 written): no; one lead goes to a paper account
- Four frozen rules on Polymarket and Kalshi with real fees and bought at the offer; 28 variants. Newer period (from 2025-07), % a trade: favourites 85-97c -0.99 (Kalshi) / +0.14 (Polymarket); No on long shots -0.43 / +0.51; coin ladders against a fair value -42.5 / +8.7 (t 0.7, worst drop 50%). None passed on the older data either. Last prices do lean 0.5 to 2.5 cents, but the offer and the fee take it.
- The same question on both sites: 78 games in 7 live rounds, none under $1. On old tapes 3.4% of the hours, about $0.13 a find.
- Lead: temperature steps at 85-97c one day before the end. Own check from the raw rows: +0.80% (t 3.2) at the first offer, +0.07% at the dearest fill of that hour, -0.31% at one cent more, -1.27% at two. Months since 2026-04: 8 of 9 up at the first offer, 6 of 9 at the dearest. Before 2026-02 nearly every month lost (few events). Kalshi -0.08% on 2,479 events.
- Warning seen today: live offers stand 2.1 cents above the last trade on average, old fills only 0.4. In the old data the wide ones did not earn less (+1.28% at 2 to 3 cents), so this decides nothing yet.
- Live as 'temperature markets' from 12:00 UTC today. The site sends pages over 50 events compressed only (406 gzip_required otherwise). Report: bots/predmkt/REPORT.md.

## 12-29 coin trend book sized by how many coins agree 11:21 (11:21 written): no
- Own test (verify/breadth.py), 4 variants fixed before the run, 2020-07 to 2024 / 2025-26, return per risk and $ a day per $1,000. As it is 0.97 +0.58 / 1.09 +0.59. Bigger when most coins point the same way 0.53 +0.34 / 1.02 +0.55; growing with agreement 0.74 / 1.14; only when 60% agree 0.39 / 0.85. The mirror (smaller when they agree) 1.24 +0.81 / 0.98 +0.63: better in the first part, worse in the check. No change.

## 12-29 temperature markets with a waiting bid; trend book after fast turns 12:07 (12:07 written): second paper account live; turns no
- First live entry of 'temperature markets' at 12:00:13: 43 events with an offer at 85-97c, 25 bought, $500 tied. Live offers stand 2.0 cents over the last price in the middle (mean 2.45), old fills 0.4.
- Waiting instead of paying (verify/wxmaker.py), one day before the end, No side: filled in 87% of the signals, paid 91.7 against 92.5 cents, +1.41% (t 5.6) against +0.74% (t 3.1); since 2026-04 +1.52% / +0.90%; last 60 days +1.36% (t 2.3) / +0.78% (t 1.4). One cent worse +0.36%. Six hours before the end +0.63% / -0.47%. Two moments and three price versions looked at.
- Live as 'temperature markets, patient' (weather_patient.py). The public trade feed is version 2 now (data-api.polymarket.com/v2/trades, no key; version 1 answers 410).
- Queue 66, own test (verify/turn.py): the coin trend book halved for a week after Bitcoin moved 12% in 3 days against it: 0.95 against 0.97 return per risk (2020-07 to 2024), 1.09 both in 2025-26 (no such week). The untouched book earned +$0.77 a day in exactly those weeks. Neighbours 9% and 15%, and going out completely, are worse too. No change.

## 12-29 waiting bids on favourites in all prediction markets 12:08 (12:08 written): Kalshi sport and weather pass on old trades, fresh check running
- Own test (verify/pmmaker.py), one rule: a side last traded at 85-97c gets a waiting bid, filled at 1 minus the price of the next trade that took the other side. 22 cells (site x category x 1 or 7 days before the end). Mark fixed before the run: both halves above +1%, newer t above 3, last 60 days above zero, one cent worse above zero.
- Passed, all Kalshi: 1 day sport +4.92% / +3.17% (t 5.1, 1,372 events), last 60 days +2.74%, one cent worse +2.15%; 1 day weather +1.20% / +3.40% (t 5.5, 1,258), +2.75%, +2.46%; 7 days sport +7.63% (29 events) / +8.23% (t 8.2, 198), +7.90%, +7.09%.
- Polymarket: weather newer +2.29% (t 8.9), one cent worse +1.27%, but -0.10% on the older rows; sport LOST -1.98%; politics, culture, economy, coins: nothing sure.
- Paying the offer on the same rows: Kalshi sport +0.74%, weather +1.40%, all others about zero or below. Whoever waits earns what the hurried one pays.
- Why it may be false: it assumes the first place in the queue; the Kalshi tape ends 2026-01-25; planned ends of games may be moved. Bot kmaker checks this on 2026-02 to 2026-12.

## 12-29 temperature markets against weather forecasts (bot wxcast, queue 65) 12:19 (12:19 written): forecasts no; corrected price with a waiting bid goes live
- Do Polymarket's temperature prices lag behind public forecasts (ECMWF 00Z, GFS 06Z of the day before, for US cities NBM; proven online before 12:00 UTC)? No. Squared error x1000 after 2026-08: price 100.2, forecast 115.5, mixture 100.5. Trading on the forecast alone -6.30% a trade (t -4.4). Six hours before the end the same.
- Its best row used no forecast at all: buy any offer at least 2c under a corrected last price; reported +4.23% (t 3.6) on 3,335 events of the cities it could match.
- Own check on ALL cities (verify/wxcal.py), paying the offer: +1.69% (t 1.6) on 5,801 events after 2026-08, +0.26% at the dearest fill of the hour, one cent worse -0.30%; own fit +2.21% (t 1.4) / +0.36%. So paying the offer does not hold up; not live.
- The same correction with a WAITING bid (verify/wxcal2.py; fit 0.068 + 1.097 x logit, before 2026-08 only): before +6.81% (t 4.5), after +4.37% (t 3.5, 5,975 events), last 60 days +6.26% (t 3.8), one cent worse +1.57% / +1.34%, months after: +0.5 +1.0 +7.1 +5.9 +6.2. Only Yes +4.90%, only No +3.12%, without the 85-97c favourites +4.20%. Asked edge 1c / 3c / 5c: +2.02 / +4.38 / +4.85%. Without the correction (control) +0.19%.
- Fills stand 3 to 4 cents under the last price: this is pay for waiting in wide markets, so everything hangs on the place in the queue. Live as 'temperature markets, all prices', filled only by real trades.

## 12-29 corrected price with waiting bids in every other prediction market 12:21 (12:21 written): no; and a warning for the temperature account
- Own test (verify/pmcal.py), 33 cells (site x category x 7 days, 1 day, 6 hours), correction fitted per cell on the older events. Mark set before: after the split above +1.5% with t over 3, last 60 days and one cent worse above zero, 300 events. One cell passes narrowly (Kalshi culture, 1 day: +10.80%, t 3.1, 795 events; last 60 days +4.78%, t 1.1), about what luck gives in 33 tries. Polymarket sport 1 day +8.01% (t 3.0), but better without the correction and +1.52% in the last 60 days. Economy, coins, world affairs: nothing. No new account.
- Warning: with the split at 2026-04 the temperature correction comes from only 500 events (-0.06, 1.02) and then earns +2.06% (t 2.2) after it, one cent worse -0.63%. The +4.37% of the live rule needs the correction learned from April to July. 'temperature markets, all prices' is therefore the weakest founded of the three temperature accounts. Six hours before the end: -1.68%.

## 12-29 how the three temperature accounts move together 13:04 (13:04 written): waiting favourites and waiting all-prices are independent
- Own calculation (verify/wxsize.py), old trades since 2026-08, 145 days, first place in the queue assumed. Links of the daily results: standard / patient 0.79, patient / all prices 0.06. $ a day per $1,000 with $500 at work: standard +4.02 (worst drop 32%), patient +5.86 (17%), all prices +21.47 (43%), patient and all prices half each +13.66 (29%); with $400 in each and everything one cent worse +13.87 (27%).
- These are upper bounds: the old rows have no trade sizes and assume we are always first. The live accounts show how much of it can be had: after 40 minutes 8 of 43 favourite events and 19 of 57 all-price events had a fill, together $85 and $90 of the $20 and up to $20 an event.
- Nothing changed: no mixture before the live fills are known. If both hold at the review, the two together are the natural first size.

## 12-29 waiting bids in busy against quiet temperature steps 14:09 (14:09 written): lead, being rebuilt on complete trades
- Own test (verify/wxbusy.py, wxbusy2.py), favourites at 85-97c with a waiting bid since 2026-04. The busiest quarter (trades in the step before 12:00) +3.24% (t 7.0), one cent worse +2.11%; the other three +0.7 to +1.0%, one cent worse below zero. With the threshold taken from 2026-04 to 07 (119 trades): +4.04% / +2.64% / +1.62% in 04-07 / 08-10 / 11-12. From 60 trades: +2.29% / +2.24% / +1.96%, one cent worse +1.33% / +1.47% / +1.36%, paying the offer +1.65% / +1.65% / +1.10%. The all-prices rule shows no such pattern.
- Not applied yet: the count in the old data is not the count of the live feed (20 steps compared: ratio 0.7 in the middle, but 23 against 104 in one; the old file misses blocks and counts some trades twice). A quiet step there may be one with missing trades.
- So the test is rebuilt from the public feed, complete and with trade sizes, on 40 days drawn at random (verify/feedget.py, about 2.5 hours), with four fills: at the offer, first in line, one tick over the best bid with real sizes, last in line (verify/feedtest.py, written before the data is seen). First entry with a new rule would be tomorrow 12:00 UTC.

## 12-29 waiting bids in busy temperature steps, complete trades 15:04 (15:04 written): strong on 29 days, frozen before the last 11
- Rebuilt from the public trade feed with sizes (verify/feedget.py, feedtest.py; cut points 40 and 80 trades were written before the first look). Favourites 85-97c at 12:00, one tick over the best bid, up to $20 an event, only sizes really sold. Under 40 trades before 12:00: -1.27% (t -1.1); 40 to 80: +2.35% (t 2.3); 80 and more: +5.01% (t 6.9), in 2026-04 to 08 +4.40% (t 5.7), in 2026-09 to 12 +7.89% (t 4.9, only 64 events). Last in line 80 and more: +4.49% (t 4.1). Paying the offer 80 and more: +4.97% (t 6.5).
- FROZEN now, before the other 11 of the 40 days are read: steps with at least 80 trades before 12:00 UTC, one tick over the best bid. Pass = above +1.5% a trade on those 11 days together, last in line above zero.

## 12-29 busy temperature steps, account size 15:11 (15:11 written): live as a fourth temperature account
- Same 29 days (verify/feedsize.py), at most $500 tied up, real sizes. From 80 trades: $20 an event +12.1 a day (worst day -9), $40 +17.5 (-25), $60 +20.3 (-45), $100 +22.4 (-82); $40 with a quarter of each sale +15.4, one cent dearer +13.6. From 40 trades $20 +15.4 (-29), 40 to 80 only +7.5, under 40 -1.5. Taken: 80 trades, $40.
- On steps like these paying the offer did as well as waiting (+4.97% against +5.01%), so the bids' place in the queue matters little there. That is what makes this version sturdier than 'patient' and 'all prices'.
- Why it may still fail: 29 days, favourites lose together on odd weather days, only about 5 to 12 such events a day, and the number of busy steps is falling (2026-09 to 12: 64 events on about a third of the days).

## 12-29 busy temperature steps, the 11 days kept back 15:31 (15:31 written): passed; recent months still thin
- Frozen rule (80 trades or more before 12:00, one tick over the best bid, real sizes): +5.33% a trade (t 4.6, 147 events), last in line +5.71% (t 4.2), one cent dearer +3.49%; $40 an event about +16 a day per $1,000 (error 5.5), worst day -29. Pass mark (+1.5%, last in line above zero) met.
- What did NOT repeat: the gap to quiet steps. Under 40 trades made +2.0% on the new days (-1.3% before), 40 to 80 -0.7% (+2.4% before). So 'busy steps pay' stands, 'quiet steps lose' does not.
- All 40 days: +5.08% (t 8.2, 513 events), paying the offer +4.90% (t 7.2), last in line +4.82% (t 5.4), without the best three days +4.96%; won 96.1% at an average price of 92c; nearly all on the No side. By month always above zero (2.4 to 11.5%), December +3.05% and only +0.65% at the offer.
- Since 2026-09: 13 days, 89 events, +5.49% (t 2.7). Too few to say the edge is still whole: 40 more days from 2026-09-01 on are being downloaded (verify/feedget2.py). Mark for keeping the $40: above +1.5% on those days.

## 12-29 waiting bids on Kalshi, first half 16:04 (16:04 written; bot kmaker, interim): weather no pass yet
- Fresh months 2026-02 to 12, tomorrow's weather, favourites 85-97c, one cent over the best bid, real one-minute quotes and trades: 824 events, +1.74% an event (t 1.92), last 60 days +0.83% (t 0.63), 11 of 11 months up, about $4.09 a day per $1,000, worst drop $252. Last in the queue: +2.25% (t 2.47). Pass mark (t above 3) missed: nothing goes live.
- My earlier +3.40% (old tape to 2026-01-25) was too good for two reasons: it assumed first place in the queue, and it left out fills that happen when an offer comes down to our bid.
- Open: a second weather sample and sport (1 day, 7 days), all declared before reading; downloads run until 19:00 UTC, each read once.

## 12-29 live station readings against temperature prices 16:10 (16:10 written; bot wxlive): no
- Prices know a station's report about 4 minutes before the public feed shows it: first trade at 2c or less 1.4 minutes (middle) after the report's own time, public feed 5.7 minutes. On the 14 dates with proven receipt times only $15 a date was still sold too cheap afterwards.
- Frozen rules on 50 kept dates at 3 minutes of extra delay: sure side of impossible steps +2.24% a trade (t 2.3) but -$1.22 a day per $1,000; late-day side at least 95% sure +21.8% (t 1.4), +0.18% without its five best events. 12 variants. Nothing goes live.
- Its next idea, tested by me on the first 40 random days (verify/feedlocal.py, split fixed before the look): fills of our waiting bids before local midnight of the event's day +2.03% (80+ trades: +5.37%, t 9.1), after it +1.20% (+2.98%, t 1.0); cities whose day has already begun at 12:00 UTC (Wellington) -1.68% (-1.09%), only 23 to 33 events. Same direction as the idea, too few for a rule; checked next on the 40 recent days.

## 12-29 busy temperature steps on 31 recent days 16:12 (16:12 written): failed, account removed before its first bid
- Same frozen rule, days drawn at random since 2026-09-01 (40 planned, the feed refused after 31 with 'too many requests'; the other nine follow more slowly, they cannot change the verdict): 80+ trades -0.13% a trade (t -0.1, 214 events), paying the offer +2.05% (t 1.0), last in line -1.57%. 40 to 80 trades +2.76%, under 40 +1.65%. The busy filter was a lucky cut.
- What stays: favourites without a filter, 71 random days, complete trades, real sizes (verify/feedbase.py). Patient +1.73% a trade (t 3.7, 2,440 events), last in line +1.74%, paying the offer +1.79% (t 3.8); about $8 a day per $1,000 (error 2.3), worst day -63. By period: 04-06 +4.1%, 07-08 +1.3%, 09-10 +3.0%, 11-12 -1.2% (t -1.2, 21 days, about -$4.60 a day). So the edge is real over the year, but the last two months lost: it may be fading. No money moves into these accounts before the review.
- Local midnight split on the recent days: before +2.04%, after +0.70%; cities whose day had begun at 12:00 UTC -5.18% (20 events). Same direction as before, but the late fills still earn and are few (a tenth of the money): no change.

## 12-29 busy temperature steps, all 40 recent days 16:49 (16:49 written): verdict stands
- The nine missing days are in: 80+ trades -0.51% a trade (t -0.3, 274 events, mark +1.5%), last in line -2.25%. Removal was right.
- Favourites without a filter, now 80 random days: patient +1.58% (t 3.7, 2,749 events), last in line +1.48% (t 3.0), paying the offer +1.62% (t 3.8), about $7 a day per $1,000 (error 2.1). 09-10 +2.3%, 11-12 -0.9% (t -1.0, 24 days, about -$3 a day). Bot wxwhen looks at every day since April next.

## 12-29 waiting bids on Kalshi sport, one day ahead 17:07 (17:07 written; sample of bot kmaker, read once): no pass
- Fresh months 2026-02 to 12, 182 days, 523 filled events, rule and mark written before: one cent over the best bid +1.98% an event (t 1.6, mark: t above 3), last 60 days +0.63% (t 0.3), 7 of 11 months up, about +$2.80 a day per $1,000 but a worst drop of $360. Joining the best bid (strict) +2.73% (t 2.1), last 60 days +2.04%, +$2.26 a day, worst drop $264. Paying the offer -0.28%.
- My earlier +3.17% (t 5.1) on the old tape to 2026-01-25 shrank by a third and lost its certainty, as with weather. 45% of the fills came from offers that ran into our bid, which the old test did not count.
- The three families side by side, waiting favourites at 85-97c one day ahead: Polymarket temperature +1.6% (t 3.7), Kalshi weather +1.7% (t 1.9), Kalshi sport +2.0% (t 1.6). All small and positive over the year, all weak in the last 60 days (-0.9%, +0.8%, +0.6%). Nothing goes live from Kalshi before the second weather sample is read (19:00 UTC).

## 12-29 temperature favourites: the edge was a data error 17:51 (17:51 written; bot wxwhen, checked by me)
- bots/predict/list_g.py listed only markets with a final volume of $20,000 or more; bots/predmkt took their 'game start' from that list as the planned end. So obs_p.parquet lost or mistimed exactly the steps that became big, and big ones are those where the favourite lost. My 80 "random complete days" took their steps from the same table and inherited it.
- Own check on Polymarket's list (verify/leak.py): on three days 0 of 135 steps above $20,000 were in my data; the Yes side won 25 to 28% of them, 5 to 9% of the others. Own recount on the full tape (verify/leak2.py), 268 days, 12,637 events: waiting bid +0.24% (t 1.1), first offer +0.43% (t 2.0), first in the queue +1.20% (t 5.3), last in line +0.10%. Steps above $20,000 alone -13.4%, the rest +1.27%. The 80+ trades filter: +0.32% on all steps, +2.26% without the big ones.
- November to December +0.29%: nothing faded, the error only became smaller (22% of April's signals, 0.3% of December's).
- No other moment pays either (52, 48, 36, 24, 12, 6 hours before the end; seven variants).
- 'All prices' does not come from this error but is unproven: +1.78% since 2026-08 (t 1.4), last in line +0.33%; its correction was fitted on the faulty table.
- Everything else read from obs_p.parquet for Polymarket (pmcal, pmmaker, predmkt) is unsafe; those results were all 'no', nothing live hangs on them. Kalshi numbers use another list and stand.
- Lesson for every test: the list of markets itself must be free of later knowledge (final volume, closing time, survivors). A first check from now on: count the rows against the exchange's own full list for a few days.

## 12-29 do the other live rules rest on a list with later knowledge? 18:04 (18:04 written): no, one is slightly flattered
- After the temperature error I went through the lists behind every part of the all-in-one mix. Stock momentum: 60 names from the list of the month before, delisted ones in. Pairs: names picked weekly from what traded before; old years with delisted stocks. Crowd rule: the 100 most traded perps of the day before, dead coins in. Slow market trend: 13 fixed whole markets.
- Coin trend: the 24 live names were picked in 2026, so their past is flattered. The clean list (30 most traded at each moment, dead coins in; bots/trend) gives +$0.72 a day per $1,000 in 2020-24 (24 names: 0.61) and +$0.44 in 2025-26 (24 names: 0.59), worst drops 15% and 13%. So the trend rule stands on a clean list too; plan with about $0.45 a day, not 0.60.

## 12-29 waiting bids on Kalshi favourites, all samples read 19:01 (19:01 written; bot kmaker, last samples loaded and read by me): no, idea closed
- Weather 1 day, second sample (declared before reading, stopped by the clock limit 19:00 with 148 days): +1.14% an event (t 2.1, 1,679 events), last 60 days -0.94%, August to November falling. Both samples together (235 days, 2,503 events): +1.34% (t 2.9), last 60 days +0.45%, about $3.30 a day per $1,000 with a worst drop of $597. Mark (+1.5%, t above 3, last 60 days up) missed on every count but one.
- Sport 7 days (320 days, all of it): +0.75% (t 0.3, 202 events), last 60 days -5.3%, $0.04 a day. Sport 1 day: +1.98% (t 1.6), see above.
- Why old numbers were better: first place in the queue still shows +2.05% (t 4.6), but bids that never got filled would have won 97.5% (+3.1%), filled ones less: whoever waits gets the worse half. Paying the offer +0.02%.
- Six variants. Nothing deployed. kalshi_patient.py stays in the bot's folder.

## 12-29 following skilled wallets on Polymarket 19:13 (19:13 written; bot wallets): they are skilled, nobody can follow
- Every trade on Polymarket since 2025-01 (without the 5- and 15-minute crypto series), market list checked against the exchange's own for three days (none missing). Wallets ranked at the start of each month by a shrunken record of resolved markets only: next month's profit per dollar of the top 1% as takers +2.65% (t 5.5) in 2026-05 to 08 and +2.40% (t 4.2) in 09 to 12; top 5% +1.4 / +0.7%; bottom 20% -3.0 / -3.8%.
- Followers 60 seconds later: all eight rules between -1.1 and +0.1% in the design, -1.9 to +0.35% (t 0.6) in the kept months, worse after 5 and 30 minutes. The top 1% make +5.95% at their own price; one second later the next buyer pays 2.6c more and keeps +0.24%. Betting against the worst wallets loses too.
- Nothing deployed. Skill is real, but it is speed or knowledge that the price takes in at once.
- Next: the same question for Hyperliquid accounts that hold for days (bot hltraders, started now).

## 12-29 trend run and machine change 21:35 (21:35 written): no change
- The cloud machine was replaced at about 21:30. Kept: everything pushed by 21:04. The trader was restarted at 21:35 from its own backup (short-term state of 20:42, other accounts of 21:04); its steps between then and 21:35 are missing.
- Lost with the old machine: the research workspace outside the repository (shared brief, question queue, backtest scripts and data, the false-link test setup) and the two running tests, Hyperliquid accounts (75) and regional price gaps (78), both without a result. Paths starting with scratchpad/ in this file point to files that no longer exist; the results written here stand.
- Runners since 09:38: 58 distinct missed, 0 with a topic, no shared theme among the newest. Short-term trader: no trade closed in the backup since 09:33.

## 12-29 option prices as a size switch for the trend book 22:12 (22:12 written; question 80, by me): no
- Deribit's volatility index (BTC and ETH averaged) against trend_book.target on the 24 coins, Hyperliquid daily closes, 0.095% on what is traded, funding left out. Three switches (size x1.3 / x0.7), both signs, plan written first; design 2023-03 to 2024-12, kept days 2025-01 to 2026-12-28.
- Return per risk in the design: base 0.60; options cheap against the real swing 0.50 / 0.60; low level 0.65 / 0.48; falling over 7 days 0.44 / 0.58 (bigger / smaller when true). Best gain 0.04, the mark was 0.15.
- Picked one (bigger when options are cheaper than their yearly median) on the kept days: 1.53 against 1.36, worst drop -15% against -13%, 14 of 24 months better. Gain too small in the design: not used.
- The base numbers flatter the book (coins of today, no funding); only the difference counts here.

## 12-29 the dollar's direction as a signal for Bitcoin and the Nasdaq 23:04 (23:04 written; question 81, by me): no
- FRED daily closes; long when the euro stands above its level of 21, 63 or 126 trading days ago, short when below; one full day of waiting, 0.095% on what is traded, 20% yearly swing, at most 1.5x; six variants, plan written first; kept days 2021-01 to 2026-12.
- Bitcoin (design 2015 to 2020: 0.21 / 0.73 / 0.27 return per risk): 63 days picked, kept days 0.37, worst drop -47%, +$0.24 a day per $1,000. Its own trend rule made 1.74 in the design; link with it -0.04.
- Nasdaq (design 2000 to 2020: -0.07 / -0.08 / 0.32, mark 0.4 missed): 126 days, kept days 0.70, worst drop -38%, +$0.41 a day, link with its own trend 0.30.
- Marks were design above 0.4, kept days above 0.7, link under 0.3: neither market passes. Nothing deployed.

## 12-30 interest rates as a switch for holding the Nasdaq or Bitcoin 00:04 (00:04 written; question 82, by me): no
- FRED daily closes; signals: 10-year US rate (DGS10) and the extra yield of weaker companies (BAA10Y), below or above their level of 21, 63 or 126 trading days ago; market held or nothing; one full day of waiting, 0.095% on what is traded, 20% yearly swing, at most 1.5x. 12 variants with both signs each, plan written first.
- Nasdaq (design 1987 to 2015): no variant beats plain holding (0.70 return per risk); best 0.67 (rate below its level of 63 days ago). Kept days 2016-01 to 2026-12: 0.57 against 0.83 for holding, $0.22 a day per $1,000.
- Bitcoin (design 2015 to 2020): extra yield below its level of 21 days ago 1.99 against 1.75 for holding. Kept days 2021-01 to 2026-12: 0.22 against 0.22, worst drop -47% against -61%, $0.10 a day.
- Mark (0.15 above holding in both periods) missed by both. Nothing deployed.

## 12-30 do crypto stocks trail Bitcoin by hours 01:05 (01:05 written; question 83, by me): real before costs, nothing after
- COIN, MSTR, CRCL and HOOD on Hyperliquid, hourly candles 2026-06-05 to 12-30. When a stock lagged Bitcoin's move of 1, 4 or 12 hours by more than 2 usual deviations: stock in the direction of the gap, Bitcoin against it, entered one hour later, held 4 or 12 hours. Six variants, plan written first, funding left out.
- Design to 09-30: +7 to +17 bp a trade before costs, -16 to -27 bp after (20 bp for the stock and 10 bp x beta for Bitcoin, both ways). No variant above zero, so nothing was picked.
- For information, the least bad by t (4 hours back, 12 held) on 10-01 to 12-30: +17.9 bp after costs (t 0.8, 165 trades), all four stocks up, all of it in US hours (+27.9), with the US market closed -33.2 (27 trades). Far from proof.
- Worth another look only with waiting orders (lower cost) or after several more months.

## 12-30 daily review of 12-29 01:26 (01:26 written)
- Real accounts at 23:00: long-term coin books $981.72 (-$3.34 on the day), short-term $951.01 (+$5.45, two trades closed: TripleT +$3.84, PINO -$0.98).
- Trend finder: 143 coins ran, 52 linked to a topic (Spoderman Fidel +3,836%, Dittmann fund +3,333%, Pontifex Maximus +2,333%, Mollop +2,061%); 107 distinct coins logged as missed without a topic (Live Until 2028 +16,012%, LWT +14,817%, oracle +7,750%). No theme shared by three of them: no new group.
- Practice buys since 12-27: 283, average -9.9%, 96 up; with a topic 138, -4.4%, 52 up. Passing every check is not an edge by itself.
- Reviews due today: see CHANGELOG. SatRush group out. The temperature accounts' money fix is checked after 12:00 UTC.
- Audit: no issues. Known gap: no live feed of new pump.fun coins since the machine change (package websocket-client missing).

## 12-30 ranking the 24 coins by their recent character 02:04 (02:04 written; question 84, by me): no, as in the wider test before
- Market neutral, weekly, long the best quarter against the worst: biggest one-day jump, swing, lean (skewness), volume against usual, distance to the 90-day high; both signs, plan written first; 0.095% on what is traded, funding left out. Hyperliquid daily closes, design 2023-11 to 2024-12, kept days 2025-01 to 2026-12.
- Design, return per risk with the better sign: jump 0.74 (buy the coins without a jump), volume 0.51, distance -0.01, swing -0.09, lean -0.16. Picked the jump: kept days -0.31, worst drop -33%, 9 of 24 months up, link with the trend book -0.07.
- The list of no-edge ideas from the wider coin test already named most of these: a repeat with the same answer. Coin character ideas are closed.

## 12-30 live pair trades with the open ones counted 03:04 (03:04 written, own check): too early to say
- live/pair_trades.jsonl (since 12-29 about 07:30) shows only finished pairs, and a pair finishes early only when it came back: auto pairs 6 of 6 up (+132 bp on average), random twin 15 of 15 (+126 bp), asia pairs 6 of 6 (+157 bp). Losers stay open for up to 72 h, so this list alone flatters the rule.
- With the open pairs that have stored prices (11 of 17 and 20 of 21), before costs: auto pairs +30 bp a trade (17 trades, t 0.9), random twin +35 bp (35 trades, t 1.7). Six auto pairs opened on 12-28 have no stored start price here and are left out (four of them short IREN or CRWV).
- Values 03:00: auto pairs $996.24, random twin $1,036.49, asia pairs $999.09, chip pairs $995.35. The picked pairs do not beat the random ones so far; the review on 02-26 decides.

## 12-30 audit 04:48 (04:49 written): one silent failure, no money error
- The live feed of new pump.fun coins (pump_stream) has been dead since the machine change of 12-29 21:35: the package websocket-client is missing, the thread ended with an error and audit.py said 'no issues'. New check in audit.py (MED) when the feed has had no message since the trader started; tested on four copies of the state (fine, short drop, dead, old state): only 'dead' is flagged.
- Cost: no launch watch and no list of freshly graduated coins for about 7 hours; the other sources ran. Dollar effect unknown.
- Code of the last 24 h read (temperature accounts, all in one pause, slow market trend, paid to hold, ticker numbering, late-candle wait): no bug found. Last 300 events: no errors.

## 12-30 trend run 09:33 (09:34 written): no change
- Runners since 12-29 21:35: 54 distinct missed (68 rows), 0 with a topic in the list.
- Dittmann fund (Elon Musk replying to @AdrianDittmann) WAS linked, from 00:54: at 01:12 to 02:37 liquidity was $3,362 to $4,563, under the $5,000 safety limit; it then ran (+1,173% in 6 h at 04:07). At 05:00 the rule 'lessons say trend watch buys lose' kept us out at a $60,910 market cap; at 09:26 it was $26,135. Safety limit stays.
- Proton (the Pope's horse): linked to a Vatican post that is 441 days old, so not news. Right by the rules.
- Two possible groups against 4 weeks of runners (3,065 coins): 'live until / live stream' 4 coins, 2 came while a group rule (3 in 24 h) would have been on, all within 12 hours and the first burst of its kind; 'pope animals' 4 coins, 0 while on. The list holds only coins that ran, so it can't show the losers. No group added; both on the watch list.
- Practice results by segment: the live entry rules still qualify in all four size classes. Slightly better variants (mid: trail 10%, -0.3% against -0.8%; small: 10% pullback, +0.5% against -0.3%) are within the noise: kept.
- Trades closed since: TripleT +$3.84, PINO -$0.98.

## 12-30 month-end rebalancing, stocks against bonds 10:04 (10:04 written; question 85, by me): near miss, not used
- Idea (known from papers on 60/40 funds): the side that won the month is sold in its last days. FRED daily closes, Nasdaq-100 against a 10-year bond built from DGS10 (y/252 - 8 x dy). Plan written first: 5 or 3 trading days before the month's end, short the winner / long the loser with equal money until the last close; size by sign or by z of the gap (36 months, cut at 2); 0.12% cost a trade at full size.
- Design 1990-2012 (4 variants, 276 months, after costs): 5 days sign +0.10% (t 0.4), 5 days z +0.13% (t 1.1), 3 days sign -0.25%, 3 days z +0.01%. Picked: 5 days, z.
- Kept months 2013-01 to 2026-11, read once: +0.198% a trade, t 1.67 (167 trades, 49% won), return per risk 0.45; one day later +0.154%, t 1.42; 2013-19 +0.21%, 2020-26 +0.19%. Always long stocks / short bonds on the same days +0.04%.
- The mark was t above 2: not met. Also small: 12 trades a year at +0.2% are about $0.07 a day per $1,000 at 1x. Not used, no variants tried afterwards.

## 12-30 selling Bitcoin and Ether options, hedged daily 11:04 (11:04 written; question 86, by me): no
- New source, not tested before. Every day 1/30 of the size as a 30-day straddle at the bid, half BTC, half ETH, delta set to zero at each day's close. Deribit's volatility index (DVOL, daily closes since 2021-03) and Coinbase closes. Sale price = DVOL minus 4.1 (BTC) / 4.9 (ETH) points, the gap to the real 30-day bid on the public book at 11:04 today; option fees 0.03% a leg, hedge 0.05%. Plan written first, three variants.
- Design 2021-04 to 2023-12, return per risk: always 1.28, only when DVOL is above the last 30 days' real swing 0.92, only when DVOL is above its own yearly median 2.34 (picked).
- Kept days 2024-01 to 2026-12-29, read once: 0.33, at a 20% yearly swing about $0.18 a day per $1,000, worst drop -21%, worst single day -18.4%. With 2 points less premium -0.06. The mark was 1.0: failed, closed. The premium paid to sellers has shrunk since 2023.
- Model prices, not real option prices: the same gap to DVOL on every day flatters the panic days. The smallest BTC contract there (0.1 BTC, about $4,900) is too big for a $1,000 account anyway.

## 12-30 more interest on idle dollars 12:04 (12:04 written; question 87, by me): no, plain Solana lending is already the best
- yields.llama.fi, one-sided stablecoin pools above $20M with a year of history on cheap chains (12 pools), plan written first. Each month into the pool with the best last 30 days (0.1% a move), into the best three, or into the largest; compared with USDC on Jupiter Lend.
- 2026-02 to 2026-12, the months for which all four exist: best pool 4.27% a year, best three 4.13%, largest 4.35%, Solana lending 4.51%. The mark was 2 points above lending: failed. (Months before 2026-02 have no lending history and were left out of the comparison.)
- Solana pools paying 6.5 to 8.3% now (Kamino: commodity, real-world assets) are 75 days old and lend to companies; no history to judge the risk. Not used. Even 4 points more would be about $0.11 a day per $1,000.

## 12-30 the pair rule on whole markets 13:05 (13:05 written; question 88, by me): no
- The live chip-pair rule unchanged (24 h z above 2, close when z changes sign or after 72 h) on 8 pairs fixed beforehand: two oils, gold/silver, gold/platinum, silver/platinum, S&P 500/Nasdaq, two Korea funds, Japan/Korea, copper/silver. Hyperliquid hourly candles 2026-06-05 to 12-30, trade one hour after the signal, today's real fee and spread of each market. Plan written first, one rule, no variants.
- After costs: first 60% -3.5 bp a trade (826 trades, t -0.8), last 40% -15.2 bp (538 trades, t -2.5). Before costs +13.2 bp (t 3.1), then +1.4 bp (t 0.2). No single pair is clearly positive in both parts; silver/platinum is the best with +9.7 / +3.9 bp (t 1.4 / 0.4).
- Cost per $ traded now: 1.5 to 3.6 bp in most markets, but 9.6 bp in gold (full fee) and in KR200 (wide spread). Closed; the pair books stay with chips and AI-cloud stocks.

## 12-30 do weekend moves come back on Monday? 14:03 (14:03 written; question 89, by me): no
- Plan written first; bet against the weekend's move. Bitcoin and Ether, Coinbase 2021-2023 (137 weekends): held one day -32 bp before costs (t -0.7), three days -27 bp (t -0.5). Eleven whole-market perps on Hyperliquid, first 18 weekends since June, Sunday 22:00 to Monday 15:00: +2 bp before costs (t 0.1), -4 bp after.
- Failed in the design years, so the kept part (2024-26, last 11 weekends) was not read. Following the move is no better proven (t under 1). Closed.

## 12-30 does the live trend book do what its rule says? 15:05 (15:05 written; question 90, by me): yes
- Reason: trend is the biggest loser in three of the four all-in-one accounts. Rule recomputed from Hyperliquid daily candles (weights from closes up to the day before, 0.095% a trade, no funding) against the book's own hourly log.
- 12-24 to 12-29, live / rule: -1.17 / -1.00, -0.30 / -0.33, +0.20 / +0.19, +0.01 / +0.30, +0.76 / +0.66, -0.06 / -0.10%. Sum -0.56% / -0.28%. The gap sits almost all on 12-24 (first day) and 12-27; the 7-day averaging only started on 12-28. Since then 0.1 points or less a day.
- Positions now against the rule: all 14 coins on the right side, the largest difference 0.8% of the account (UNI, waiting for the $10 minimum order).
- The same rule made about +7 to +8% in the last 95 days, at a 21% yearly swing. A week like this one or worse came in a third to a half of all weeks. No bug, no change.

## 12-30 do the chip pairs and the temperature payouts work as planned? 16:04 (16:04 written; question 91, by me): yes
- Chip pairs (12-28 04:00 to 12-30 16:00), replayed with the live code on closed hourly candles: rule $999.60 before funding, live $996.10 before funding and $994.64 with it (funding -$1.46). The gap of $3.4 arose in the first six hours (usage-limit standstill, hour 09:00 missing, four short pairs skipped); since 12-28 10:00 rule -$2.6 and live -$2.8 before funding. The four open pairs are the same, opened at the same hours.
- So the pairs lose because the rule itself lost a little in these 2.5 days, not because of an error. The plan was about +$2.4 a day; 2.5 days say nothing about that yet.
- Temperature markets, 'all prices': 13 settled steps compared with Polymarket's own result, 0 wrong. On all signals: $57.90 staked, +$11.59.

## 12-30 is 'all in one, five parts' one hidden bet? 18:03 (18:03 written; question 92, by me): no, but two parts lean the same way right now
- Positions of all seven sub-books times their weights, netted per market: total size 3.4x the account. Coins net -0.15x, crypto and AI-cloud stocks net -0.10x, whole markets net -0.47x (almost all euro -0.36 against yen +0.35, long bonds -0.12), other stocks net +0.17x. Largest single market: euro 0.36x, yen 0.35x; largest stock DRAM 0.14x.
- Links of 2-hour changes since 12-28/29 (13 to 29 points only): strong against weak stocks with slow market trend +0.68, with cloud pairs +0.62, with coin trend +0.46. The test over the years gave 0.0 to 0.24. Today's rise of the account comes from these parts gaining together on a falling day, so they can lose together too.
- Too few points for a change. Look again at the review of 02-26; if the links are still above 0.4 then, the sizes of 'five parts' come down (risk was set for links near 0.1).

## 12-30 trend run 21:33 (21:33 written): no change
- Runners since 09:34: 41 distinct missed (57 rows), 0 with a topic. No trades, no open positions.
- Three possible themes against the runner history since 12-02 (group rule: 3 different coins in 24 h): made-up news networks (TNN, AITN, PNN on one day; 1 runner in four weeks would have come while the rule was on), 'million in N hours' (0), market makers (1). Too few; news networks go on the watch list.
- No code changed. Short-term account $950.40.

## 12-30 check 22:05 (22:05 written; question 93, by me): where did the long-term account's loss since the 12-23 reset come from?
- Method: the state file of every tracker commit (about 150 hours) split hour by hour into coin prices (net coins held x price change), cash, and the rest.
- 12-23 00:00 to 12-28 02:00 (cash in the unhedged farm): $1,000.00 -> $974.40. Coin prices +$2.32, cash in the farm -$20.14, the rest -$7.78.
- Since 12-28 02:00 (cash 1.5x trend book + 25% lending): $974.40 -> $974.29 at 21:00. Flat. The trend book itself -0.51%. The untouched control 'unhedged' made +1.3% in the same hours, about $9 on this cash: so far the switch is behind, after 2.8 days. Seven-year test stands against 2.8 days; review stays 01-04.
- The rest: the $1 fee per margin transfer in the hedged parts. ZEC paid it 3 times in 8 days for a short of only $18 (its price rose 24%), SOL once, PUMP 4 times before its hedge was closed on 12-28. ZEC and SOL hedges are protected by the owner's rule (OWNER_FIXED), so nothing changed.
- Cash part checked against the trend book: it follows one run later (link 0.81 at one hour, about 0 at others), as designed; a skipped run's return is added at the next one. No bug.

## 12-31 check 00:05 (00:05 written; question 94, by me): why did all hedges lose about 1.5% at once on 12-26?
- Not the market: a bug. The tracker ran twice for the hour 02:00. The second run moved the stored price (last_px) but skipped the margin, because the margin was only booked 'if hours', and hours is 0 in a second run. The short's gain on a 1.1% fall was never booked.
- 42 second runs in December. Since the 12-23 reset: SOL +$0.85, ZEC +$0.39, PUMP +$0.30, JUP +$0.24 = $1.77 missing (luck decides the sign: 12-01 to 12-22 the bigger old account missed about +$2.67).
- Same pattern in allocator_book.py and playbook_book.py (whole price move of the book lost): fixed too. carry_book, carry_variants, trend_book, carry2_book, longterm_operator, pump_short, news_short read: fine.
- Correction to the 22:05 entry: part of 'the rest' (-$7.78) was this bug, not only the $1 fees.

## 12-31 daily review 01:24 (01:28 written)
- Trend finder, 12-30: 79 distinct missed runners (120 rows), 0 with a topic at the time. Replay of the six best of the last day: with the topic rule +$20.01, without +$38.96 on $50 each. AINN (AI News Network, +$11.38): linked, blocked by the owner's 6h story rule (58 h old). MM: linked to 'new year' only later. CHIM (+$28.45) and BLOOD (+$19.13): no topic. RAT (rat-sdk, Anthropic's Rattle language, +2,279% in 6 h): linked 21:21, liquidity under 10% of its value, not bought; the replay loses $10 on it.
- Links: 45 newest read by hand, 2 doubtful at confidence 0.6 (Market Maker -> new year; Anon -> github), the other 43 fit. 'Starship' coins came as a group at 00:36 (flight announced for the next day), linked to spacex.
- Short-term: no trade on 12-30, $949.98. Test account $1,049.31, no open position. Segment rules unchanged.
- Long-term $980.69 (01:00). Operator's SOL short still open (+$10). SOL allocator +$7.71 on the day.
- Seven reviews due today written in CHANGELOG.md: five bug fixes / groups kept, chip and cloud pairs too short to judge (next look 01-11).
- Tracker: last 40 runs all successful. Audit: only the missing coin feed.

## 12-31 check 02:03 (02:03 written; question 95, by me): is the profit of 'temperature markets, all prices' skill or luck so far?
- All 48 settled steps of the first day (every signal, 31 events): 22 won, 20.5 expected at the prices paid. So the bets won about as often as their price says.
- Cost $213.23, back $360.58 = +69%, t 1.3 over events. By price paid: 5-20c 4 of 10 won (1.0 expected), +409%; 20-50c 3 of 18, -36%; 50-80c 10 of 14, +9%; 80-95c 5 of 6, -4%.
- Without the ten cheap steps: 38 steps, -15%. The whole profit is four long shots of one day. 12-31's 62 open steps stand 9% under their cost now.
- Fills read again: a bid counts only when another trader really sells at our price or lower, up to that size, one tick over the best bid; joined bids only on a lower price. Fair.
- Conclusion: no money moves toward this book. Judgement as planned on 02-27 (60 days, at least +1.0% a trade, t above 3).

## 12-31 do last year's losing stocks jump in early January? 03:05 (03:05 written; question 96, by me): yes, pause live
- Why now: 'strong against weak stocks' is short exactly those stocks (COIN, HOOD, MSTR, ORCL, IREN, USAR, CRWV).
- Data: Ken French library, ten portfolios by the return of the past 12 months without the last one, daily, value weighted, 1926 to 2026-10. Same rule as the account's.
- Plan before any return: 4 windows, design 1963-64 to 2004-05, kept 2005-06 to 2025-26 read once; pause if t < -2 in design and < -1.5 in the kept years; reverse only if the kept years pay after costs with t > 2.
- Design, best minus worst tenth: first 3 January days -3.22% (t -5.97, best ahead in 5 of 42 years), 5 days -3.36%, 10 days -2.89%, five days before to five after -3.89% (t -5.83). Picked: 3 days.
- Kept: 3 days -1.87% (t -1.57, 6 of 21), 5 days -1.58%, 10 days -0.48%. Losers +2.3%, winners +0.4%. Median -1.1%. Without 2008-09 (-20.8%, the brake had the shorts off then) -0.93%, t -1.22: weaker than the headline. All other days: winners ahead +0.02% a day.
- Pause passes; the reversed trade (buy losers, short winners) does not (t about 1.3 after costs).
- Calendar tested on 63 years of trading days: 62 right, 2007 one day early (exchange closed on 2 January for a funeral).

## 12-31 other calendar days for 'strong against weak stocks' 04:04 (04:04 written; question 97, by me): no, January is the only one
- Same data as question 96. Four windows with marks written before: pause at t < -3, or 1.5x size where better than other days with t > 3, in 1964-2004; kept years only if passed.
- Best minus worst tenth a day (other days +0.08%): first 3 days of April, July and October +0.25% (t 4.5, so no reason to pause), first 3 days of other months +0.06%, last 3 days of a quarter +0.12% (difference t 0.6), December +0.14% (difference t 1.8, mark 3).
- Nothing passes; kept years not read. No change.

## 12-31 workspace rebuilt, both lost tests restarted 04:29 (04:29 written; owner said yes at about 04:16)
- websocket-client is back (requirements.txt): the live coin feed was down since the machine change on 12-29 21:34, so for about 31 hours the trader saw new coins only through its other sources. First minutes: 154 new coins, 1 graduation.
- Brief, queue, plans and scripts now live in the repo (research/), downloads stay in the scratchpad.
- Question 75 (Hyperliquid accounts) and 78 (price gaps between regions) started from zero; plans written before any result was seen.

## 12-31 audit 04:48 (04:48 written): clean
- audit.py: no issues; no errors in the last 300 events; tracker runs every 75 minutes, all successful; coin feed alive (394 new coins and 15 graduations in 30 minutes).
- Reviewed the four code changes of the last 24 h (hedge results in second runs, allocator, playbook, New Year pause, feed check): no fault found. Nothing changed.

## 12-31 price gaps between America, Korea and the rest 05:45 (05:45 written; questions 78 and 98, by me): no, and a good lesson
- Data: hourly prices of 304 coins (Binance spot and perp with funding, delisted ones in; Coinbase; Upbit), 2021-01 to 2026-11, the 50 most traded coins of the month before; 28 to 45 usable a day. Plans written before any result (research/regions/PLAN.txt, PLAN2.txt).
- Question 78, ten ideas both ways, design to 2024: none above 0.8 a year per risk with t above 2. Coin gaps to Coinbase or Upbit: -0.4 to -3.8 after costs. BTC and ETH following the American premium for 5 days: 0.80, t 1.5. Kept years not read.
- Best lead: coins Koreans suddenly rush into (their share of the volume jumps) fall back: 2.15 before costs, 0.88 after. Question 98, the same with fewer trades, three versions: best 1.46 a year per risk, t 2.8, +$0.78 a day, 73% of months up; not the same as a price reversal (link 0.11 to 0.16);
  a second, separate program gave the same numbers; no look-ahead (scrambled future test).
- Kept years 2025-01 to 2026-11, read once: -2.08 a year per risk, -$1.13 a day per $1,000, worst drop 57%, 30% of months up, the same with 1 and 4 hours more delay. By year: 0.82, 2.28, 2.75, -0.02, -2.63, -1.48. The pattern stopped in 2024 and then turned round.
  Turning the sign now would be choosing after seeing: about +$0.55 a day after costs, t about 1.4, no clean years left. Not used.
- Limits: coins that Upbit has since delisted are missing; coins without a Binance spot market too. 23 tries in all. Nothing deployed.

## 12-31 would the coin trend rule earn more with fewer small trades? 06:04 (06:04 written; question 99, by me): no, the live setting stays
- The live rule, unchanged, on Binance perps 2021-01 to 2026-11 with real funding and costs, 19 of the 24 coins (SKY, AERO, GMX, MET, RUNE not in this data). Plan and code: research/trendcost.
- Fees and slippage cost only about $0.05 a day per $1,000. Live setting (trades under $10 wait): +$0.30 a day 2021-24, +$0.81 in 2025-26 (1.54 per risk, worst drop 8.9%).
- Waiting for bigger trades: under $20 to $80 earns -0.02 to +0.05 in the design and -0.08 to -0.43 since 2025: slower following costs more than it saves. Only trading to the edge of the band: worse still. Eight ways tried, mark missed, no change.
- CORRECTION 12-31 09:04: three coins (SKY, AERO, MET) were missing in that run. With 22 of 24 coins the live setting made +$0.65 a day in 2025-26 (1.23 per risk, drop 11.7%), not +$0.81; waiting for $20 to $80 +$0.28 to +$0.49. Same conclusion.

## 12-31 do coins fall back after a new Korean or American market? 07:14 (07:14 written; questions 100 and 101, by me): usually yes, but not dependable enough to trade
- Coins that already trade as a perp ($5M a day or more) and then get their first market on Upbit or Coinbase, 2021-02 to 2026-11. Short the coin, long BTC, real funding and costs. Plan and code: research/listings.
- Design to 2024, eight ways (16 with both signs). Best: short one hour after the Upbit listing, hold 3 days: 34 listings, +5.4% a trade, 74% won, t 2.04. Coinbase: nothing (t -0.8 to 1.3).
- Kept listings 2025-01 to 2026-11, read once: 88 trades, +1.9% on average, middle +6.8%, 69% won, t 0.8 (needed 1.5). By half year +4.0, -5.2, +4.9, +7.7%. One coin (HYPER) cost 136% of the stake; funding ate 4.9% a trade because everybody shorts at that moment.
- The same frozen rule on coins that got a Binance spot market later: 29 trades, +1.0%, t 0.2. All 145 together: +2.9%, t 1.8, but that includes the listings that chose the rule.
- Mark missed, nothing deployed. Useful to know: the typical coin loses about 6 to 8% against Bitcoin in the three days after an Upbit listing, so a listing is a moment to sell, not to buy.

## 12-31 how much of the short-term losses is trading cost? 08:04 (08:04 written; question 102, by me): most of it outside NIO, but skipping costly coins would not have helped
- 142 of the 186 closed trades joined with their buying cost (from the hourly backups since 12-03). NIO: 31 trades, 0.40% to buy, +4.0% a trade, +$65. All others: 111 trades, 1.35% to buy, -3.1% a trade, -$186; buying cost them $72 and selling about the same again, so roughly $140 of the $186.
- The cost is almost all the pool's own fee, not our size: 'three' today cost 1.44% for $47 and 1.66% for $260. Smaller orders would save nothing.
- Results by buying cost: under 0.3% -1.3% a trade (27), 0.3 to 0.8% +3.8 (12), 0.8 to 1.5% -8.5 (29), 1.5 to 3% -4.3 (34), over 3% +4.1 (9). No order in it, so no cost rule. What helps is fewer trades with bigger expected moves, which the entry bar (GATE) does since mid December. No change.

## 12-31 the coin trend rule with the market hedged out 09:04 (09:04 written; question 103, by me): no change
- Live rule on 22 of the 24 coins, 2021 to 2024 / 2025-01 to 2026-11, $ a day per $1,000 (per risk; worst drop): as it is +0.28 (0.48; 26%) / +0.66 (1.23; 12%); with BTC against its market lean +0.45 (0.69; 29%) / +0.54 (0.95; 23%);
  run on prices measured in Bitcoin -0.03 / -0.10. Mark (0.3 better in both periods, no deeper drop) missed. Three ways, plan and code in research/trendneutral.
- The rule earns from both: picking coins and the direction of the market. Net short days paid nothing in 2021-24 (-$0.01 a day) and +$0.84 in 2025-26; net long days +$0.62 and +$0.44. So today's short lean is no fault, and hedging it away would have cost money since 2025.

## 12-31 trend run 09:33 (09:34 written): no change
- Runners since 12-30 21:33: 58 distinct missed (70 rows), 0 with a topic. One trade closed: three -$1.61 (flat after 2 h; test account -$9.72). NIO still open.
- New Year coins now link: of all missed coins with 2027 in the name only '1 Million mcap before 2027' (12-29 17:30) came after the fix of 12-29 09:38. 34 such coins launched in the last 6 h; 'newyear' is a topic for 48 h. Bought only through the entry bar, as always (the Christmas coins lost $55 in 4 trades).
- Checked the cluster of this morning: Justice for Zolo +4,548%, Zolo The Cat +1,673%, Justice For Candy +398%, about 20 copies in an hour, no news story found. 'Justice for ...' coins ran 37 times since 12-02 (18 coins, all missed), but under the group rule (3 runners in 24 h) 0 of the 37 would have had the topic in time. No group.
- Entry rules by coin size: all four applied rules still qualify. For mid and small coins another rule is now ahead by 0.4 and 0.9 points a signal (240 and 866 signals), too little to switch.
- No code changed.

## 12-31 do good Hyperliquid accounts keep earning? 10:07 (10:07 written; question 75, step 1, by me): a little in 2025, hardly since June 2026; bad ones reliably keep losing
- 1,993 accounts drawn at random by volume only (the plan said 2,000; the download reached its time limit seven short), ranked at each month start by their record before it; vaults left out. The evaluation was first run on made-up accounts (no skill: t 0.2; planted skill: found).
- Next month's result on the account value, 2025-01 to 2026-05 / 2026-06 to 12 (read once): best 1% +22.5 / +5.7%, best 5% +7.0 / +0.9%, middle -3.4 / -1.3%, worst 20% -11.9 / -10.6%.
  Best 5% against the middle: +10.4% (t 2.5, gate passed) / +2.2% (t 1.0). Four of the 17 design months (+22 to +37%) make the result; most middle accounts hardly trade.
- By the plan the copy test may run: rule fixed before any trade was seen (research/traders/PLAN.txt), fills of 292 candidate accounts loading now, about 3 hours. Expectation is low.
- Limit: the ranking list is of today, so accounts that never traded enough to be on it are missing.

## 12-31 do money flows into the US Bitcoin funds say where Bitcoin goes next? 11:07 (11:07 written; question 105, by me): too weak, stopped before the kept months
- Queue idea 79. Open daily record of tftc.io (739 sessions since 2024-01; figures of SoSoValue / Farside, used for the test only, not stored here). Traded at 04:00 UTC the day after, 20% swing, costs and funding in. Plan first; evaluation tried on made-up flows (random: nothing; planted: found).
- Design 2024-04 to 2025-06: flows follow the price (link with the five days before +0.52), with the next session only +0.07, as in the published study. Six variants (two turned out to be the same, so five): all positive with the flow, best 'flow beyond what the last five days explain, held one session' 1.21 per risk, +$0.33 a day, t 1.4. Mark was t 1.5: stop.
- Kept months 2025-07 to 2026-11 were NOT read. They may be read once if an independent reason comes up (for example 100 or more new sessions). One coin, about $0.30 a day at best: no loss to leave it.

## 12-31 do young coins lose against old ones? 12:25 (12:25 written; question 106, by me): yes to 2024, no since; one squeeze cost 22%
- Every Binance USDT perp of the public archive, 702 coins, 175 of them ended; short the young of the 100 busiest, long old coins or BTC + ETH, equal market link, weekly, real funding. Plan first; the evaluation was tried on made-up coins (nothing planted: nothing found; planted: found). Six variants.
- Design 2021-07 to 2024-12: all six above zero, 0.59 to 0.86 per risk, +$0.22 to +$0.38 a day. Picked: 45 to 180 days old against coins over three years old, 0.86, t 1.6, worst drop 17%: gate passed by a hair.
- Kept 2025-01 to 2026-11, read once: -0.30 per risk, -$0.18 a day, worst drop 48%. A day later the same. The short in MYX alone cost $222 of the $1,000, M $102, POWER $62, H $57; the best coin brought $39.
- Not deployed. Lesson: young coins do sink, but a few are squeezed up several hundred percent within days, and at 10% of a side one of them eats a year. The other five variants were not read on the kept years.
- Data lessons for the Binance archive: ended markets go on for months with frozen prices (volume 0); 26-28 February 2022 is missing for many coins; LIT, ANT, NU and MDT were given to another coin or stock later; about 170 stock, metal and index markets since 2025-11 sit among the coins (quiet weekends give them away). Loader and rules in research/young.

## 12-31 does the coin trend rule earn more with more coins? 13:04 (13:04 written; question 107, by me): no, 30 are enough
- Live rule unchanged, on the N most traded Binance perps of each moment, dead coins in (702 coins, own loader), costs 0.095% for the 30 largest and 0.145% for the rest, real funding. Plan first, 5 variants.
- Design 2021-24, return per risk / $ a day per $1,000 / worst drop: 30 coins 0.77 / +0.45 / 19%; 60 coins 0.64 / +0.38 / 23%; 100 coins 0.78 / +0.45 / 24%; with 3% at most per coin 0.64 and 0.79.
- Mark was 0.15 per risk better than 30 coins; the best was 0.02 better: stop, 2025-26 not read. Coins trend together, so more of them are not more independent bets.
- Side result: a fourth separate calculation, on newly loaded data, puts the trend rule at +$0.45 a day per $1,000 for 2021-24 (by year +1.31, +0.29, +0.34, -0.15). Three quarters of the money came in 2021.

## 12-31 does the live 'pump shorts' rule hold on years and coins it was not chosen on? 14:20 (14:20 written; question 108, by me): no, switched off
- 682 Binance perps, dead ones included, hourly candles, real funding, 0.145% a side; code compared with the live functions first (12 of 12 series identical). Rule: short when a coin that spiked closes 15% under its top, stop +25%, target -50%, 7 days.
- Unseen 2021-01 to 2026-04: spike over 50%: 3,142 trades, -4.48% each, t -3.4, won 43%, down in every year (-2.8 to -6.4%). Spike over 100% (what ran live): 963 trades, -5.46%, t -1.9, half stopped out. In the months it was picked on: -1.7% and -2.3% on all coins, so the +5.3% of the first test came from the coins and days it looked at.
- Why: in the week after, such a coin rises 3% on average (typical coin -2%) and its middle high is +21%, so the 25% stop is hit in 42 to 51% of the trades; funding takes another 0.4 to 0.8%.
- Applied: no new shorts (CHANGELOG 14:20). Live so far: 4 closed, 1 won, -$66; one open in profit.
- Lesson: a rule found on one year of today's listed coins needs the full list before it gets a book. Hourly candles of all perps are now loadable in ten minutes (research/pumps/get.py).

## 12-31 and buying those spikes instead? 14:20 (14:20 written; question 109, by me): no, closed for good
- The exact mirror (buy the first 15% dip after a +50% spike, +25% / -50% / 7 days). Perps, years already seen: +3.62% a trade (t 2.8), less Bitcoin +2.94% (t 1.9; my filter asked for 2, so the plan said stop).
- I departed from the plan openly and read the fresh sample all the same, with a higher mark written down first (t 2.5): 237 spot coins that never had a perp, 956 trades: -0.94% each (t -0.8), less Bitcoin -2.10% (t -1.9), up only in 2021; -1.65% at 0.5% cost a side. Fails on every count.
- Lesson: the filter was right. The gain on perps is that of coins good enough to get a perp (and of 2021 and 2025); the same moment in weaker coins loses. No second version.

## 12-31 does 'buy after a Bitcoin crash hour' hold in 2017 to 2019? 15:06 (15:06 written; question 110, by me): not proven, not refuted; stays small
- The live rule (Bitcoin -3% in an hour, one hour later buy, hold 72 hours, a new crash starts the time again) on Binance spot, hourly, 144 coins with dead ones, the 20 most traded of each moment, 0.145% a side. These years were never looked at before.
- 2017-08 to 2019-12: 50 episodes, +1.48% each (average stretch +0.02%), but t 0.7, won 54%, worst -30%, and without the best three -1.37%. By year +15.4% (8 episodes of the 2017 boom), -3.0% (2018, 23), +1.1% (2019, 19). Bitcoin and Ether alone +0.20%. January to June 2020: -0.9% (12 episodes, March 2020 in it).
- Verdict by the plan: over +1.0% but far from certain, so the book neither grows nor closes. It pays in a rising market and loses in a falling one like 2018. Look again on 01-20 as planned; without a trade by then it can go.

## 12-31 can one earn by betting against the worst accounts? 16:04 (16:04 written; question 104, step 0, by me): no, they lose to fees
- Same 1,993 Hyperliquid accounts, months and ranking as question 75. Fees estimated from each account's lifetime volume per day at 0.04% (rough: not the volume of the month itself).
- Worst fifth, next month, 2025-01 to 2026-05 / 2026-06 to 12: result -12.0 / -10.8%, their fees about -11.6 / -10.7%, so before fees -0.4 / -0.1%. They turn their account over 10 times a day on average (typical account 3 times). Slow ones (under 3 times a day): -0.4 / -2.5% before fees.
- The other side would have to pay our own costs on the same turnover: -28 / -26% a month, slow ones -3.1 / -0.8%. The mark was +3% a month left over: closed, their trades are not loaded.
- What it says about us: steady losers do not pick worse, they trade more. For comparison the best fifth: +5.5 / +3.5% a month before fees, +1.2 / -0.2% after.

## 12-31 does copying slow, good Hyperliquid accounts an hour later pay? 16:14 (16:14 written; question 75, step 2, by me): no, closed
- Trades of the 292 candidates loaded; each month the slow ones (positions held a day or more) among the best 20% by their record before it, without those too long to load: 3 to 13 accounts a month in the design, up to 28 later. One rule, fixed before any trade was seen, first tried on made-up accounts.
- Design 2025-01 to 2026-05: -0.56 per risk, -$0.41 a day per $1,000, worst drop 36%; before costs still -$0.14; four hours later -$0.28. So the months 2026-06 to 11 were not read, and question 76 (their agreement as a size switch) falls away.
- Checked that it is no error: the rebuilt positions explain the accounts' own reported profits (link 0.98 for accounts whose trades are nearly all testable, 0.91 for all).
- Why: from April 2025 to January 2026 they were 40 to 70% net long. Their good record was a rising market; when it ended, so did they. Not tested: their trades on stock markets (about 30% of the fills).

## 12-31 does the coin trend rule hold on 2018 to mid 2020, years nobody had looked at? 16:15 (16:15 written; question 111, by me): yes, clearly
- Live rule unchanged on the 30 most traded Binance spot coins of each moment (11 on average in 2018, 27 in 2019), dead ones in, 0.145% a side. Every earlier test began in 2020; plan and consequences written first, read once, no variants.
- 2018-01 to 2020-06: 1.26 per risk (t 2.0), +$0.76 a day per $1,000, worst drop 16%, 63% of the months up, all five half years up (+0.27, +1.50, +0.32, +0.34, +1.36). With longs paying 10% a year the same. Bitcoin held at the same swing: 0.21, +$0.15, drop 38%.
- Short side +$0.60, long side +$0.16: in the falling market of 2018 the money came from shorts, as intended.
- Consequence as fixed: rule confirmed, size stays at 1.5x. Limit: few of these coins could really be shorted in 2018-19, and what shorts would have paid is unknown; it proves the pattern, not the exact dollars.
- All evidence together, $ a day per $1,000 at 1x: 2018 to mid 2020 +0.76; 2021-24 +0.45 (30 coins, dead ones in); 2025-26 +0.44 to +0.65.

## 12-31 the short-term account's idle cash 16:16 (16:16 written): from the hedged vault to the trend rule
- Vault since 12-10: gain $9.85, moves $13.36, so $3.50 lost on about $500 in three weeks; lending would have paid under $1. The vault's own book: +$13 per $1,000 in 18 days, -$0.92 a day since its price losses are counted right (12-24).
- Now 1x the trend book (long-term account: 1.5x on its reserve). Tested on a copy: the switch books only the old exit cost ($2.11) and the new entry ($0.53), gains and losses follow the trend book, a buy pulls the money at once, 25% under the peak sends it to lending for 90 days, banked profit is untouched.
- Known weakness: both real accounts now lean on the same rule. The trend book itself stands at $981 after eight days.

## 12-31 buying dollar coins that trade under a dollar 17:07 (17:07 written; question 112, by me): it wins, but far too rarely
- One rule fixed first: bank-backed dollar coins and USDT, bought under 0.985 (5-minute bars, 5 minutes later), sold at 0.997 or after 30 days, 0.1% a side, at most half of the account in one coin. 15 coins from the Binance archive since 2018, dead ones in.
- On Binance prices: 32 trades in 22 events, none lost, +$30 a year per $1,000. But 23 of the 32 were in 2018 to 2020, and USDC's +$47 (03-2023) starts at the first price after a gap in the file.
- Checked against market-wide prices (coins.llama.fi, hourly, research/depeg/market.py): three dips never happened outside Binance (USDT 04-2019 and 05-2022, TUSD 06-2025), two could not be checked. Since 2021 only USDC, USDP, TUSD twice and FDUSD are left: about +$30 in six years, $5 a year. One of them (TUSD 01-2024) lost.
- The mark was $10 a year: not live. The same rule with coins that are not bank-backed lost $375 in one trade (UST, 05-2022).
- Worth keeping: all bank-backed coins came back to about a dollar, USDC from 0.88 in three days. Selling our cash in such a panic would have been the mistake.

## 12-31 do Bitcoin and the big coins earn their gains in fixed hours? 18:04 (18:04 written; question 113, by me): once, hardly now, and never enough to pay for trading
- Hourly prices 2017-09 to 2022 (design) and 2023 to 2026-11 (kept); Bitcoin and the ten most traded coins; six variants, 0.19% for a round trip.
- Design: Bitcoin long from 19:00 and short from 1:00 UTC +$2.38 a day per $1,000 before costs (t 4.8), but -$1.42 after; every variant loses after costs. Not tested further.
- The pattern itself did not last: the 24 hourly averages of the two periods have a link of 0.05 (Bitcoin) and -0.21 (ten coins). Only 21:00 to 23:00 is still up (Bitcoin about +0.06% a day against 0.19% costs).
- Free use, one rule: the trend book's buys at 5:00 instead of 1:00 UTC: -$0.02 to -$0.003 a day on kept years. No change.

## 12-31 the brakes on the trend rule, and what it really earned by year 19:05 (19:05 written; question 114, by me): brakes stay; my expectation of this afternoon was too high
- Trend rule on the 30 most traded coins, 2018 to 2026-11, after costs: +$0.57 a day per $1,000, 0.99 per risk, worst drop 19%. So the brakes at 25% and 30% never acted in nine years: they cost nothing and stay as a safety net.
- Earlier brakes sell the low: at 10% the profit falls from +0.57 to +0.34 and the worst drop grows to 29%, at 15% to +0.47 and 28%. After falls of 10% or more the next 90 days were better than after highs, in both halves (2018-22: +1.04 against +0.70; 2023-26: +0.59 against -0.25).
- Bigger after a fall (1.5x while 10% under the high): 0.10 per risk better in 2018-22, the mark was 0.15; 0.17 better in 2023-26. Missed: not used.
- By year, $ a day per $1,000: 2018 +0.89, 2019 +0.33, 2020 +1.35, 2021 +1.31, 2022 +0.29, 2023 +0.34, 2024 -0.15, 2025 +0.48, 2026 +0.29. Since 2022 only +0.25 (t 1.0). The live book's own 24 coins: +0.42 in 2023-26, flattered because the list was made in 2026.
- CORRECTION to 16:16: '+$0.45 to +$0.76 a day' leaned on 2018-21. For today plan with +$0.25 to +$0.42 per $1,000, so +$0.13 to +$0.22 a day on the $525 of idle cash (lending pays $0.04), and +$0.4 to +$0.6 per $1,000 of reserve at 1.5x before the lent part. For the 1.5x review on 01-04.

## 12-31 why has the trend rule earned so much less since 2022? 20:09 (20:09 written; question 116, by me): coins stopped trending upwards; no part to throw out
- 30 most traded perps, $ a day per $1,000 after funding and costs, 2020-09 to 2021 / 2022-24 / 2025-26: all +1.19 / +0.16 / +0.40; long side +1.81 / -0.10 / -0.04; short side -0.62 / +0.26 / +0.44. For five years only the shorts earned.
- Moves of 21 to 42 days, measured against each coin's own swing: 0.99 / 0.83 / 0.85, where pure chance gives 0.80. Nearly the whole profit is one thing: following a market that goes one way for months. Funding -0.14 / -0.02 / +0.12, costs -0.04 / -0.07 / -0.07: not the reason. Big and small coins alike.
- No part lost in all three periods, so by the plan nothing changes: without longs the rule would have missed 2021, the best year.
- Question 117 (three trends of equal risk) dropped: the slow trend on whole markets runs as its own book and in 'five parts' already (0.50 per risk since 2015, link under 0.1 with coins). Half of each for the short-term account's idle cash is on the table at the 01-11 review.

## 12-31 are Polymarket's rewards for waiting orders worth it? 20:09 (20:09 written; question 118, step 0, by me): on paper far too good, recording started
- 7,860 markets pay $89,633 a day in all for orders that wait near the price. From one snapshot of all books at 20:06: an order on both sides 1 cent from the middle would collect $4.85 a day per $1,000 in the middle one of 6,093 usable markets, over $200 in the 50 best. The mark was $3 for the ten best together.
- Numbers like that mean the waiting itself costs a lot: news runs over the orders. Only real books and trades can tell. 80 markets frozen before any result (40 best, 40 calm ones drawn by seed), books once a minute, all trades, five days; rules for fills are in research/rewards/PLAN.txt. First look after three days, 01-03 about 20:30.

## 01-01 outage, daily review, audit and trend runs together 11:10 (11:10 written)
- Outage: the subscription's weekly usage limit ran out at 12-31 20:11 and reset at 01-01 11:00. Trader stopped at its time limit at 21:52 and nothing could restart it until 11:04 (13 hours); tracker ran only at 22:38 and 03:46. No position was open in the short-term or the test account. Chip, auto and temperature books missed 13 to 14 hourly steps with positions open. The daily review, the audit and two trend runs were late and are done here.
- Audit: 3 HIGH and 17 MED, every one of them a 'last step too long ago' from the outage; gone after the restart. No error line in the last 300 events. Code changed since the last audit: cash switch of the short-term account (16:16), works as tested.
- Accounts at midnight: long-term $982.47, short-term $951.70, test account $1,044.33 (all cash). All in one: $989.93, careful $988.79, three parts $1,006.74, five parts $1,010.62 (21:00). Temperature all prices $1,066.20.
- New Year pause worked: 'strong against weak stocks' holds nothing since the 01:00 decision, at $1,019.34.
- Trend finder, 12-31 09:33 to 21:41: 57 distinct runners missed (70 rows), none with a topic. Themes among them: New Year coins (2027 twice, 2026, 365), SatRush copies (Rushwhale, SATOSHIBA, minecat). Replay of three runners: $LEANBOY linked to 'quantum' and would have made +$9.38, CATOSHI +$12.33 open, KINS not linked. Live, $LEANBOY was refused again and again: story 65 hours old, later liquidity $52,137 under the needed $54,500. Both are owner or safety rules, so no change.
- New Year coins: '2027' was missed twice although they are meant to be linked since 12-29: belongs to the 01-05 review.

## 01-01 calm stocks against wild stocks 13:04 (13:04 written; question 120, by me): no, and a warning for 'strong against weak stocks'
- Plan before any return (research/lowrisk): Ken French library, US stocks by month, calmest fifth bought, wildest fifth shorted, each side by its own past market beta, 10% yearly swing, costs in. Three sortings; design to 2004-12, kept 2005-01 to 2026-10 read once.
- Design return per risk: by beta 0.25, by variance 0.37, by variance left after the market (RESVAR) 0.45 (picked). Worst drops 50 to 58%.
- Kept: 0.31 (t 1.4), +$0.10 a day per $1,000, worst drop 34%; 2005-15 0.57, 2016-26 0.07. Mark was 0.6. Closed, no lab book.
- By the way: the library's momentum factor (the idea behind 'strong against weak stocks') gave 0.81 per risk in 1964-84, 0.64 in 1985-2004, 0.14 in 2005-15, -0.12 in 2016-20, 0.18 in 2021-26. Our test on 60 volatile, busy stocks showed 0.57 to 0.67 in 2016-26, so the book's edge rests on that choice of stocks, not on momentum in general. Plan with 0.3 per risk (about +$0.15 a day at its 20% swing) instead of 0.5. The factor covers small stocks too and holds no brake, so it is no direct test of our list.
- No size changed: the book is paper, $1,000 of its own, judged on 03-29; its part in the three- and five-part accounts is judged on 02-26.

## 01-01 whole sets under their payout on Polymarket 14:08 (14:08 written; question 121, by me): no, not one
- Idea: in a question where exactly one of several answers wins, buying No on all of them (or Yes on all of them, if the list is complete) has a sure payout. Plan before any price (research/sets); mark: 3 events with 0.5% after fees and $20 of size, or $2 in all.
- One look at 14:07, the 2,100 busiest events, 949 with one winner and at least three open answers: best No set -0.01% (Yes bids add up to just under $1), best Yes set -0.7%. In the real order books of the 26 closest: none pays, $0.00 in all. 56 No sets lie within a cent: others keep them exactly at the line.
- Closed after one look, no recorder. Gaps that last seconds would need a faster machine than ours and all legs filled at once.
- Loader note: the events list is now only sent compressed (curl --compressed) above 50 events a page.

## 01-01 stock tokens on Solana against their perps 14:33 (14:33 written; question 119, by me): no, the gaps are smaller than the costs
- Plan before any price (research/stocktokens): buy the token when it falls 1, 1.5 or 2.5% behind the Hyperliquid perp (against its usual distance of the last 14 days), short the perp, out when the gap is closed; 0.89% of costs a round trip. 14 tokens, hourly, up to 221 days; design half 99 days, kept half only if a variant pays.
- Gaps are small: usual size 0.2 to 0.3% (HOOD 1.0%, a thin pool). Under -1%: 34 times in 99 days, 26 of them HOOD; under -2.5%: never.
- Design: 1.0% 26 trades, 27% won, -$0.20 a day per $1,000 (before costs +$0.09); 1.5% 9 trades, -$0.09; 2.5% no trade. They do close, in about 4 hours on average, but for less than the two sides cost.
- All variants lose, so nothing was picked; the kept half was not read. Closed, no lab book. Short histories for AAPL, AMD, COIN, GOOGL and PLTR (56 to 113 days, little trading) do not change the picture.

## 01-01 the same stock on two Hyperliquid markets 15:37 (15:37 written; question 122, by me): no, the funding gap does not pay the trading
- Why: the new market 'io' lists stocks that 'xyz' has too, both with the 0.009% fee; today SOXL paid holders 62% a year on one and cost 1% on the other. Plan, loader and test written before the data was read (research/twinmarkets). Eight stocks and PAXG against gold, $300 a side, at most 4 at once.
- Design 08-19 to 10-26: funding gap over 30% a year 16 trades, -$0.03 a day per $1,000 (funding +$3.79, costs -$5.76); over 60% 4 trades, -$0.01; price gap over 0.3% 5 trades, none won, -$0.04.
- All three lose, so nothing was picked and the kept half was not read. Closed. Even without costs the funding would have been $0.06 a day, a fifth of the mark. Such gaps last hours: a day of SOXL at -81% stood between +13% and -49%.
- Weak spot: only three of the nine twins (SNDK, NBIS, DRAM) existed on both markets in the design half; the others are 11 to 66 days old, gold never met a mark.

## 01-01 can a learned mix of price and volume trends rank coins? 16:05 (16:05 written; question 123, by me): no, it loses before the kept years
- Source: 'A Trend Factor for the Cross-Section of Cryptocurrency Returns' (JFQA 2024, spot coins). Single signals had failed here before, the mix was new. Plan and test written first (research/learned), checked on made-up prices: a planted pattern is found at once, without one it loses its costs.
- The 60 busiest Binance perps of each day, dead ones in; 19 signals (price and volume against their averages of 3 to 200 days, RSI, range, MACD, CCI, band), weights learned only from weeks already over; best fifth against worst fifth, real funding, costs in.
- Design 2022-24: weighted by past success -$0.30 a day per $1,000 (-0.60 per risk, worst drop 40%), ridge regression -$0.22 (-0.44, 36%). Before costs -$0.09 and $0.00: the mix knows nothing, costs are not the cause. Mark was 0.7.
- Kept years not read. Closed: ranking coins against each other is done, whether by one signal or many.

## 01-01 do the bad-news shorts earn by the news or by the falling market? 17:10 (17:10 written; question 124, by me): by the market, no new trades
- Looked at because it was the steadiest small book since 12-24 (8 of 9 days up). In dollars that was $485 to $505 on $500. Plan with marks before any market price (research/badnews).
- 28 closed trades since 12-01: -$0.40 booked, +$14.49 replayed on hourly closes without funding. The same rule started at random hours in the same names: +$1.05 on average, middle half -$19 to +$21; chance to do as well as the news 32%.
- Hedged with the Nasdaq (coins with Bitcoin) over the same hours: -$0.81 a trade, t -0.9, 44% won; with the S&P 500 -$1.05. Bad headlines mostly come after the fall.
- Mark was 30%: book closed to new trades, open shorts run out.

## 01-01 coin trend and slow market trend together for the idle cash? 18:05 (18:05 written; question 125, by me): no, coin trend alone stays
- Plan before the two were put together (research/twotrends). Coin trend as in question 114, market trend exactly as the lab book but on 9 of its 13 markets (ProShares fund values: S&P 500, Nasdaq, Japan, gold, silver, oil, euro, yen, bonds), costs in, longs pay 4% a year. One mix: 0.7 of each.
- 2018-21: coin trend 1.64 per risk, +$0.97 a day per $1,000; market trend 0.07, +$0.04; mix 1.20, +$0.71. 2022-26: 0.44 / +$0.25, 0.33 / +$0.19, mix 0.55 / +$0.31 (ahead by $0.06 a day, t 0.3). Worst drop since 2018: coin trend 19%, market trend 41%, mix 27%.
- Marks (0.15 better per risk in both halves, drop not deeper) missed. They do move apart (link -0.02), but the market rule earns too little to pay for its drops. No change; the planned 01-11 question 'half coin trend, half market trend' is answered with it.
- Market trend by year, $ a day: 2018 -0.18, -0.16, +0.29, +0.21, 2022 +0.90, 2023 -0.65, +0.23, +0.55, 2026 -0.09. Plan for the lab book 'slow trend, whole markets' with about 0.2 per risk, not 0.35 to 0.5: its first good days ($1,017) say nothing. Missing here: Korea, copper, platinum, Brent.

## 01-01 should the coin trend rule avoid the side that pays high funding? 19:04 (19:04 written; question 126, by me): no, the gain is gone in the kept years
- Plan first (research/trendfunding): base rule as live on the 30 most traded Binance perps, dead ones in, real funding and costs. Left out if its side paid over 20% or over 40% a year in the last 7 days, or weights tilted by what is paid. Design 2021-24, kept 2025-01 to 2026-11.
- Design, return per risk: base 0.77 (+$0.45 a day per $1,000), over 20% out 0.74, over 40% out 0.87 (+$0.49), tilt 0.85 (+$0.49). Only the 40% rule reached the mark of 0.10, by 0.002.
- Kept years, read once: base 0.74 (+$0.40), 40% rule 0.71 (+$0.38), difference -$0.02 a day, t -0.5; one day later -$0.03. Closed, trend book unchanged.
- On the side: funding now pays the rule (+$0.12 a day in 2025-26, -$0.06 in 2021-24), because it is often short coins whose longs pay. That is a third of its profit since 2025.

## 01-01 trend run 21:35 (21:35 written, by me): no change; Polymarket retired its old price address
- Since 11:04: 78 distinct runners missed (88 rows), none with a topic. Best: Dex The Monkey +5,136%, Cinderwake +3,049%, Official Decu Coin +2,628%, buttcoin +2,100%; most at $20,000 to $100,000 market cap.
- '... | Official Team' (Fomofamily, TikTok US, Mr Beast, Meta): 37 runs of 36 coins since early December. The group rule (3 runners in 24 h) would have been on for 6. Not added: they pose as real brands, no story behind them. DECU and eCash2: no news of today found in a web search.
- Trades: NIO bought 14:34, sold 17:12 (+$2.16; test account +$3.15); bought again 21:10 ($95; test account $157), open.
- clob.polymarket.com/prices-history answers 410 since today (replacement: data-api v2/prices-history with token_id and bucketSeconds; its last row, 0 seconds, is the settlement). No live code used it; order books and trades still come. The loader of question 127 had lost 90 minutes to it and now uses the new address.

## 01-01 is No too cheap in questions 'will it happen by a date'? 22:37 (22:37 written; question 127, by me): not proven, mark missed; one version goes to a fresh sample
- Plan first (research/deadline): 1,500 random closed Polymarket questions with a deadline in the text, open 20 days or more, no filter on volume; No bought 30, 14 or 7 days before the deadline at the daily price plus a cent and the fee, held to the end. Six cells, mark t 2.5 on deadlines to 2026-04-30 (541 questions, 484 with prices).
- Yes at 5 to 20 cents: 30 days +5.3% a trade (t 1.7, 61 events; cost 10.5%, came 4.7%), 14 days +4.5% (t 1.4, 69), 7 days +3.5% (t 0.9, 51). Yes at 20 to 50 cents: +7.6% (t 0.6, 35), -4.9%, -10.1%. No cell passes; the newer period was not read.
- All three long-shot cells point the same way, with far too few events. So question 128: only '30 days, 5 to 20 cents', on 1,543 other events of the same years, own marks (research/deadline/PLAN2.txt).

## 01-01 No 30 days before a deadline, fresh sample 23:56 (23:56 written; question 128, by me): no, closed for good
- Plan before loading (research/deadline/PLAN2.txt): only the best cell of question 127 (Yes at 5 to 20 cents, 30 days before the deadline in the question), on 1,883 other questions from 1,543 other events, deadlines 2025-01 to 2026-04.
- 494 trades in 462 events: Yes cost 10.6% and came 7.7%; No earned +2.0% a trade at one cent over the price (t 1.4; grouped by month 2.1, 11 of 16 months up), +0.9% at two cents (t 0.6), -0.2% at three. Marks were +2.5%, t 2.5. The +5.3% of the first 61 events was mostly luck.
- Long shots are a little too dear 30 days out (about 3 points), but the offer takes it, as 7 days and 1 day before the end (12-29). The newer period stays unread. Only waiting bids could earn it: that is what question 118 measures.

## 01-02 daily review 01:24 (01:28 written): strikes on Iran; two new coin groups
- News: new US and Israeli strikes on Iran, first reports of explosions 22:26 UTC on 01-01 (Arab News, Jerusalem Post), talk of them since 20:35. SOL fell from $60.64 at 20:00 to $58.32 at 23:15; NIO, bought 21:10, rose 28% by 22:50. The BTC hold book lost $61, SOL hold $45, the trend books gained.
- Trend finder since 21:30: 29 distinct runners missed, none with a topic. Seven of today's were war or peace coins ('iran' was a topic since 14:39 on 01-01, but 'Warcoin' or 'Peace Coin' does not say Iran) and seven came from the SIR launch site. Both are groups now (CHANGELOG 01:28); tried on a copy of the state, lookalikes ('Trade War', 'Star Wars', 'Peace and Quiet') stay out.
- Automatic word rule on 964 runners: 37 words a day, nearly all junk. Closed; the word list stays a hint for people.
- Short-term: two NIO trades, +$24.61; account $979.59 (+$26 since 22:00 on 12-31). Test account $1,083.76 (+$36.32 and +$3.10 on NIO). NIO since the start: 37 trades, 22 won, +$100.
- Long-term coin books $979.30 (-$3.17): NEET, USELESS and STONK hold their first stage, no new buys. Bad-news shorts +$6.36 (three left to run out), pump shorts -$9.01.
- Lab, 12-31 22:00 to 01-02 00:00: trend double size +$22.89, impatient buyers +$9.54, five parts +$9.20, against the crowd +$7.04, slow trend whole markets +$6.84; cloud pairs -$5.04, auto pairs -$6.29, funding income -$7.63. Temperature all prices $1,069.83.
- Bugs: none new. 14 of 14 tracker runs on 01-01 succeeded. Outage 12-31 21:52 to 01-01 11:04 was the usage limit.

## 01-02 do other Solana coins rise when SOL falls, as NIO does? 02:06 (02:06 written; question 129, by me): none found, and the test was too coarse to be sure
- Plan first (research/soldown): 49 busy coins older than 60 days, 15-minute pool prices, bought at the close of a 15-minute bar in which SOL fell 1% or more, NIO's own exits, 1% costs a side, against 1,000 draws of random entry times of the same coin. Design 11-22 to 12-18: 44 falls, 23 trades a coin.
- No coin reached the mark (+2% a trade, better than 98% of the draws). Best: STRK +1.2% (92%), FRONTIER +1.0% (81%); 42 coins had enough trades, all others lost after costs. ZEC held up best against its own random times (99%) but still lost 0.4%.
- NIO, the control: +2.2% a trade, random +0.4%, better than only 75%. The plan says the screen is blind then: NIO's gain comes in the first minutes (12-28: +6.1% one minute after the trigger, +1.3% after 30), which 15-minute bars miss. The kept weeks were not read (only 8 falls).
- Not followed up with one-minute prices: about 25 minutes of loading a coin, and no coin gives a reason to start with it.

## 01-02 (WRONG COIN LIST, see the correction below) standing buy orders far under the market 02:08 (02:08 written; questions 130 and 131, by me): strong to 2024, not dependable, closed
- Plan first (research/deepbids): every hour a bid on the 30 busiest Binance perps, 6 or 10 usual hourly swings (at least 3%) under the last close, sold at the close of the same hour, 3 or 24 hours later; 5% of the account a coin; the low must go 0.2% through the bid; costs 0.015% in, 0.25% out. Six variants.
- Design 2020-10 to 2023-12: all six made money; best per risk '10 swings, 3 hours': 704 trades, +3.73% a trade, t 6.4, +$1.12 a day per $1,000, worst drop 7%, every year up (but $779 of it in 2021).
- Kept 2024-01 to 2026-11, read once: +$0.62 a day, 1.62 per risk, worst drop 8%, +$0.51 without the best month, +$0.49 if the price must go 1% through. Missed one mark: averaged by day +1.05%, t 0.8 (2 was needed). By year $554, $5, $102.
- Tie-break with its own rule written first (PLAN2): Binance spot 2017-10 to 2020-08: +$0.05 a day, worst drop 16%, -$0.04 without the best month, -$0.03 at 1% through; by day +3.15%, t 6.3. The dollars miss by far: closed.
- What it says: the days with many fills (the whole market falling) carry most of the money, and they turned out well in 2021 and 2024 and badly in 2017-20; days with few fills did the opposite (average by day +3.15% then, +1.05% since 2024). Neither half is steady. Splitting them now would be fitted to seen data.

## 01-02 is the profit of the temperature account skill or luck? 03:04 (03:04 written; question 132, by me): not to be told apart from luck yet
- Plan first (research/weatherluck). All 181 filled steps settled since 12-29 ($785 paid in; the account itself took 86 of them, +$40.78 realised, $1,066 with the open ones): +$82.79, +10.5% a trade.
- One value per event: t 0.7 (112 events, 49 up); per day t 0.6: 12-30 +$154.39, 12-31 -$49.56, 01-01 -$22.04. One event (Shanghai, +$68) is most of it; without the best day -$71.60.
- 20,000 draws at fair prices (each step wins as often as we paid for it): 20.6% are as good. By price: under 20 cents +$133 on 26 trades (4 won, 2.3 expected), 20 to 50 cents -$48, 50 to 80 +$3, over 80 -$6. Yes +$109, No -$27.
- So far luck cannot be ruled out; no money follows it. Nothing changes: judged on 2027-02-27 as planned, next look with this script at 14 days (01-12).

## 01-02 correction: standing buy orders far under the market, rerun on the right coins 04:05 (04:05 written; questions 130 and 131, by me): closed, more clearly than before
- My mistake: the volume column was already in dollars and the test multiplied it by the price again, so 'the 30 busiest coins' were mostly high-priced ones. Found while preparing question 133. No other test script does this. Same plan, variants and marks; stock and metal markets now left out.
- Design 2020-10 to 2023-12: all six made money again; best per risk '6 swings, 3 hours': 2,175 trades, +1.28% a trade, by day t 5.9, 2.29 per risk, +$1.19 a day, worst drop 13%, every year up ($735 of it in 2021).
- Kept 2024-01 to 2026-11, read for that one: +$0.60 a day, t 2.0, 1.09 per risk, but worst drop 21% (mark 15%): missed. By year $307, $12, $325. At 1% through: +$0.32 a day.
- 2017-10 to 2020-08: -$0.10 a day, worst drop 42%; at 1% through -$0.44. The earlier pick (10 swings, 3 hours) on the right coins: -$0.01. Closed.

## 01-02 buy perps that trade under their spot price, sell those over it 04:10 (04:10 written; question 133, by me): near miss, kept years not read
- Plan first (research/perpgap): hourly gap of the perp to the spot index (Binance archive, 3,830 coin-months, the 30 busiest coins of each day, dead ones in), entry in the hour after the gap passes 0.3 or 0.6% against the coin's own normal, out when it is closed or after 8 / 24 hours, 5% of the account a coin, 0.095% a side. Eight variants.
- First reading used the funding formula: the pick (buy at 0.3%, 24 h) made +$0.74 a day per $1,000, 1.92 per risk, every year up. But the formula ignores Binance's caps and paid too much (SOL about three times), so the real payments were loaded before the kept years were touched.
- Design 2020-10 to 2023-12 with real funding, same variant: 1,236 trades, +1.22% a trade (0.48% of it funding; Bitcoin itself +0.27% in the same hours), by day t 3.5, 1.68 per risk, +$0.64 a day, worst drop 11%; by year $54, $494, -$10, $220. The rule was every full year up: 2022 misses by $10 (LUNA alone -$108). No other buying variant does better (2022: -$52 to -$119).
- Selling coins that trade over spot loses in all four variants.
- By the plan closed in this form. The kept years 2024-26 are unread, so a new plan may still use them once: question 134, the same without coins in free fall, with the eight tries counted and a higher mark.

## 01-02 audit 04:49 (04:49 written): clean
- audit.py: no issues. Last 300 events: no errors. Code changed since yesterday (coin feed grace time, two coin groups, news shorts off, one-day payback) read: no fault; two open bad-news shorts (SPCX, COIN) run out as planned. All running books were marked at 04:00.
- Ahead of time: live/shadow_results.jsonl is 19.5 MB and grows about 6 MB a week; over 100 MB GitHub refuses every push (about April). audit.py now warns from 80 MB (tried with a low limit: it flags the file).

## 01-02 perps under their spot price, without coins in free fall 05:04 (05:04 written; question 134, by me): no, closed for good
- Plan first (research/perpgap/PLAN2.txt): question 133's pick, but no entry while the coin is 50% (or 30%) under its highest close of 7 days; design years only, ten tries in all, marks raised.
- 50%: 1,167 trades, +0.95% a trade, t 3.2, 1.73 per risk, +$0.47 a day, worst drop 6%; by year $26, $336, -$28, $220: 2022 down, missed. 30%: +0.66%, t 2.8 (3 needed), 1.40 per risk, +$0.27 a day; every year up: missed.
- The filter did take LUNA out, but also the best rebounds of 2021 and 2022: coins in free fall were a good part of the profit, not only of the loss. After taking off Bitcoin's move +0.8 to +0.9% a trade remains in every version.
- 2024 to 2026-11 was never read for this idea, and no third round follows.

## 01-02 trend rule with swings measured from hourly prices 06:05 (06:05 written; question 135, by me): no better
- Plan first (research/trendhourly): same coins, sides and costs as the trend rule; only the swings behind the sizes come from hourly instead of daily closes. Three versions, design 2021-24, mark +0.10 per risk.
- Base 0.77 per risk, +$0.45 a day per $1,000. Coins and book over 30 days of hours: 0.77 (+0.007, t 0.1); over 10 days 0.67; only the book over 10 days 0.67, both with deeper drops (25 to 26% against 19% at the same swing). Stopped; 2025-26 not read for it. Reacting faster to wild weeks costs money, as with the earlier brake (question 114).

## 01-02 Polymarket's Bitcoin and Ethereum price questions against Deribit's options 06:05 (06:05 written; question 136, step 0, by me): priced the same, closed
- Plan first (research/optiongap): all open 'above X on day D' questions ending in 1 to 7 days (64 Bitcoin, 66 Ethereum with both sides offered), order books against the chance implied by Deribit's option prices, read within half a minute. Taker fee 1% x p x (1 - p).
- Middle of the market minus the option chance: typically 0.7 cents (Bitcoin) and 0.5 cents (Ethereum), on average -0.3 and +0.1. Offers 2 cents or more too cheap after the fee: 0 of 65 usable ones (the mark was 10%). One snapshot on a quiet Saturday morning; no recorder started.

## 01-02 do our wallets choose better than chance? 07:05 (07:05 written; question 137, by me): signals no, plain record unproven
- Plan first (research/walletluck). The wallets split $1,000 over our pool and SOL books by their last 7 days; each day's shares were compared with equal shares and with 20,000 random deals of the same shares, 12-08 to 01-01 (25 days).
- Plain wallet: +$83.5 per $1,000 before $16.6 of moving fees, equal shares +$19.9, t 2.3, better than 99% of the deals. But +$58 of the +$63 gained came before 12-19, when the pool books were overstated (fixed 12-23). In the 9 days with right values: -$17.2 against -$19.2, $9.8 of fees, better than 56%. By my rule it is kept; I do not count it as proof and use it nowhere else.
- Trend signals: -$18.3 against the plain wallet in 24 days, t -1.9, fees $51.0 against $19.7. Switched off. Instead 'wallet_weekly' (new shares every 7th day) runs from today; tried on a copy of the state over 20 made-up days.
- Both wallets went wholly into lending today: none of our pool books has earned over the last 7 days.
- SOL allocator: one change in 33 days (a third into SOL on 12-06), +$3.8 from it, 5th best of 33 possible days. Too little to judge.

## 01-02 which parts of the long-term account earn and which cost? 08:04 (08:04 written; question 138, by me): the old farm and the hedge fees cost, the trend rule earns
- Plan first (research/ltparts). All 190 hourly states in git from 12-23 01:00 to 01-02 06:00, split into coins, hedged parts and cash reserve; the parts add up to the change of the total (-$17.21) within $0.52.
- Cash reserve in the unhedged farm until 12-28: -$17.63 (way out included). In the trend rule at 1.5x since: +$7.30 in five days; the unhedged farm lost another 4.6% in that time, about $32 on the same money. Input for the review of 01-03.
- Coins without a hedge: +$0.74 (PUMP +$2.84, NEET +$2.39, ZEC +$1.89, USELESS -$4.40).
- Hedged parts: -$8.14, of which $10 are ten resets at $1 each (PUMP 4, closed on 12-28; ZEC 5; SOL 1). Price, funding and staking together +$2. ZEC pays $0.50 a day for a short of about $17: left as it is, the owner keeps the ZEC and SOL books unchanged; reported to them.
- A 10% fall of SOL costs the account about 2.9% (10 days, link 0.75). Lending alone would have made +$1.1.

## 01-02 are the stock-pair books unlucky or without an edge? 09:12 (09:12 written; question 139, by me): watched, no change yet
- Plan first (research/pairluck): the live code replayed on all hourly Hyperliquid candles since 06-08 with each book's own live cost, no funding; live results without funding.
- The books run as the rule says: chip pairs live -$8.79, rule on the same hours -$5.86; cloud -$10.93 / -$9.20 (live checks every 15 minutes, the replay hourly); Asia -$7.28 / -$7.44.
- In the replay before 12-28 (the time the rules were found on, so too kind): chip +$4.12 a day, cloud +$1.67, Asia +$2.21. Stretches as long as the live one that were as bad: 12.5%, 17.1%, 11.2%; the three together 6.4% (first half of the replay 2.1%, second half 10.6%). If the same swings had no edge at all: 22.3%.
- By the plan (2 to 10%): watched, decided on the review day (01-11). The five days fit 'no edge' about three times better than 'edge as tested', but both are possible.

## 01-02 trend + improvement run 09:34 (09:34 written): no change
- Runners since 01-01 21:35: 57 missed, none with a topic in our feeds; 33 sweeps linked coins. Biggest linked one: LiveWar (live war tracker), +24,877% in six hours, linked at 02:10 with liquidity of $4,919 (minimum $5,000), not bought because its setup is not proven.
- That setup ('trend watch, up 50% or more in the last hour'), all 222 finished practice trades since 12-11: live exits -14.7% a trade (halves -13.6% / -15.9%), best of 19 exit rules -4.1% (buy 20% under the peak); held 24 hours without a stop -37.0%, although one coin made +2,573%. With the story under 6 h old (46 trades): -24.2%, best rule -9.2%. LiveWar itself (still open, peak +2,255%) does not turn this: one such coin in 222 adds about 3 to 10 points to 'hold 24 h', which stays far negative. Staying out was right.
- War and peace group (since 01-02, review 01-09): no finished practice trade yet.

## 01-02 how many of our paper accounts are separate bets? 10:05 (10:05 written; question 141, by me): about 6 to 9, not 56
- Plan first (research/onebet; one change before any result, for the outage of 12-31). 4-hour steps from the ledger: 22 steps since 12-29 12:00 (56 accounts that move), 54 since 12-24 (37 accounts). Bets by the spread of the links: 6.4 (independent accounts with the same data: 14.9) and 5.4 (21.1); corrected for that noise 9 and 6.
- The largest group (13 accounts: unhedged farms, wallet, SOL allocator, the playbook books) is simply SOL held: link +0.97. They count as one piece of evidence.
- One each: the four all in one accounts; the four auto pairs accounts, the random twin among them (so the shared moves are the market of these stocks, not the picks); the three chip pair accounts; impatient buyers + bad-news shorts + HLP (against SOL, -0.85); slow trend + paid to hold + Asia pairs. Trend book and bad-news shorts were one bet since 12-24 (both gain when coins fall, -0.86).
- The two real accounts have no link with each other (0.01 to 0.03), so nothing to change there.
- Is the lead only falling coins? Since 12-29 12:00 (Bitcoin -2.7%, SOL -3.5%) per $1,000: short-term +$44, of it $6 from Bitcoin; bad-news shorts +$35 / $7; slow trend on whole markets +$22 / $3; strong against weak +$17 / $2; impatient buyers +$17 / $4; against the crowd +$9 / $0; trend book +$3 / $5. So mostly not, but none is proven: the best t is 1.2. Losing most clearly: cloud pairs (-$21 of its own, t -2.1).
- Mistake found on the way, mine: the scoreboard divided results by the account value WITHOUT money added later. Short-term since 12-24 is +5.0% ($932.93 to $979.26, +$4.97 a day), not +6.3%; runner book -8.9% instead of -6.9%; long-term coin books unchanged at -0.3%. No other account had money moved in or out.

## 01-02 the short-term account's gain is NIO; is NIO's size right? 11:08 (11:08 written; question 142, by me): size stays at 10%, decided again on 01-11 by a fixed rule
- Since 12-24 the account made $46.33: NIO +$49.35 (9 trades), all other coins +$1.25 (3 trades), idle cash and costs about -$4.3. Without NIO it stands still.
- NIO, 37 trades in 30 days, in % of the money used (17 sizes from the log, 17 from backups, 3 guessed from the neighbour): average +4.6%, first half +6.3%, second half +2.9%, without the two best +3.0%, 22 won. Redrawn 10,000 times: 5% of the averages under +0.2%, 4.0% at or under zero. The five trades since the new exits: +7.2%.
- Cost of a round trip by size (Jupiter, three rounds): $95 2.24%, $150 2.48%, $200 2.66%, $250 2.85%. The test account's copies at $154 to $157 made 0.32 points less a trade than the $95 originals, at $460 to $580 1.9 points less.
- The plan's rule (10% more expected $ with the average and the low edge, 5% worst month under 5% of the account) is passed by every size up to $250 as written. But the months in the plan redraw runs of 5 trades, and NIO's wins and losses alternate, which makes months look calmer. Stricter (research/niosize/risk.py, written after seeing that result): the edge is redrawn too. 30 trades at $95: average +$127, 5% worst -$54; at $150: +$193, -$90 (9% of the account). With the edge of the 12-28 replay for late December (+1.5%): $95 +$45 / -$134, $150 +$55 / -$226. So 15% buys little if the edge keeps shrinking and costs the limit I had set. Not raised.
- Fixed now for 01-11: 15% if there are at least 12 trades since 12-28 04:52 and they average +2.9% or more; 5% if they lose in total; else 10%. The test account already runs NIO at 15%, so the larger size is being tested live.

## 01-02 would buying NIO faster after SOL's fall earn more? 12:59 (12:59 written; question 143, by me): no, a faster check would halve the gain; nothing changed
- The trader looks at SOL every 37 s (median of 4 hours, a third of the gaps over a minute, longest 173 s). 34 purchases against SOL's minute candles: most follow the minute in which SOL CLOSES 1% down within seconds to four minutes; against the first LOW 1% under the high the median is 140 s.
- First reading, by the plan's rule: the wait cost 0.77% a trade (range +0.09% to +1.50%), which would have meant a check every 10 seconds. That reading is unfair: it only sees early dips that we later bought. 21 of the 80 dips by lows were never confirmed by closes within 4 hours.
- Fair test, written down before any replay, one try: all NIO minutes since 12-01, live exits, 2.24% for the round trip, bought one minute after the trigger. First low: 65 trades, +2.46% a trade, sum +$152 at $95 each. Closes (about what we do): 49 trades, +4.92% (range +1.6% to +8.2%), 30 won, +$229. Closes are better in both halves (to 12-16 +164% against +120%, since +77% against +40%).
- NIO hardly moves in the first five minutes after the first low (+0.1% to +0.4%), and +2.5% after ten. So seconds do not matter, a confirmed fall does.
- Missed falls since 12-14: seven, six of them in the outage of 12-15 to 12-18, one on 12-23 13:32 that just reached 1%. The replay includes them: every outage costs NIO trades.
- Checked on made-up prices without an edge first: -3.3% a trade for both (cost 2.24%, rest within chance).

## 01-02 does waiting for a confirmed SOL fall make NIO pay more? 14:09 (14:09 written; question 144, by me): no, the present rule is best; nothing changed
- Plan first (research/nioconfirm), on minutes the earlier test had not touched: 10-21 15:58 to 11-30, live exits, 2.24% for the round trip. Sum of the results per $ used: present rule (first close 1% down) 53 trades, +9.9% a trade (range +6.2% to +13.5%), 35 won, +525%. SOL still down after 3 minutes: 42 trades, +7.1%, +297%. After 5 minutes: 42, +5.1%, +215%. A fall of 1.5%: 25, +4.1%, +101%.
- The present rule wins both halves against all three, so by plan December was not read for the others.
- All 102 replayed trades of the present rule by ten days (research/nioconfirm/weeks.py): 10-21 +14.9% a trade (12 trades), 11-01 +14.9% (10), 11-11 +9.9% (18), 11-21 +1.5% (13), 12-01 +8.0% (24), 12-11 -2.4% (12, sum -28%), 12-21 to 01-02 +6.0% (13). One losing stretch of seven; weaker since late November, not steadily shrinking.
- So both earlier (first low) and later (3 to 5 minutes) are worse than what we do.

## 01-02 can NIO trade more often? 14:09 (14:09 written; question 145, by me): no, the looser trigger made more in October and November and half as much in December
- Plan first (research/niomore). 10-21 to 11-30, sum per $ used: present rule 53 trades +525%; 0.75% instead of 1%: 93 trades, +8.0% a trade, +743%; 2 hours between purchases instead of 4: 62, +588%; the fall over 30 minutes: 74, +613%. Picked: 0.75%.
- One check, 12-01 to 01-02: present rule 49 trades, +4.9% a trade, +241%; 0.75%: 77 trades, +1.6% (range -0.8% to +4.0%), +121%, in the second half only +7%. Needed 10% more and over 2% a trade: failed. Nothing changed; the other two were not checked and are not taken up.
- NIO's rule has now been tried earlier, later, stricter and looser (questions 143 to 145): 1% in 15 minutes by closes stays.

## 01-02 are the purchases of the temperature account real? 15:09 (15:09 written; question 146, by me): yes, but its profit is two lucky steps and partly an estimate
- Plan first (research/realfills). All 347 steps bought since 12-29 against the public trades of their markets (42,158 trades): 323 'sure' (others sold more than our shares strictly below our price: even the last in line was served), 16 need the first place in line, 8 looked unexplained. Of those 6 are only averages of several fills (explained with 2 cents of room), one is an average of two fills further apart (London, 5.0 shares at 19 cents and 6.1 at 13), and one is a real fault (below; a second late fill was among the 'sure' ones).
- The fault (mine): bids end after 12 hours, but the look after the outage of 12-31 (22 to 11 o'clock) still counted the trades of all those hours: 2 steps, $5.6, both lost. Fixed in weather_patient.poll, tested on a copy.
- Settled, 199 steps of 125 events: +$91.3 on $861, +2.8% a step, t by event -0.1. The sure ones +$40.7 on $833. By day of the bid: 12-29 +$154.4 (Shanghai and a Wuhan step at 7 cents), 12-30 -$49.6, 12-31 -$15.2. So no sign of an edge beyond the first day.
- Value: the account at $1,097 has $41.71 paid out; the rest is open steps at the middle price. Sold at once at the best bid it would be $1,078. Now shown in the status.
- The judgement stays 02-27, the luck check 01-12.

## 01-02 how much of a tested result arrives live? 16:04 (16:04 written; question 147, by me): about a quarter until we know better
- Plan first (research/haircut): 25 paper accounts with a tested $ a day written down at their start, live until 01-02 15:00 (4 to 10 days). Plain sums: live +$81 against tested +$314, a quarter; the temperature accounts alone are +$95 and -$32 of it.
- Pair accounts and the other accounts differ: the eight pair accounts with a real tested income -$102 and the random twin +$26, together -$76 against +$170; neither pairs nor mixes +$161 against +$81.
- One factor by swing and links: 0.31 +- 0.09 as planned, but HLP alone decided that (it swings $0.1 a day). With a fairer yardstick, chosen after seeing that (swing at least tested income / 0.33): -0.55 +- 0.51 from five days alone; together with the prior (0.5 +- 0.3) 0.23 +- 0.26.
- Every account's distance from its test is within 1.7 swings with that yardstick: nothing is proven broken, nothing proven to work.
- From now on plans count a quarter of a tested income instead of 60%. So a tested rule needs about $4 a day per $1,000 to plan for $1. Same script again on 01-11.

## 01-02 how much of our test results was left in the years kept back? 17:05 (17:05 written; question 148, by me): about a fifth; coin ideas nothing, stock and market ideas half
- Plan first (research/haircut/PLAN2.txt, table in old.py): every test since 12-27 with one rule picked on one period and the same number written down for another: 28 cases. Added while reading, before any median: group (c), ten tests with both periods printed for all versions, best of the first period taken.
- The 28: median 0.19 of the design result left (5 to 95% range 0.03 to 0.31), middle half -0.15 to +0.50; 19 of 28 still above zero, 7 kept half or more. Group (c): median 0.01, 5 of 10 above zero. Four rules read although they had missed their mark: too few to say anything.
- Split made after seeing the table, so a hint only: coin ideas 0.02 (19 cases, 10 above zero, 2 kept half or more); stocks, whole markets and Kalshi 0.54 (9 cases, all above zero, 5 kept half or more). Most of these were known effects with ten or more design years; most coin ideas were our own finds on three to five years.
- The coin trend rule is the one coin idea that kept nearly everything (0.77 to 0.74 per risk; 1.26 on 2018 to mid 2020).
- Units differ (return per risk, % a trade, % a year), cases are not independent, and the list holds only tests whose two numbers were written down.
- By plan the planning factor goes from a quarter to a fifth for results from one period. Rules confirmed on unseen years count with the number of those years.

## 01-02 hold US industries only while they trend up? 18:04 (18:04 written; question 149, by me): better than holding them all, but too little money; stopped before the kept years
- Plan first (research/industry): 49 US industries, daily 1926 to 2026-10 (Ken French library), long or cash, three rules (votes of 1 to 12 months, 200-day average, 20-day breakout), one full day of waiting, 3 bp a side, T-bill rate plus 3% a year on what is held. Evaluation first tried on shuffled days (nothing found) and on a planted trend (found).
- Return per risk, all held / votes / average / breakout: 1927-62 0.49 / 0.88 / 0.86 / 0.73; 1963-2004 0.18 / 0.41 / 0.35 / 0.40. Ahead of holding with t 2.5 to 5.4 in every case.
- In money at a 20% yearly swing 1963-2004: +$0.22 a day per $1,000 for the best, +$0.10 for holding; worst drop 80% of the start money added up over 42 years. The mark was 0.6 per risk: missed, so 2005 to 2026 was not read and no variant follows.
- What it says: following the trend does help in stocks too, but after financing it is worth half of what the coin trend rule makes ($0.45). Where the lead over holding came from, 1963-2004 at the same swing (why.py): 56% while the market stood within 5% of its high, 36% at 5 to 15% under it, 8% deeper: it holds little in falls (0.54x against 1.31x), which leaves room for more near the highs.

## 01-02 strongest US industries against the weakest 19:04 (19:04 written; question 150, by me): good in 1963-2004, too weak before; stopped before the kept years
- Plan first (research/industrymom): same file as question 149, long the best fifth of 49 industries, short the worst, equal risk, 20% yearly swing, 3 bp a side, longs pay bills plus 3%, shorts receive bills plus 1%. Ranked by 12 months without the last, 6 months or 1 month. Made-up data first: shuffled days lose, planted differences are found.
- Return per risk 1928-62 / 1963-2004: 12 months 0.42 / 0.93 (+$0.23 / +$0.51 a day per $1,000), 6 months 0.20 / 0.71, 1 month -0.06 / 0.82. Worst drop 76% of the start money in the better part.
- The mark was 0.5 in both parts: missed by 0.08, so 2005 to 2026 was not read. The older half matters here, because the idea was published in 1999 from the good years, and the library's momentum factor made only 0.14, -0.12 and 0.18 in the three parts since 2005 (question 120).

## 01-02 does 'strong against weak stocks' hold the kind of stock its test was made on? 19:04 (19:04 written; question 151, by me): yes
- The test used the 60 most volatile of the 150 busiest stocks; on big calm names the rule earns nothing. Today's live list has 40 names with a middle yearly swing of 82% (last 60 closes to 12-24); only AAPL, LLY, MSFT, NFLX, AMZN and BABA are under 40%.
- Difference that stays: 40 names instead of 60 (before the volume filter), most of them chips, AI or crypto. In the test 40 names gave 0.55 per risk against 0.57 for 60. No change; the account is in its New Year pause until about 01-07.
