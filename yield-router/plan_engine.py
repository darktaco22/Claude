"""Plan layer for tracker.py: one $1,000 book per coin, plus the funding-gap hedge. Paper only.

Each book (plan.json -> coins):
  - coin with a perp (Hyperliquid): 60% hedged stack (coin + equal short; short profits buy more coin; the hedge comes
    off in thirds as the reversal stages fire), 40% lending reserve.
  - coin without a perp: 100% lending reserve.
  - the reserve earns the live USDC lending rate and buys the coin, unhedged:
      * ladder: each support level (near / mid / deep, from support_levels.py, set when the book opens) buys
        ladder_share of the book when the coin touches it, or when SOL touches SOL's matching level;
      * stages: when a reversal stage fires, 1/3 of what is left above the floor buys the coin.
State: tracker_data/state.json under 'plan'.
"""
import json, os, sys, time, subprocess, urllib.request, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tracker_data')
COST, TRANSFER = 0.001, 1.0
OWNER_FIXED = ('SOL', 'ZEC')      # the owner keeps these books exactly as they are (levels, hedges, sizes)
PERP_COST = 0.00095       # taker 0.045% + slippage 0.05% per $ of short traded
LEV_LO, LEV_HI, LEV_LIQ = 1.5, 3.0, 8.0


def load_plan():
    return json.load(open(os.path.join(HERE, 'plan.json')))


def curl_json(url, body=None):
    cmd = ['curl', '-s', '-m', '60', '-A', 'Mozilla/5.0']
    if body is not None: cmd += ['-H', 'Content-Type: application/json', '-d', json.dumps(body)]
    return json.loads(subprocess.run(cmd + [url], capture_output=True, text=True).stdout)


def fmt(x):
    return f'{x:,.2f}' if x >= 1 else f'{x:.4g}'


