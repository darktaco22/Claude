"""Bear-market turnaround watch (owner 12-03: "SOL, BTC and ETH are dropping. Support levels could be hit. Watch the news
closely for bull run signals that match previous bear market turnarounds. We could be getting closer to the bottom.").

Every 15 minutes (from live_paper): market triggers that marked past bottoms, plus headlines matched to the kinds of news
that came before the 2018, 2020 and 2022 turns. Watching and reporting only: the long-term buys stay with the 3-stage
bottom plan (plan_engine / bottom_signals.py), which this does not change.

Market triggers (bottom_signals.py history):
  - BTC under its realized price (MVRV < 1): Dec 2018, Mar 2020, Jun and Nov 2022 bottoms. Realized price = the last
    daily CoinMetrics reading (data/bottom_now.json: price / MVRV), so MVRV now = BTC price / realized price.
  - Funding capitulation: BTC perp funding under -5%/yr (fired 10 days before the Nov 2022 bottom). Live Hyperliquid rate.
  - Extreme fear: Fear & Greed 10 or less (Jun 2022: 6; Mar 2020: 8; Dec 2018: 9).
  - Support: SOL / BTC at or under their near support (data/supports.json).
News signals (what the headlines said in the weeks around those bottoms):
  - Fed pivot (Dec 2018 "Fed signals pause", Mar 2020 emergency cuts, late 2022 "slower hikes").
  - Inflation cooling (Nov 2022 CPI miss started the 2023 recovery).
  - Capitulation / forced selling (FTX bankruptcy Nov 2022, miner selling, record liquidations, "crypto winter").
  - Dip buying (ETF / treasury / whale accumulation).
  - Short squeeze / relief rally.
  - Bottom talk ("oversold", "bottom is in").
State: live/turn_watch.json; readable summary: live/turn_watch.md.
"""
import json, os, re, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'live', 'turn_watch.json'); MD = os.path.join(HERE, 'live', 'turn_watch.md')
EVERY = 900

NEWS = {
    'Fed pivot': r"\b(rate cuts?|cuts? (interest )?rates|cutting rates|paus\w* (rate )?hikes?|hikes? paus\w*|fed pivot|pivots?|dovish|"
                 r"ends? (quantitative )?tightening|halts? (rate )?hikes?|no more hikes)\b",
    'Inflation cooling': r"\b(inflation|cpi|pce|prices)\b[^.]{0,60}\b(cool\w*|eas\w*|slow\w*|fall\w*|fell|drops?|dropped|declin\w*|"
                         r"lower than expected|below (expectations|forecasts?)|softer)\b",
    'Capitulation': r"\b(capitulat\w*|liquidations?|liquidated|miners? (sell\w*|capitulat\w*)|bankrupt\w*|insolven\w*|"
                    r"(withdrawals?|redemptions?) (halted|paused|frozen|suspended)|crypto winter|is dead|bloodbath|wipe[sd]? out)\b",
    'Dip buying': r"\b(etf inflows?|net inflows?|buys? the dip|buys? (more )?(bitcoin|btc|ether|eth|sol|solana)|bought (more )?(bitcoin|btc)|"
                  r"accumulat\w*|whales? (buy\w*|scoop\w*)|adds? [^.]{0,30}(bitcoin|btc) to (its )?(treasury|balance sheet))\b",
    'Short squeeze / relief': r"\b(short squeeze|shorts? (liquidated|wiped|squeezed)|relief rally|rebound\w*|bounces? back|recover\w*)\b",
    'Bottom talk': r"\b(bottom(ed|ing)?( is)? (in|out)|cycle bottom|market bottom|oversold|max(imum)? pain)\b",
}
CRYPTO = re.compile(r'\b(bitcoin|btc|crypto\w*|ether(eum)?|eth|solana|sol|stablecoin\w*|coinbase|binance|etf)\b', re.I)
MACRO = {'Fed pivot', 'Inflation cooling'}          # macro headlines count without a crypto word
# hedged or opposite wording ('rebound fades', 'until inflation eases', 'recovery hurdles'): not a turn signal
HEDGE = re.compile(r"\b(fades?|faded|until|unless|hurdles?|stall\w*|fail\w*|outflows?|doubts?|warns?|unlikely|no sign|"
                   r"not yet|delay\w*|rules? out|too early|premature|bull trap|dead cat)\b", re.I)


def _get(url, data=None, t=15):
    req = urllib.request.Request(url, data=data, headers={'User-Agent': 'Mozilla/5.0', **({'Content-Type': 'application/json'} if data else {})})
    return urllib.request.urlopen(req, timeout=t).read()


def market():
    m = {}
    try:
        meta, ctx = json.loads(_get('https://api.hyperliquid.xyz/info', json.dumps({'type': 'metaAndAssetCtxs'}).encode()))
        for i, a in enumerate(meta['universe']):
            if a['name'] in ('BTC', 'ETH', 'SOL'):
                m[a['name']] = dict(px=float(ctx[i]['markPx']), prev=float(ctx[i]['prevDayPx']),
                                    funding=round(float(ctx[i]['funding']) * 24 * 365 * 100, 2))
    except Exception as e:
        m['error'] = f'hyperliquid: {e}'
    try:
        d = json.loads(_get('https://api.alternative.me/fng/?limit=1'))['data'][0]; m['fng'] = int(d['value'])
    except Exception: pass
    try:
        bs = []                                        # the tracker's daily copy (tracker_data/) is usually the newest
        for f in (os.path.join(HERE, 'tracker_data', 'bottom_now.json'), os.path.join(HERE, 'data', 'bottom_now.json')):
            try: bs.append(json.load(open(f)))
            except Exception: pass
        b = max(bs, key=lambda x: x['date'])
        m['realized'] = round(b['price'] / b['readings']['mvrv']); m['realized_date'] = b['date']
        if 'BTC' in m: m['mvrv'] = round(m['BTC']['px'] / m['realized'], 3)
    except Exception: pass
    try:
        sp = json.load(open(os.path.join(HERE, 'data', 'supports.json')))
        for c in ('SOL', 'BTC'):
            lv = sorted((l['level'] for l in sp.get(c, {}).get('levels', [])), reverse=True)
            if lv and c in m:
                m[c]['support'] = round(lv[0], 4); m[c]['vs_support'] = round(m[c]['px'] / lv[0] - 1, 4)
                below = [x for x in lv if x < m[c]['px'] * 0.99]                 # the next level under the price
                if below: m[c]['next'] = round(below[0], 4)
    except Exception: pass
    return m


