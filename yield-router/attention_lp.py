"""Paper 'attention LP' book, run hourly by tracker.py: earn pool fees on an asset while attention (and trading
volume) is high. First case: ANT (Anthropic - Backpack Securities, tokenized Anthropic stock) while Anthropic trends.

$1,000 each, followed side by side from the same start:
  lp        $1,000 in the ANT-USDC Meteora DLMM pool. Value = $1,000 x sqrt(price / entry price) (constant-product
            approximation: half the price exposure, impermanent loss built in) + fees. Fees per hour = the pool's real
            fees over the last hours (Meteora data API) x our share of the pool (our value / (pool TVL + ours)).
  lp_hedged the same LP + a short of the LP's ANT half on Hyperliquid (xyz:ANT), resized daily: no price exposure;
            pays or earns the real hourly funding (positive funding pays shorts); 0.045% taker fee per resize.
  spot      $1,000 of ANT held.
Exit rule for the LP books: when the pool's 24h volume falls below 2x its TVL (attention gone), the LP books go to
USDC lending at the live rate. Paper only.
"""
import json, os, time, subprocess, math

TARGETS = {'ANT': dict(pool='3p56hq3LRGtzREyEqfr7RxTt9v4UHiTezY6YLpw4kM3E', perp='xyz:ANT', dex='xyz', topic='anthropic')}
CAP, EXIT_TURNOVER, TAKER = 1000.0, 2.0, 0.00045


def _post(body):
    try: return json.loads(subprocess.run(['curl', '-s', '-m', '30', '-H', 'Content-Type: application/json', '-d', json.dumps(body),
                                           'https://api.hyperliquid.xyz/info'], capture_output=True, text=True).stdout)
    except Exception: return None


def pool(addr):
    try: return json.loads(subprocess.run(['curl', '-s', '-m', '30', f'https://dlmm.datapi.meteora.ag/pools/{addr}'], capture_output=True, text=True).stdout)
    except Exception: return None


def perp(name, dex):
    d = _post({"type": "metaAndAssetCtxs", "dex": dex})
    try:
        for a, c in zip(d[0]['universe'], d[1]):
            if a['name'] == name: return dict(px=float(c['markPx']), funding_h=float(c['funding']))
    except Exception: pass
    return None


def run(state, lend_apy):
    B = state.setdefault('attention_lp', {}); notes = []
    now = int(time.time()) // 3600 * 3600
    for sym, T in TARGETS.items():
        P = pool(T['pool']); H = perp(T['perp'], T['dex'])
        if not P or not P.get('tvl'): continue
        px = float(P['current_price']); tvl = float(P['tvl']); vol24 = float((P.get('volume') or {}).get('24h') or 0)
        fees4 = float((P.get('fees') or {}).get('4h') or 0); turnover = vol24 / tvl if tvl else 0
        b = B.get(sym)
        if not b:
            b = B[sym] = dict(start=now, last_t=now, entry=px, last_px=px, lp=dict(val=CAP, fees=0.0, out=False), spot=dict(units=CAP / px),
                              hedged=dict(val=CAP, fees=0.0, funding=0.0, short=CAP / 2 / px, out=False), log=[])
            notes.append(f"[attention LP] opened {sym} books at ${px:.2f}: pool TVL ${tvl:,.0f}, 24h volume {turnover:.1f}x TVL")
            continue
        hours = max(0, min(6, (now - b['last_t']) // 3600))
        if not hours: continue
        r = math.sqrt(px / b['last_px'])                      # LP value moves with sqrt(price)
        for k in ('lp', 'hedged'):
            x = b[k]
            if x['out']: x['val'] *= (1 + lend_apy / 8760) ** hours; continue
            x['val'] *= r
            f = fees4 / 4 * hours * x['val'] / (tvl + x['val']); x['val'] += f; x['fees'] += f
        h = b['hedged']
        if not h['out'] and H:
            pnl = -h['short'] * (px - b['last_px']) + h['short'] * px * H['funding_h'] * hours
            h['val'] += pnl; h['funding'] += h['short'] * px * H['funding_h'] * hours
            if now - b.get('resized', b['start']) >= 86400:          # daily: short = the LP's ANT half
                new = h['val'] / 2 / px; h['val'] -= abs(new - h['short']) * px * TAKER; h['short'] = new; b['resized'] = now
        if turnover < EXIT_TURNOVER:
            for k in ('lp', 'hedged'):
                if not b[k]['out']:
                    b[k]['out'] = True; notes.append(f"[attention LP] {sym} {k}: 24h volume {turnover:.1f}x TVL < {EXIT_TURNOVER}x, attention gone: moved to USDC lending")
        b['last_t'], b['last_px'] = now, px
        b['log'] = (b['log'] + [dict(t=now, px=px, tvl=round(tvl), turnover=round(turnover, 2), fees4=round(fees4, 2),
                                     lp=round(b['lp']['val'], 2), hedged=round(h['val'], 2), spot=round(b['spot']['units'] * px, 2),
                                     funding_h=H and H['funding_h'])])[-24 * 30:]
    return notes


def lines(state):
    B = state.get('attention_lp') or {}
    if not B: return ['Not started yet.']
    L = ['Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + '
         'real pool fees x our share; hedged = LP + short of its ANT half on Hyperliquid (real funding). LP books exit to lending '
         'when 24h volume < 2x pool TVL.', '', '| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |', '|---|---|---|---|---|---|---|---|']
    for sym, b in B.items():
        e = b['log'][-1] if b['log'] else dict(px=b['entry'], turnover=0)
        L.append(f"| {sym} | {time.strftime('%m-%d %H:00', time.gmtime(b['start']))} | ${b['entry']:.2f} -> ${b['last_px']:.2f} | "
                 f"${b['lp']['val']:,.2f}{' (out)' if b['lp']['out'] else ''} | ${b['hedged']['val']:,.2f}{' (out)' if b['hedged']['out'] else ''} | "
                 f"${b['spot']['units'] * b['last_px']:,.2f} | ${b['lp']['fees']:,.2f} / ${b['hedged']['fees']:,.2f} (funding ${b['hedged']['funding']:+,.2f}) | {e.get('turnover', 0):.1f}x |")
    return L