# ---------- alerts ----------
def alert(plan, kind, text, sent):
    sent.append(text)
    url = os.environ.get('ALERT_WEBHOOK_URL')
    if not url or kind not in plan.get('alerts', {}).get('on', []): return
    try:
        req = urllib.request.Request(url, data=json.dumps({'content': text, 'text': text}).encode(), headers={'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=20)
    except Exception as e:
        print('alert failed:', e, file=sys.stderr)


# ---------- live inputs ----------
def cached(name, max_age, make):
    f = os.path.join(OUT, name)
    try:
        r = json.load(open(f))
        if time.time() - r.get('ts', 0) < max_age: return r
    except Exception:
        r = None
    try:
        new = make(); new['ts'] = time.time(); os.makedirs(OUT, exist_ok=True); json.dump(new, open(f, 'w')); return new
    except Exception as e:
        print(f'{name}:', e, file=sys.stderr); return r or {}


def lending_rate():
    def make():
        d = curl_json('https://yields.llama.fi/pools')['data']
        pools = [p for p in d if p['chain'] == 'Solana' and p['symbol'] == 'USDC' and p['project'] in ('kamino-lend', 'jupiter-lend')
                 and (p.get('tvlUsd') or 0) > 40e6 and p.get('apy')]
        return dict(apy=statistics.median(p['apy'] for p in pools) / 100, n=len(pools))
    r = cached('lend_rate.json', 12 * 3600, make)
    return r if r.get('apy') else dict(apy=0.05, n=0)


def spot_prices(plan, hl=None):
    """Best-liquidity DexScreener price per coin, guarded against junk quotes (12-05 03:00: ZEC read $13,449,827 and the
    long-term total showed $131,496): a pair must agree within 50% with the median of the coin's pairs, and a coin with a
    perp uses the Hyperliquid price when the DEX price is more than 25% away from it."""
    mints = {s: c['mint'] for s, c in plan['coins'].items()}
    out = {}
    items = list(mints.items())
    for i in range(0, len(items), 30):
        chunk = dict(items[i:i + 30])
        try:
            pairs = curl_json('https://api.dexscreener.com/tokens/v1/solana/' + ','.join(chunk.values()))
        except Exception as e:
            print('dexscreener:', e, file=sys.stderr); continue
        allp = {}
        for p in pairs:
            a = p['baseToken']['address']; liq = (p.get('liquidity') or {}).get('usd', 0)
            if a in chunk.values() and p.get('priceUsd'): allp.setdefault(a, []).append((liq, float(p['priceUsd'])))
        for s_, m in chunk.items():
            if m not in allp: continue
            med = statistics.median(x[1] for x in allp[m])
            ok = [x for x in allp[m] if 0.5 * med <= x[1] <= 1.5 * med] or allp[m]
            out[s_] = max(ok)[1]
    for s_, c in plan['coins'].items():
        k = c.get('perp'); h = (hl or {}).get(k) if k else None
        if s_ in out and h and h.get('px') and abs(out[s_] / h['px'] - 1) > 0.25:
            print(f"spot_prices: {s_} DEX {out[s_]:.6g} vs perp {h['px']:.6g}: using the perp", file=sys.stderr)
            out[s_] = h['px'] / c.get('perp_scale', 1)
    return out


def compute_levels(sym, cfg, price):
    """Near / mid / deep support for one coin (support_levels.banded)."""
    import io, contextlib, support_levels as S
    with contextlib.redirect_stdout(io.StringIO()):
        bars = S.hl_ohlcv(cfg['perp']) if cfg.get('perp') else S.gt_ohlcv(sym, cfg['mint'])
        k = cfg.get('perp_scale', 1) if cfg.get('perp') else 1     # e.g. kBONK = 1,000 BONK
        if k != 1: bars = {d: tuple(x / k for x in b[:4]) + (b[4],) for d, b in bars.items()}
        lv = S.banded(bars, max(bars) + 1, price)
    return [round(c['level'], 10) for c in lv], [c['score'] == 0 for c in lv]


# ---------- reversal stages (shared) ----------
def stage_update(plan, P, notes):
    try:
        b = json.load(open(os.path.join(OUT, 'bottom_now.json')))
    except Exception:
        return 0
    s, r, fd = b['signals'], b['readings'], P['fired']; new = []
    if 'cap' not in fd and (s['MVRV < 1'] or s['Funding capitulation (< -5%/yr)']): fd['cap'] = b['date']; new.append('capitulation')
    if 'infl' not in fd and s['Inflation falling (CPI 6m chg < -1)']: fd['infl'] = b['date']; new.append('inflation clearly falling')
    if 'reclaim' not in fd and 'cap' in fd and b['price'] > r['ma200d'] and r.get('below_days_prev', 0) >= 30:
        fd['reclaim'] = b['date']; new.append('BTC back above its 200-day average')
    for n in new:
        alert(plan, 'stage', f"[plan] Reversal stage fired: {n} ({len(fd)}/3). Hedges drop to {1 - len(fd) / 3:.0%}; reserves buy 1/3.", notes)
    return len(new)


# ---------- books ----------
def open_book(plan, sym, cfg, hl, spot, t):
    d = plan['defaults']; cap = cfg.get('capital') or (plan['capital_total'] * cfg['weight'] if plan.get('capital_total') and cfg.get('weight') else plan['capital_per_coin'])
    px = spot.get(sym) or (hl.get(hl_key(cfg.get('perp')) or '', {}) or {}).get('px')
    if not px: return None
    levels, thin = (cfg['levels'], [False] * len(cfg['levels'])) if cfg.get('levels') else compute_levels(sym, cfg, px)
    B = dict(capital=cap, opened=t, start_px=px, levels=levels, thin=thin, filled=[], spot_units=0.0, spot_cost=0.0,
             reserve=cap * (d['reserve_share_hedged'] if cfg.get('perp') and not cfg.get('no_hedge') else 1.0), interest=0.0, stack=None)
    perp = None if cfg.get('no_hedge') else hl_key(cfg.get('perp'))     # C8
    if perp and perp in hl:
        p = hl[perp]['px']; usd = cap - B['reserve']; coin = usd * 2 / 3 / p * (1 - COST)
        B['stack'] = dict(coin=coin, short=coin, margin=usd / 3, hedge=1.0, last_px=p, liqs=0, moves=0)
    else:
        B['reserve'] = cap
    return B


def hl_key(perp):
    """tracker.py stores Hyperliquid markets under normalized names (kBONK -> BONK)."""
    if perp and perp[:1] == 'k' and perp[1:].isupper(): return perp[1:]
    return perp


CARRY_MOVE = 0.0015 + 0.00045        # pool entry/exit + perp fee when reserve cash moves in or out of the carry book


def buy_spot(B, usd, px, saved=0.0, cost=COST):
    B['spot_units'] += (usd + saved) * (1 - cost) / px; B['spot_cost'] += usd + saved
    o = B['reserve']; B['reserve'] -= usd * (1 + (move_cost(B) if B.get('in_carry') else 0))
    if B.get('owed') and o > 0: B['owed'] *= max(0.0, B['reserve'] / o)     # the loss still to be earned back shrinks with the money     # cash taken out of the carry pool pays the exit cost
    B['saved'] = (B.get('saved') or 0) - saved                                # saved profit sits in lending: no pool exit cost


# owner 12-23: "make the most profit possible, have something that takes profit off that everyday, and then saves that
# profit for the support zones to buy". reserve_vehicle 'unhedged': the reserve earns the unhedged farm's hourly return
# (carry_variants 'unhedged', the best long-run paper book: +26% 12-02..12-22, 10/17 green); every day its gain on the
# reserve is taken off into B['saved'] (USDC lending, never back in the farm); each support-level buy adds the saved
# profit's share (saved / levels still open) on top of the normal ladder amount.
_FARM = {}
# owner 12-28 ("All of the 1, 2, 3s that you had earlier, go ahead and do"): vehicle 'split' = half the reserve follows trend_book (long and
# short the 3-6 week trend of legitimate coins, hourly return, one tracker run later like the farm), half sits in USDC lending. The daily
# profit sweep into 'saved' stays.
# owner 12-28 02:40 ("We must reach higher profitability. Even if it means taking calculated risk"): the reserve carries plan 'reserve_trend' times
# the trend book (1.5 = a 30% yearly swing on the reserve, margin = the 75% not lent) and lends 'reserve_lend' of it. Replay 2020-07..2026-11 on
# $650: $0.59 / $0.55 a day (to 2024 / since) against $0.19 / $0.16 at 0.5 + 0.5; worst drop $198 against $28. If the trend book ever falls
# TREND_BREAK from its high (more than in any test), the exposure goes back to 0.5. TREND_TURN = cost per 1x of exposure moved: 0.095% x 0.75 gross.
TREND_TURN, TREND_BREAK = 0.0007, 0.30
_TREND = {'x': 0.5, 'lend': 0.5}
def split_return(rate, hours, x):       # x = the exposure held while that return was made (the trend book's value comes one run late)
    lend = rate['apy'] / (24 * 365) * hours; r = _TREND.get('ret')      # no fresh trend value: that hour counts later (the base is kept)
    return x * (r or 0) + _TREND['lend'] * lend


def move_cost(B):
    return TREND_TURN * (B.get('tx') or 0.5) if B.get('vehicle') == 'split' else CARRY_MOVE


def farm_return(rate, hours):
    r = _FARM.get('ret')
    return r if r is not None else rate['apy'] / (24 * 365) * hours


def traction(mint):
    """Is attention back on a coin? 24h volume >= 1.5x its 30-day median (main pool, GeckoTerminal daily), close above
    its 7-day average, and holders growing over 24h (Jupiter). Cached hourly per coin."""
    def make():
        d = curl_json(f'https://api.dexscreener.com/tokens/v1/solana/{mint}') or []
        d = [x for x in d if isinstance(x, dict) and (x.get('baseToken') or {}).get('address') == mint]   # lab 12-14 11:03: not another coin's pool
        pool = sorted(d, key=lambda p: -((p.get('liquidity') or {}).get('usd') or 0))[0]['pairAddress']
        C = sorted(curl_json(f'https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/day?limit=40')['data']['attributes']['ohlcv_list'])
        young = len(C) < 8                             # under 8 days old (12-02 ISHOESPEED): hourly bars, last hour vs its own median hour
        if young: C = sorted(curl_json(f'https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/hour?limit=168')['data']['attributes']['ohlcv_list'])
        vols = [c[5] for c in C[:-1]][-30 if not young else -72:]; closes = [c[4] for c in C]
        j = (curl_json(f'https://lite-api.jup.ag/tokens/v2/search?query={mint}') or [{}])[0]
        hc = ((j.get('stats24h') or {}).get('holderChange')) or 0
        if young and len(C) > 2: vols = [c[5] for c in C[:-2]][-72:]; C = C[:-1]; closes = closes[:-1]   # hourly: the last COMPLETED hour (the run is at :00)
        vr = C[-1][5] / statistics.median(vols) if vols and statistics.median(vols) else 0
        above = closes[-1] > sum(closes[-8:-1]) / max(1, len(closes[-8:-1]))
        return dict(vol_ratio=round(vr, 2), above_7d=above, holders_24h=round(hc, 2), ok=bool(vr >= 1.5 and above and hc > 0))
    return cached(f'traction_{mint[:8]}.json', 3600, make) or None


# coin plan bot 12-28: cfg 'trend_gate': 50 (PUMP, JUP) -> support-level and stage buys wait until the coin's last closed day is over its own 50-day
# average, and the coin is sold on the first check after a close under it. None (no fresh candles, too little history) = neither buy nor sell.
# NEET, USELESS and STONK keep the owner's rule (arm at support, buy when attention returns, hold for the bull): no trend gate, no selling.
def trend_up(sym, cfg):
    n = cfg['trend_gate']; today = int(time.time()) // 86400
    def make():
        C = curl_json('https://api.hyperliquid.xyz/info', {"type": "candleSnapshot", "req": {"coin": cfg['perp'], "interval": "1d", "startTime": (today - n - 15) * 86400000, "endTime": today * 86400000}})
        c = {x['t'] // 86400000: float(x['c']) for x in C if x['t'] // 86400000 < today}; last = sorted(c)[-n:]
        if len(last) < n or last[-1] < today - 1: raise ValueError(f'{sym}: {len(last)} closed days, last {last[-1:]}')
        return dict(day=last[-1], close=c[last[-1]], ma=sum(c[k] for k in last) / n)
    r = cached(f'trend_{sym}.json', 3 * 3600, make)
    return r['close'] > r['ma'] if r.get('ma') and r.get('day', 0) >= today - 2 else None


def sell_spot(B, px, cost):
    usd = B['spot_units'] * px * (1 - cost); B['reserve'] += usd * (1 - (move_cost(B) if B.get('in_carry') else 0)); B['banked_pl'] = B.get('banked_pl', 0) + usd - B['spot_cost']
    B['spot_units'] = 0.0; B['spot_cost'] = 0.0; return usd


def close_stack(B, p, cost):
    """Sell the hedged coin, close the short, everything back to the cash reserve."""
    st = B['stack']; usd = st['coin'] * p * (1 - cost) + st['margin'] - st['short'] * p * PERP_COST
    B['reserve'] += usd * (1 - (move_cost(B) if B.get('in_carry') else 0)); B['stack'] = None; return usd


_CARRY = {}


def carry_return(rate, hours):
    """The carry book's return over its last hourly run (its own switching costs included), else lending."""
    r = _CARRY.get('ret')
    return r if r is not None else rate['apy'] / (24 * 365) * hours


def update_book(plan, P, sym, cfg, B, hl, spot, rate, hours, new_stages, notes):
    d = plan['defaults']; px = spot.get(sym); cost = cfg.get('spot_cost', COST); tg = cfg.get('trend_gate') if cfg.get('perp') else None
    B['stage_due'] = B.get('stage_due', 0) + new_stages        # a stage that fires without a price (or against the coin's trend) is bought later, not lost
    perp = hl_key(cfg.get('perp')); st = B['stack']
    if st and cfg.get('no_hedge') and perp in hl:              # small books hold no hedged part
        st['margin'] += -st['short'] * (hl[perp]['px'] - st['last_px'])
        notes.append(f"[plan] {sym}: hedged part closed into cash, ${close_stack(B, hl[perp]['px'], cost):,.2f}"); st = None
    # reserve interest
    veh = plan.get('reserve_vehicle')                 # owner 12-02: 'carry' (hedged pool fees); owner 12-23: 'unhedged' (unhedged farm)
    pooled = veh in ('carry', 'unhedged', 'split')
    held = (B.get('tx') or 0.5) if B.get('in_carry') and B.get('vehicle') == 'split' else 0.0     # exposure since the last run; a change made now earns from now on
    if pooled and (not B.get('in_carry') or B.get('vehicle', 'carry') != veh):
        c = B['reserve'] * ((move_cost(B) if B.get('in_carry') else 0) + (TREND_TURN * _TREND['x'] if veh == 'split' else CARRY_MOVE))   # leave the old vehicle, enter the new one
        B['reserve'] -= c; B['interest'] -= c; B['in_carry'] = True; B['vehicle'] = veh; B['tx'] = _TREND['x'] if veh == 'split' else None
    elif veh == 'split' and (B.get('tx') or 0.5) != _TREND['x']:   # owner 12-28: exposure changed, pay for the extra trades
        c = B['reserve'] * TREND_TURN * abs(_TREND['x'] - (B.get('tx') or 0.5)); B['reserve'] -= c; B['interest'] -= c; B['tx'] = _TREND['x']
    elif not pooled and B.get('in_carry'):
        c = B['reserve'] * move_cost(B); B['reserve'] -= c; B['interest'] -= c; B['in_carry'] = False; B['vehicle'] = None
    day = time.strftime('%Y-%m-%d', time.gmtime(P['last_t']))
    if B.get('sweep_day') != day:                     # owner 12-23: take the day's farm profit off, save it for the support levels
        dg = B.get('day_gain') or 0                   # 12-28: only real profit is taken off: earlier losses ('owed') are earned back first. Skimming
        p = min(max(0.0, dg - (B.get('owed') or 0)) if veh == 'split' else dg, B['reserve'])   # every up day halved the replay's profit
        if veh == 'split': B['owed'] = max(0.0, (B.get('owed') or 0) - dg)
        if B.get('sweep_day') and p > 0.005:
            B['reserve'] -= p; B['saved'] = (B.get('saved') or 0) + p * (1 - move_cost(B)); B['swept'] = (B.get('swept') or 0) + p
            P['swept'] = P.get('swept', 0) + p
        B['sweep_day'] = day; B['day_gain'] = 0.0
    if hours:
        r = carry_return(rate, hours) if veh == 'carry' else farm_return(rate, hours) if veh == 'unhedged' else split_return(rate, hours, B.get('txp', held)) if veh == 'split' else rate['apy'] / (24 * 365) * hours
        if veh == 'split': B['txp'] = held
        g = B['reserve'] * r; B['reserve'] += g; B['interest'] += g
        if veh in ('unhedged', 'split'): B['day_gain'] = (B.get('day_gain') or 0) + g
        if B.get('saved'):
            g = B['saved'] * rate['apy'] / (24 * 365) * hours; B['saved'] += g; B['interest'] += g
    # hedged stack
    if st and perp in hl:
        p, f = hl[perp]['px'], hl[perp]['funding_h']
        # check 12-31: a second run in the same hour (hours 0) moved last_px but not the margin, so the short's result on that move was lost
        # ($1.77 since 12-23, 42 such runs in December). The price move always counts; staking and funding count per hour.
        st['coin'] *= (1 + cfg.get('staking_apy', 0) / (24 * 365)) ** hours
        st['margin'] += -st['short'] * (p - st['last_px']) + st['short'] * p * f * hours
        st['last_px'] = p
        want = round(1 - len(P['fired']) / 3, 6)
        if want < st['hedge'] - 1e-6: st['hedge'] = want if want > 1e-3 else 0.0
        if st['short'] > 0 and st['short'] * p / max(st['margin'], 1e-9) > LEV_LIQ:
            st['liqs'] += 1; st['margin'] = 0; st['short'] = 0
            alert(plan, 'liquidation', f"[plan] {sym} short liquidated (paper) at ${fmt(p)}.", notes)
        total = st['coin'] * p + st['margin']; target = st['hedge'] * st['coin']
        lev = st['short'] * p / st['margin'] if st['short'] > 0 and st['margin'] > 0 else 0
        if st['hedge'] > 0 and (lev > LEV_HI or lev < LEV_LO or abs(st['short'] - target) > 0.05 * st['coin']):
            nv = total / (1 + st['hedge'] / 2); delta = nv - st['coin'] * p; m = total - nv - TRANSFER
            if sym not in OWNER_FIXED and (m <= 0 or st['hedge'] * nv / m > LEV_HI * 0.97):   # too small for the $1 fee: the short would still be over 3x, so every hour would pay $1 again
                notes.append(f"[plan] {sym}: hedged part too small for the $1 transfer fee, closed into cash, ${close_stack(B, p, cost):,.2f}"); st = None
        if st is None: pass
        elif st['hedge'] > 0 and (lev > LEV_HI or lev < LEV_LO or abs(st['short'] - target) > 0.05 * st['coin']):
            st['coin'] += (delta - abs(delta) * COST) / p; st['margin'] = total - nv - TRANSFER; st['short'] = st['hedge'] * st['coin']; st['moves'] += 1
        elif st['hedge'] == 0 and (st['margin'] > 1 or st['short'] > 0):
            st['coin'] += max(0, st['margin']) * (1 - COST) / p; st['margin'] = 0; st['short'] = 0
    if not px: return
    old = B.get('seen_px'); B['seen_px'] = px
    if not cfg.get('perp') and old and not 1 / 3 < px / old < 3:    # no perp to check against: a 3x jump in an hour must be seen twice before we trade on it
        notes.append(f"[plan] {sym}: price jumped {fmt(old)} -> {fmt(px)}, no trades until it is confirmed"); return
    up = trend_up(sym, cfg) if tg else None
    if tg and up is False and B['spot_units'] > 0:              # out when the coin's own trend turns; touched levels may buy again at the next upturn
        notes.append(f"[plan] {sym}: closed under its {tg}-day average, sold for ${sell_spot(B, px, cost):,.2f} at ${fmt(px)}")
        for i in B['filled']: B.setdefault('armed', {})[str(i)] = int(time.time())
        B['filled'] = []
    floor = B['capital'] * d['floor_share']
    # stage buys from the reserve
    due = B['stage_due'] if not tg or up else 0
    B['stage_due'] -= due
    for _ in range(due):
        spend = max(0.0, (B['reserve'] - floor) / max(1, 4 - len(P['fired'])))
        if spend >= 5:
            buy_spot(B, spend, px, cost=cost)
            alert(plan, 'reserve', f"[plan] {sym}: stage buy ${spend:,.0f} at ${fmt(px)} (unhedged).", notes)
    # ladder
    sol_levels = (P['books'].get('SOL') or {}).get('levels', [])
    gate = cfg.get('traction_gate')            # narrative coins (NEET): a level only ARMS the buy; it fires once attention returns
    armed = B.setdefault('armed', {})
    tr = traction(cfg['mint']) if gate and cfg.get('mint') else None
    for i, lvl in enumerate(B['levels']):
        if i in B['filled']: continue
        sol_hit = sym != 'SOL' and cfg.get('sol_trigger', True) and i < len(sol_levels) and spot.get('SOL') and spot['SOL'] <= sol_levels[i]
        if gate or tg:
            k = str(i)
            if (px <= lvl or (sol_hit and (tg or px <= lvl * 1.25))) and k not in armed:     # no arm that the next lines would delete at once
                armed[k] = int(time.time())
                alert(plan, 'ladder', f"[plan] {sym}: level {i + 1} armed at ${fmt(px)} ({'its level' if px <= lvl else 'SOL at its level'}); " +
                      (f"buys when its close is over its {tg}-day average." if tg and not gate else
                       f"buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing)" + (f" and its close is over its {tg}-day average." if tg else '.')), notes)
            if k not in armed: continue
            if not tg and (time.time() - armed[k] > 30 * 86400 or px > lvl * 1.25):
                del armed[k]; continue                                # stale: attention never came back near the level
            if gate and not (tr and tr['ok']): continue
            if tg and not up: continue
            del armed[k]
        elif px > lvl and not sol_hit: continue
        usd = max(0.0, min(B['capital'] * d['ladder_share'], B['reserve'] - floor))
        sv = max(0.0, B.get('saved') or 0) / max(1, len(B['levels']) - len(B['filled']))   # owner 12-23: saved profit buys at support
        B['filled'].append(i)
        if usd + sv < 1:
            notes.append(f'{sym} level {fmt(lvl)} hit, reserve at floor'); continue
        buy_spot(B, usd, px, saved=sv, cost=cost)
        why = f"its level ${fmt(lvl)}" if px <= lvl else f"SOL hit ${fmt(sol_levels[i])}"
        if gate and tr: why += f"; attention back: volume {tr['vol_ratio']:.1f}x, holders {tr['holders_24h']:+.1f}% 24h"
        alert(plan, 'ladder', f"[plan] {sym}: ladder buy ${usd + sv:,.0f} at ${fmt(px)} ({why})" + (f", incl. ${sv:,.0f} of saved profit" if sv >= 1 else '') + ".", notes)


def book_value(B, sym, cfg, hl, spot):
    v = B['reserve'] + (B.get('saved') or 0) + B['spot_units'] * (spot.get(sym) or 0)
    st = B['stack']
    k = hl_key(cfg.get('perp'))
    if st: v += st['coin'] * (hl[k]['px'] if k in hl else st['last_px']) + st['margin']   # also when Hyperliquid does not answer
    return v


def run(state, snap, gap_equity):
    plan = load_plan(); notes = []
    hl = snap.get('hl', {}); spot = spot_prices(plan, hl); rate = lending_rate()
    P = state.get('plan')
    if P: hold = P.setdefault('last_spot', {}); hold.update(spot)
    if P and plan.get('reset_tag') and P.get('reset_tag') != plan['reset_tag']:    # plan restarted (e.g. new capital): archive the old books
        state.setdefault('plan_archive', {})[P.get('reset_tag') or 'before 2026-12-01 ($1,000 per coin)'] = dict(
            total=P.get('_view', {}).get('total'), started=P.get('started'), ended=snap['t'], events=P.get('events', [])[-50:])
        P = None; notes.append(f"plan restarted: {plan['reset_tag']}")
    if not P or 'books' not in P:
        P = state['plan'] = dict(started=snap['t'], last_t=snap['t'], fired={}, books={}, hist=[], events=[], reset_tag=plan.get('reset_tag'))
    if not P.get('fix_1205'):                         # 12-05 03:00: junk ZEC quote ($13.4M) put a $131,496 total in the history
        P['hist'] = [h for h in P.get('hist', []) if h[1] < 20 * sum(c.get('capital', plan.get('capital_per_coin', 0)) for c in plan['coins'].values())]
        P['fix_1205'] = True
    hours = max(0, min(6, (snap['t'] - P['last_t']) // 3600)); P['last_t'] = snap['t']
    _CARRY['ret'] = (state.get('carry_book') or {}).get('last_ret')   # set by carry_book.run on the previous hour
    U = (state.get('carry_variants') or {}).get('unhedged') or {}       # owner 12-23: the unhedged farm's last hourly return
    uv, prev = U.get('val'), P.get('farm_last')
    fresh = bool(uv and U.get('last_t') and snap['t'] - U['last_t'] < 2 * 3600)
    _FARM['ret'] = (uv / prev - 1) if fresh and prev and abs(uv / prev - 1) < 0.2 else None
    if fresh and hours: P['farm_last'] = uv                         # audit 12-23: a second run in the same hour (hours 0) keeps the base, so no farm return is skipped
    TB = state.get('trend_book') or {}; tv, tp = TB.get('val'), P.get('trend_last')      # owner 12-28: the trend book's last hourly return
    tfresh = bool(tv and TB.get('last_t') and snap['t'] - TB['last_t'] < 2 * 3600)
    _TREND['ret'] = (tv / tp - 1) if tfresh and tp and abs(tv / tp - 1) < 0.5 else None    # was 0.1, which threw away real 10% moves; 50% in one run is a broken number
    if tfresh and (hours or not tp): P['trend_last'] = tv
    if tfresh: P['trend_peak'] = max(P.get('trend_peak') or 0, tv)
    brk = bool(tv and P.get('trend_peak') and tv / P['trend_peak'] - 1 < -TREND_BREAK)
    _TREND.update(x=0.5 if brk else plan.get('reserve_trend', 0.5), lend=0.5 if brk else plan.get('reserve_lend', 0.5))
    if brk and not P.get('trend_broke'): notes.append(f"reserve: trend book {tv / P['trend_peak'] - 1:.0%} from its high, exposure cut to 0.5x")
    P['trend_broke'] = brk
    for sym, cfg in plan['coins'].items():           # open books for new coins (SOL first: alts use its levels)
        if sym not in P['books']:
            try:
                B = open_book(plan, sym, cfg, hl, spot, snap['t'])
            except Exception as e:
                print(f'open {sym}:', e, file=sys.stderr); B = None
            if B:
                P['books'][sym] = B
                notes.append(f"opened {sym} book: ${B['capital']:,.0f}, levels " + ', '.join(fmt(x) for x in B['levels']))
    dep = plan.get('deposits') or {}                 # weekly deposits: split by weight into each book's USDC reserve
    if dep.get('weekly') and P['books'] and snap['t'] - P.get('last_deposit', P['started']) >= 7 * 86400:
        wsum = sum(plan['coins'][s].get('weight', 0) for s in P['books'] if s in plan['coins']) or 1
        for s_, B in P['books'].items():
            add = dep['weekly'] * plan['coins'].get(s_, {}).get('weight', 0) / wsum
            B['reserve'] += add * (1 - (move_cost(B) if B.get('in_carry') else 0)); B['capital'] += add
        P['last_deposit'] = snap['t']; P['deposited'] = P.get('deposited', 0) + dep['weekly']
        notes.append(f"weekly deposit ${dep['weekly']:,.0f} added to the books' USDC reserves (total deposited ${P['deposited']:,.0f})")
    if not P.get('fix_1228x') and P.get('trend_last'):   # bughunt 12-28: trend gains credited before the reserves were in the trend book ($3.62)
        for s_, e in {'SOL': 1.1342, 'NEET': 0.6344, 'ZEC': 0.4727, 'USELESS': 0.4482, 'PUMP': 0.3403, 'JUP': 0.3403, 'STONK': 0.2507}.items():
            if s_ in P['books']: B = P['books'][s_]; B['reserve'] -= e; B['interest'] -= e; B['day_gain'] = (B.get('day_gain') or 0) - e
        P['fix_1228x'] = True; notes.append('[plan] corrected: $3.62 of trend gains from before the reserves were in the trend book taken out')
    if not P.get('fix_1231') and str(P.get('resize_tag')).startswith('2026-12-22'):    # check 12-31: the shorts' results lost in second runs of an hour since the 12-23 reset
        for s_, e in {'SOL': 0.8478, 'ZEC': 0.3852, 'PUMP': 0.2985, 'JUP': 0.2377}.items():
            B = P['books'].get(s_)
            if B and B.get('stack') and B['stack'].get('short'): B['stack']['margin'] += e
            elif B: B['reserve'] += e
        P['fix_1231'] = True; notes.append('[plan] corrected: $1.77 of hedge results lost in second runs of an hour put back')
    new = stage_update(plan, P, notes)
    for sym, B in P['books'].items():
        cfg = plan['coins'].get(sym)
        if cfg: update_book(plan, P, sym, cfg, B, hl, spot, rate, hours, new, notes)
    P.setdefault('last_spot', {}).update(spot); val_px = P['last_spot']   # no answer from DexScreener = the last known price, never $0
    vals = {s: book_value(B, s, plan['coins'].get(s, {}), hl, val_px) for s, B in P['books'].items()}
    gap_equity = gap_equity if plan.get('gap_hedge_capital') else 0.0   # the funding-gap hedge is off at real size
    total = sum(vals.values()) + gap_equity
    rz = plan.get('resize') or {}                     # owner 12-22: "the longterm trader shouldn't have 2000 in its account. Only 1,000"
    if rz.get('to') and rz.get('tag') and P.get('resize_tag') != rz['tag'] and total > rz['to']:
        f = rz['to'] / total; life = total - sum(B['capital'] for B in P['books'].values()); w = total - rz['to']
        for B in P['books'].values():                 # every coin book keeps its weight, levels and rules; only the size changes
            for k in ('capital', 'spot_units', 'spot_cost', 'reserve', 'interest', 'saved', 'day_gain', 'owed', 'swept'): B[k] = (B.get(k) or 0) * f
            if B.get('stack'):
                for k in ('coin', 'short', 'margin'): B['stack'][k] *= f
        P['withdrawn'] = P.get('withdrawn', 0) + w; P['resize_tag'] = rz['tag']
        P.setdefault('resets', []).append(dict(t=snap['t'], before=round(total, 2), after=rz['to'], withdrawn=round(w, 2), life=round(life, 2), tag=rz['tag']))
        notes.append(f"account set to ${rz['to']:,.0f} (owner 12-22): recorded withdrawal ${w:,.2f} from ${total:,.2f}; every coin book scaled x{f:.4f}, rules unchanged")
        vals = {s: book_value(B, s, plan['coins'].get(s, {}), hl, val_px) for s, B in P['books'].items()}
        total = sum(vals.values()) + gap_equity
    P['hist'] = (P['hist'] + [[snap['t'], round(total, 2)] + [round(vals[s], 2) for s in sorted(vals)]])[-24 * 120:]
    P['hist_cols'] = ['t', 'total'] + sorted(vals)
    P['events'] = (P['events'] + [[snap['t'], n] for n in notes])[-300:]
    P['_view'] = dict(spot=spot, rate=rate, vals=vals, total=total, gap=gap_equity)
    return notes


def lines(state, snap):
    P = state.get('plan')
    if not P or 'books' not in P: return ['not started']
    plan = load_plan(); v = P['_view']; hl = snap.get('hl', {})
    cap_total = sum(B['capital'] for B in P['books'].values()) + plan.get('gap_hedge_capital', 0)
    days = max(1e-9, (P['last_t'] - P['started']) / 86400)
    R = (P.get('resets') or [None])[-1]
    if R:                                              # owner 12-22 reset to $1,000: P&L since the reset, plus the lifetime line
        days = max(1e-9, (P['last_t'] - R['t']) / 86400); cap_total = R['after']
    out = [(f"**Total ${v['total']:,.2f}** from ${R['after']:,.0f} at the {time.strftime('%m-%d', time.gmtime(R['t']))} reset (lifetime "
            f"{R['life'] + v['total'] - R['after']:+.2f} net of deposits and the ${P.get('withdrawn', 0):,.2f} withdrawal; {len(P['books'])} coin books by weight" if R else
            f"**Total ${v['total']:,.2f}** from ${cap_total:,.0f} ({len(P['books'])} coin books by weight" + (f", incl. ${P.get('deposited', 0):,.0f} weekly deposits" if P.get('deposited') else ''))
           + (f" + ${plan['gap_hedge_capital']:,.0f} funding-gap hedge" if plan.get('gap_hedge_capital') else '') + ")"
           + (f", avg **${(v['total'] - cap_total) / days:+.2f}/day** over {days:.1f} days." if days >= 1 else f". {days * 24:.0f} hours in.")
           + f" Lending rate {v['rate']['apy'] * 100:.2f}%. Reversal stages fired: {len(P['fired'])}/3"
           + (f" ({', '.join(f'{k} {d}' for k, d in P['fired'].items())})." if P['fired'] else '.'), '',
           '| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |', '|---|---|---|---|---|---|---|']
    for sym, B in P['books'].items():
        cfg = plan['coins'].get(sym, {}); px = v['spot'].get(sym); st = B['stack']
        hold = []
        if st: hold.append(f"{st['coin']:.4g} hedged {st['hedge']:.0%}")
        if B['spot_units']: hold.append(f"{B['spot_units']:.4g} unhedged (cost ${B['spot_cost']:,.0f})")
        naive = B['capital'] / B['start_px'] * px if px else 0
        lv = ', '.join(f"{'✓' if i in B['filled'] else ''}{fmt(l)}{'*' if B['thin'][i] else ''}" + (f" ({(l / px - 1) * 100:+.0f}%)" if px and i not in B['filled'] else '')
                       for i, l in enumerate(B['levels']))
        out.append(f"| {sym} | ${v['vals'].get(sym, 0):,.2f} | ${naive:,.2f} | ${fmt(px) if px else '?'} (${fmt(B['start_px'])}) | "
                   f"{'; '.join(hold) or 'none yet'} | ${B['reserve']:,.2f}" + (f" + ${B['saved']:,.2f} saved" if B.get('saved') else '') + f" | {lv} |")
    if plan.get('reserve_vehicle') == 'unhedged':
        out += ['', f"Reserve cash earns the unhedged farm (owner 12-23); each day's farm profit is taken off into 'saved' (USDC lending): "
                    f"${sum(B.get('saved') or 0 for B in P['books'].values()):,.2f} saved now, ${P.get('swept', 0):,.2f} taken off so far. "
                    "Each support-level buy adds the saved profit's share (saved / levels still open) to the normal ladder amount."]
    if plan.get('reserve_vehicle') == 'split':
        out += ['', "Reserve cash (owner 12-28, calculated risk): "
                    f"{_TREND['x']:g}x the trend book (long and short the 3-6 week trend of legitimate coins), {_TREND['lend']:.0%} in USDC lending. Real profit (above earlier losses) is taken off every day into 'saved' (lending) for the support levels: ${sum(B.get('saved') or 0 for B in P['books'].values()):,.2f} saved now, ${P.get('swept', 0):,.2f} taken off so far."]
    out += ['', "'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. "
                "Alts' level i also fires when SOL touches SOL's level i."]
    ev = P['events'][-10:]
    if ev:
        from datetime import datetime, timezone
        out += ['', '**Recent events:**', ''] + [f"- {datetime.fromtimestamp(t, timezone.utc):%m-%d %H:00} {n}" for t, n in ev]
    return out


def watchlist():
    def make():
        import io, contextlib, resilience_screen as R
        with contextlib.redirect_stdout(io.StringIO()): R.main()
        return dict(rows=json.load(open(os.path.join(HERE, 'data', 'screen.json'))))
    return cached('screen.json', 20 * 3600, make).get('rows', [])


def watch_lines():
    w = watchlist()
    if not w: return ['unavailable']
    pct = lambda x: f'{x * 100:+.0f}%' if x is not None else '-'
    out = ['Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.', '',
           '| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |', '|---|---|---|---|---|---|---|---|']
    for o in w:
        out.append(f"| {o['sym']} | {o['price']:.4g} | {pct(o['r180'])} | {pct(o['r90'])} | {pct(o['from_high'])} | "
                   f"{'$%.1fM' % (o['rev30'] / 1e6) if o.get('rev30') else '-'} | {'yes' if o['perp'] else 'no'} | {o['score']:+.1f} |")
    return out


def support_lines(state=None):
    """Today's near/mid/deep support for every book (the books' ladder levels stay as set when they opened)."""
    plan = load_plan()
    def make():
        rows = {}
        spot = spot_prices(plan)
        for sym, cfg in plan['coins'].items():
            if sym not in spot: continue
            try:
                lv, thin = compute_levels(sym, cfg, spot[sym]); rows[sym] = dict(price=spot[sym], levels=lv, thin=thin)
            except Exception as e:
                print(f'support {sym}:', e, file=sys.stderr)
        return dict(rows=rows)
    s = cached('supports.json', 20 * 3600, make).get('rows', {})
    if not s: return ['unavailable']
    out = ['Recomputed daily (support_levels.py). Since 2023 support held clearly better than random levels for BTC and ZEC, '
           'a little for PYTH, and not for SOL, JUP or PUMP: treat these as buy zones, not floors.', '',
           '| Coin | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) |', '|---|---|---|---|---|']
    for sym, r in s.items():
        out.append(f"| {sym} | {fmt(r['price'])} | " + ' | '.join(f"{fmt(l)} ({(l / r['price'] - 1) * 100:+.0f}%){'*' if t else ''}" for l, t in zip(r['levels'], r['thin'])) + ' |')
    return out