def triggers(m):
    t = {}
    if m.get('mvrv'): t['BTC under its realized price (MVRV < 1)'] = (m['mvrv'] < 1, f"MVRV {m['mvrv']:.3f} (BTC ${m['BTC']['px']:,.0f} vs realized ${m['realized']:,.0f})")
    if 'BTC' in m: t['BTC funding capitulation (< -5%/yr)'] = (m['BTC']['funding'] < -5, f"BTC funding {m['BTC']['funding']:+.1f}%/yr")
    if 'SOL' in m: t['SOL funding capitulation (< -5%/yr)'] = (m['SOL']['funding'] < -5, f"SOL funding {m['SOL']['funding']:+.1f}%/yr")
    if m.get('fng') is not None: t['Extreme fear (F&G <= 10)'] = (m['fng'] <= 10, f"Fear & Greed {m['fng']}")
    for c in ('SOL', 'BTC'):
        if m.get(c, {}).get('support'):
            nxt = f", next support ${m[c]['next']:,.2f} ({m[c]['next'] / m[c]['px'] - 1:+.0%})" if m[c].get('next') and m[c]['vs_support'] < -0.01 else ''
            t[f'{c} at or under its near support'] = (m[c]['vs_support'] <= 0.01, f"{c} ${m[c]['px']:,.2f} vs support ${m[c]['support']:,.2f} ({m[c]['vs_support']:+.1%}){nxt}")
    return t


def headlines():
    out = []
    try:
        import social_scan as SS
        out += [(s, title) for s, title, _ in SS.news_items()]
    except Exception: pass
    for url in ('https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-US&gl=US&ceid=US:en',
                'https://news.google.com/rss/search?q=bitcoin+OR+crypto+when:1d&hl=en-US&gl=US&ceid=US:en'):
        try:
            x = _get(url).decode('utf-8', 'ignore')
            out += [('google news', re.sub(r'<!\[CDATA\[|\]\]>', '', t).rsplit(' - ', 1)[0]) for t in re.findall(r'<item>.*?<title>(.*?)</title>', x, re.S)[:60]]
        except Exception: pass
    return list(dict.fromkeys(out))


def news(items):
    hits = {k: [] for k in NEWS}
    for src, title in items:
        for k, pat in NEWS.items():
            if k != 'Capitulation' and HEDGE.search(title): continue
            if re.search(pat, title, re.I) and (k in MACRO or CRYPTO.search(title)):
                hits[k].append(f'{src}: {title[:140]}')
    return hits


def run(force=False):
    """Returns event lines for live_paper (new triggers firing, new signal categories in the news)."""
    try: old = json.load(open(OUT))
    except Exception: old = {}
    if not force and time.time() - old.get('t', 0) < EVERY: return []
    sp = os.path.join(HERE, 'data', 'supports.json')       # data/ is not in git: refresh the support map once a day here
    if not os.path.exists(sp) or time.time() - os.path.getmtime(sp) > 20 * 3600:
        try:
            import subprocess, sys; subprocess.run([sys.executable, os.path.join(HERE, 'support_levels.py')], cwd=HERE, timeout=300, capture_output=True)
        except Exception: pass
    m = market(); T = triggers(m); H = news(headlines())
    notes = []
    for k, (on, txt) in T.items():
        if on and not (old.get('triggers', {}).get(k) or [False])[0]: notes.append(f'[turn watch] BOTTOM SIGNAL: {k}: {txt}')
    for k, xs in H.items():
        if xs and not old.get('news', {}).get(k): notes.append(f'[turn watch] news signal: {k} ({len(xs)}): {xs[0]}')
    hist = (old.get('history') or [])[-300:] + [dict(t=int(time.time()), mvrv=m.get('mvrv'), btc=m.get('BTC', {}).get('px'), sol=m.get('SOL', {}).get('px'),
                                                      fund_btc=m.get('BTC', {}).get('funding'), fund_sol=m.get('SOL', {}).get('funding'), fng=m.get('fng'),
                                                      on=[k for k, v in T.items() if v[0]], news={k: len(v) for k, v in H.items() if v})]
    S = dict(t=int(time.time()), market=m, triggers=T, news=H, history=hist)
    import backup; backup.write_json(OUT, S, indent=1)
    lines = [f"# Turnaround watch (updated {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC)", '',
             'Watching only; the long-term buys stay with the 3-stage bottom plan.', '', '## Market triggers', '']
    lines += [f"- {'FIRING' if on else 'not yet'}: {k}: {txt}" for k, (on, txt) in T.items()]
    lines += ['', '## News signals in the last 24h (patterns from the 2018, 2020 and 2022 turns)', '']
    for k, xs in H.items():
        lines.append(f'- **{k}**: {len(xs)}')
        lines += [f'  - {x}' for x in xs[:4]]
    open(MD, 'w').write('\n'.join(lines) + '\n')
    return notes


if __name__ == '__main__':
    for n in run(force=True): print(n)
    print(open(MD).read())
