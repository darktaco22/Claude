"""Paper 'bad news short' sleeve, run hourly by tracker.py (owner: bearish news could make money on a short perp).

History (longterm_allocator data, GDELT tone and volume): Bitcoin showed no edge after bad-news days; SOL fell a
median -3.2% over the next 3 days (down 70% of the time) when bad tone came with 2x news volume (37 days, a handful
of episodes). So this is measured as a paper sleeve first; it trades only for real after ~20 signals say it pays.

Trigger: a trend-finder topic with negative tone (more negative than positive words), corroborated (score >= 10: several
source families), that names an asset with a Hyperliquid perp: crypto (main perps) or a tokenized stock (xyz:).
Trade: $100 short at 1x; stop if price rises 8% (stocks) / 12% (crypto); take profit at -10%; 72 hours max; real
hourly funding (shorts earn positive funding); 0.045% per side. One short per asset per 72h, 5 at a time.
"""
import json, os, time, subprocess, re

SIZE, SLOTS, TARGET, MAX_H, TAKER = 100.0, 5, 0.10, 72, 0.00045
NEW = False      # 01-01 (RESEARCH question 124): no new shorts. 28 trades made -$0.40; random hours in the same names do as well 32% of the time; hedged with the market -$0.81 a trade
STOP = {'stock': 0.08, 'crypto': 0.12}
# names in the news -> Hyperliquid perp
CRYPTO = {'bitcoin': 'BTC', 'btc': 'BTC', 'ethereum': 'ETH', 'ether': 'ETH', 'solana': 'SOL', 'hyperliquid': 'HYPE', 'binance': 'BNB',
          'ripple': 'XRP', 'xrp': 'XRP', 'dogecoin': 'DOGE', 'cardano': 'ADA', 'chainlink': 'LINK', 'zcash': 'ZEC', 'tron': 'TRX',
          'jupiter': 'JUP', 'pump.fun': 'PUMP', 'pumpfun': 'PUMP', 'aave': 'AAVE', 'uniswap': 'UNI', 'avalanche': 'AVAX', 'sui': 'SUI',
          'world liberty': 'WLFI', 'wlfi': 'WLFI', 'ethena': 'ENA', 'lido': 'LDO', 'polkadot': 'DOT', 'litecoin': 'LTC', 'near protocol': 'NEAR'}
STOCKS = {'nvidia': 'NVDA', 'tesla': 'TSLA', 'apple': 'AAPL', 'microsoft': 'MSFT', 'amazon': 'AMZN', 'google': 'GOOGL', 'alphabet': 'GOOGL',
          'meta platforms': 'META', 'facebook': 'META', 'anthropic': 'ANT', 'spacex': 'SPCX', 'netflix': 'NFLX', 'palantir': 'PLTR', 'amd': 'AMD',
          'intel': 'INTC', 'oracle': 'ORCL', 'coinbase': 'COIN', 'robinhood': 'HOOD', 'microstrategy': 'MSTR', 'michael saylor': 'MSTR',
          'circle internet': 'CRCL', 'micron': 'MU', 'broadcom': 'AVGO', 'tsmc': 'TSM', 'samsung': 'SMSN', 'sk hynix': 'SKHX', 'alibaba': 'BABA',
          'gamestop': 'GME', 'reddit': 'RDDT', 'rivian': 'RIVN', 'eli lilly': 'LLY', 'moderna': 'MRNA', 'ibm': 'IBM', 'dell': 'DELL',
          'qualcomm': 'QCOM', 'arm holdings': 'ARM', 'asml': 'ASML', 'softbank': 'SOFTBANK', 'rocket lab': 'RKLB', 'coreweave': 'CRWV', 'nebius': 'NBIS'}


def _post(body):
    try: return json.loads(subprocess.run(['curl', '-s', '-m', '30', '-H', 'Content-Type: application/json', '-d', json.dumps(body),
                                           'https://api.hyperliquid.xyz/info'], capture_output=True, text=True).stdout)
    except Exception: return None


