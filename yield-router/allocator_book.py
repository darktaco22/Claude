"""Paper 'daily allocator' book for SOL, run hourly by tracker.py next to the live SOL book, so both can be compared.

Decision once a day (longterm_allocator.py, 54 start dates on BTC 2018-26 and SOL 2021-26):
  - SOL above BOTH its 50-day and 200-day averages  -> 100% staked SOL (the live plan stays hedged through whole bull
    markets when no bear-market reversal stage fires; releasing the hedge in confirmed uptrends beat the live rule in
    32/54 start dates, median +4.6%, worst start no worse than the live rule's worst)
  - otherwise -> the live plan's mix: 60% hedged stack + 40% USDC reserve, each moving 1/3 into SOL per reversal stage.
  Tested and NOT used (did not add value over the trend release): selling into euphoria (greed >= 80 was followed by
  more gains), buying bad-news dips, staying out while public attention is low, LP pool for the reserve.
News, attention and fear/greed readings are logged with every decision so later rules can be tested on live data.

Sleeves (updated hourly): spot = staked SOL (6%/yr); hedge = 2/3 staked SOL + 1/3 margin short (earns staking on the
coin and the live Hyperliquid funding on the short); lend = live USDC lending rate. 0.2% cost on every dollar moved.
"""
import json, os, time, statistics, subprocess
import short_pumps as SP

CAPITAL, STAKE, MOVE_COST, DAY = 1000.0, 0.06, 0.002, 86400


def daily_closes(coin='SOL', days=260):
    now = int(time.time()) * 1000
    d = SP.post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": now - days * DAY * 1000, "endTime": now}}, timeout=30)
    try: return [float(x['c']) for x in d][:-1]            # closed days only
    except Exception: return []


def get(url, ua='Mozilla/5.0', tries=2):
    for a in range(tries):                                  # Wikimedia and GDELT answer 'too many requests' as plain text
        try: return json.loads(subprocess.run(['curl', '-s', '-m', '30', '-A', ua, url], capture_output=True, text=True).stdout)
        except Exception: time.sleep(8 * (a + 1))
    return None


def readings():
    """Context logged with each decision (not used by the rule yet): fear & greed, attention, news volume and tone."""
    out = {}
    d = get('https://api.alternative.me/fng/?limit=1&format=json')
    try: out['fng'] = int(d['data'][0]['value'])
    except Exception: pass
    end = time.strftime('%Y%m%d', time.gmtime(time.time() - 2 * DAY)); start = time.strftime('%Y%m%d', time.gmtime(time.time() - 400 * DAY))
    w = get(f'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/Solana_%28blockchain_platform%29/daily/{start}/{end}',
            ua='yield-router-research/0.1 (paper research)')
    v = [x['views'] for x in (w or {}).get('items', [])]
    if len(v) > 200: out['attention'] = round(sum(v[-7:]) / 7 / statistics.median(v[:-7]), 2)
    s = time.strftime('%Y%m%d000000', time.gmtime(time.time() - 400 * DAY))
    for mode, key in (('timelinevolraw', 'news'), ('timelinetone', 'tone')):
        time.sleep(6)
        g = get(f'https://api.gdeltproject.org/api/v2/doc/doc?query=solana&mode={mode}&format=json&startdatetime={s}&enddatetime={time.strftime("%Y%m%d000000", time.gmtime())}')
        xs = [x['value'] / x['norm'] if key == 'news' and x.get('norm') else x['value']      # news: share of all coverage
              for x in (((g or {}).get('timeline') or [{}])[0].get('data') or []) if key != 'news' or x.get('norm')]
        if len(xs) > 200:
            if key == 'news': out['news'] = round(sum(xs[-8:-1]) / 7 / max(1e-9, statistics.median(xs[:-8])), 2)
            else: out['tone_7d_vs_90d'] = round(sum(xs[-8:-1]) / 7 - sum(xs[-98:-8]) / 90, 2)
    return out