def markets():
    out = {}
    for dex in (None, 'xyz'):
        d = _post(dict(type='metaAndAssetCtxs', **({'dex': dex} if dex else {})))
        try:
            for a, c in zip(d[0]['universe'], d[1]):
                if not a.get('isDelisted'): out[a['name']] = dict(px=float(c['markPx']), funding_h=float(c['funding']))
        except Exception: pass
    return out


def target(topic):
    t = topic.lower()
    for k, v in STOCKS.items():
        if re.search(rf'(?<![a-z]){re.escape(k)}(?![a-z])', t): return f'xyz:{v}', 'stock'
    for k, v in CRYPTO.items():
        if re.search(rf'(?<![a-z]){re.escape(k)}(?![a-z])', t): return v, 'crypto'
    return None, None


def run(state, topics):
    B = state.setdefault('news_short', dict(started=int(time.time()), cash=SIZE * SLOTS, positions={}, trades=[], seen={}, last_t=0))
    now = int(time.time()) // 3600 * 3600; hours = max(0, min(6, (now - B['last_t']) // 3600)) if B['last_t'] else 1
    B['last_t'] = now; notes = []; M = markets()
    for k, p in list(B['positions'].items()):
        m = M.get(k)
        if not m: continue
        px = m['px']; p['funding'] += p['usd'] * m['funding_h'] * hours; p['last'] = px
        up = px / p['entry'] - 1; age = (now - p['t']) / 3600
        why = (f"stop +{STOP[p['kind']] * 100:.0f}%" if up >= STOP[p['kind']] else 'target -10%' if up <= -TARGET else '72h limit' if age >= MAX_H else None)
        if why:
            pnl = -p['usd'] * up + p['funding'] - p['usd'] * TAKER * 2
            B['cash'] += p['usd'] + pnl
            B['trades'].append(dict(asset=k, topic=p['topic'], t_in=p['t'], t_out=now, move=round(up, 4), pnl=round(pnl, 2), why=why))
            del B['positions'][k]; notes.append(f"[news short] closed {k} ({why}): ${pnl:+.2f}")
    for t in topics if NEW else []:
        if not t.get('negative') or (t.get('score') or 0) < 10: continue
        k, kind = target(t['topic'])
        if not k or k not in M or k in B['positions'] or now - B['seen'].get(k, 0) < MAX_H * 3600: continue
        if len(B['positions']) >= SLOTS or B['cash'] < SIZE: break
        B['seen'][k] = now; B['cash'] -= SIZE
        B['positions'][k] = dict(t=now, entry=M[k]['px'], last=M[k]['px'], usd=SIZE, funding=0.0, kind=kind, topic=t['topic'], tone=t.get('tone'))
        notes.append(f"[news short] shorted {k} $100 at {M[k]['px']:.6g}: bad news on '{t['topic']}' ({t.get('tone')}, score {t.get('score')})")
    return notes


def lines(state):
    B = state.get('news_short')
    if not B: return ['Not started yet.']
    tr = B['trades']; won = [t for t in tr if t['pnl'] > 0]
    val = B['cash'] + sum(p['usd'] * (1 - (p['last'] / p['entry'] - 1)) + p['funding'] for p in B['positions'].values())
    L = [f"**${val:,.2f}** from ${SIZE * SLOTS:,.0f} (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns "
         f"negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h." + ("" if NEW else " **No new shorts since 01-01: the news added nothing.**"),
         f"Closed {len(tr)}" + (f", won {len(won)}, P&L ${sum(t['pnl'] for t in tr):+,.2f}" if tr else '') + '.', '']
    for k, p in B['positions'].items():
        L.append(f"- open: {k} short since {time.strftime('%m-%d %H:00', time.gmtime(p['t']))} on '{p['topic']}': {(1 - p['last'] / p['entry']) * 100:+.1f}%")
    for t in tr[-8:]:
        L.append(f"- {t['asset']} on '{t['topic']}': {t['why']}, ${t['pnl']:+.2f}")
    return L