def target(closes, stages):
    p, ma50, ma200 = closes[-1], sum(closes[-50:]) / 50, sum(closes[-200:]) / 200
    k = min(3, stages) / 3
    if p > ma50 and p > ma200:
        return dict(spot=1.0, hedge=0.0, lend=0.0), f'SOL ${p:.2f} above its 50-day (${ma50:.2f}) and 200-day (${ma200:.2f}) averages: uptrend, hedge off'
    why = f"SOL ${p:.2f} {'below' if p <= ma50 else 'above'} its 50-day (${ma50:.2f}), {'below' if p <= ma200 else 'above'} its 200-day (${ma200:.2f}): live plan mix ({stages}/3 stages)"
    return dict(spot=round(k, 4), hedge=round(0.6 * (1 - k), 4), lend=round(0.4 * (1 - k), 4)), why


def run(state, hl, lend_apy, stages):
    m = hl.get('SOL') or next((v for v in hl.values() if v.get('hl_name') == 'SOL'), None)
    if not m: return []
    px, fh = m['px'], m.get('funding_h', 0.0)
    now = int(time.time()) // 3600 * 3600
    B = state.setdefault('allocator', dict(started=now, val=CAPITAL, mix=None, last_t=now, last_px=px, day=None, log=[]))
    hours = max(0, min(6, (now - B['last_t']) // 3600)); notes = []
    if B['mix']:                                      # check 12-31: also in a second run of the same hour, else that price move is lost
        r = px / B['last_px']
        g = dict(spot=r * (1 + STAKE / 8760) ** hours, hedge=1 + 2 / 3 * (STAKE / 8760 * hours + fh * hours),
                 lend=(1 + lend_apy / 8760) ** hours)
        parts = {k: B['val'] * w * g[k] for k, w in B['mix'].items()}; B['val'] = sum(parts.values())
        B['mix'] = {k: v / B['val'] for k, v in parts.items()}
    B['last_t'], B['last_px'] = now, px
    day = time.strftime('%Y-%m-%d', time.gmtime(now))
    if B['day'] != day:
        C = daily_closes()
        if len(C) >= 200:
            t, why = target(C, stages)
            if not B['mix'] or any(abs(t[k] - B['mix'].get(k, 0)) > 0.02 for k in t):
                moved = sum(abs(t[k] - (B['mix'] or {}).get(k, 0)) for k in t) / 2 * B['val'] if B['mix'] else 0.0
                B['val'] -= moved * MOVE_COST; B['mix'] = dict(t)
                act = f"moved ${moved:,.0f}" if moved else 'opened'
            else:
                act = 'no change'
            R = readings()
            B['log'] = (B['log'] + [dict(day=day, mix=t, why=why, act=act, val=round(B['val'], 2), px=px, readings=R)])[-60:]
            B['day'] = day
            notes.append(f"[allocator] {day}: {act}; {why}")
    return notes


def lines(state, live_sol=None):
    B = state.get('allocator')
    if not B: return ['Not started yet.']
    mix = ', '.join(f"{k} {v * 100:.0f}%" for k, v in (B['mix'] or {}).items() if v > 0.005)
    L = [f"**${B['val']:,.2f}** from ${CAPITAL:,.0f} (paper, started {time.strftime('%Y-%m-%d', time.gmtime(B['started']))})"
         + (f"; the live SOL book is ${live_sol:,.2f}" if live_sol else '') + f". Now: {mix}.",
         'Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix '
         '(longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).', '',
         '| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |', '|---|---|---|---|---|---|---|']
    for e in B['log'][-7:][::-1]:
        R = e.get('readings') or {}
        L.append(f"| {e['day']} | {e['act']} | {e['why']} | {R.get('fng', '-')} | {R.get('attention', '-')}x | {R.get('news', '-')}x | {R.get('tone_7d_vs_90d', '-'):+} |"
                 if isinstance(R.get('tone_7d_vs_90d'), (int, float)) else
                 f"| {e['day']} | {e['act']} | {e['why']} | {R.get('fng', '-')} | {R.get('attention', '-')}x | {R.get('news', '-')}x | - |")
    L.append('')
    L.append('Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.')
    return L
