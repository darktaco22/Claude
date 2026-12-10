"""Runner post-mortem: the trend finder's self-improvement loop. Run daily (tracker.py calls it once a day).

1. Find today's runners: Solana coins up >= +100% in 24h with >= $20k liquidity and >= $100k market cap (Jupiter
   top trending / traded / organic 24h lists, GeckoTerminal 24h trending pools).
2. For each, look back 48h in the topic log (narrative_snapshots.jsonl topic_src: every topic and the sources that
   carried it, per scan) for a topic matching the coin's name, symbol or description, and note which sources had it
   first and how early. Also: did our scanner pick the coin, and did it pass the checks?
3. Learn, with guardrails:
   - source_weights: each source's share of runner themes it carried vs its share of all topics it produces. Needs
     >= 15 matched runners in the last 30 days; weights are clipped to 0.5-2.0 and move at most 0.25 per day.
   - runner_words: a word in the names/descriptions of >= 2 unmatched runners in the last 7 days (not a stopword)
     becomes a watch topic for the next 7 days (a theme the feeds are missing: e.g. a new animal or catchphrase).
Writes tracker_data/runners.jsonl (one line per runner) and tracker_data/learned.json (read by narrative_scan.topics).
"""
import json, os, re, time, collections, sys
import social_scan as SS, narrative_scan as N

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tracker_data')
RUNNERS = os.path.join(OUT, 'runners.jsonl'); LEARNED = N.LEARNED
MIN_CHG, MIN_LIQ, MIN_MCAP, MAX_MCAP = 100.0, 2e4, 1e5, 1e9   # > $1B 'runners' are bad FDV data
GENERIC = set('coin token the official sol solana meme memecoin inu pump fun community ai agent of on in and for with this'.split())


def todays_runners():
    found = {}
    for l in ('toptrending/24h', 'toptraded/24h', 'toporganicscore/24h'):
        d = SS.get(f'https://lite-api.jup.ag/tokens/v2/{l}?limit=100')
        for t in (d if isinstance(d, list) else []):
            if not isinstance(t, dict) or 'id' not in t: continue
            chg = ((t.get('stats24h') or {}).get('priceChange') or 0)
            if chg >= MIN_CHG and (t.get('liquidity') or 0) >= MIN_LIQ and MIN_MCAP <= (t.get('mcap') or 0) <= MAX_MCAP and (t.get('symbol') or '').upper() not in N.MAJORS:
                found[t['id']] = dict(mint=t['id'], sym=t.get('symbol'), name=t.get('name') or '', chg24h=round(chg), mcap=t.get('mcap'),
                                      liq=t.get('liquidity'), created=t.get('createdAt'), twitter=t.get('twitter'), src=l)
    d = SS.get('https://api.geckoterminal.com/api/v2/networks/solana/trending_pools?duration=24h&include=base_token')
    toks = {x['id']: x['attributes'] for x in ((d or {}).get('included') or [])} if isinstance(d, dict) else {}
    for p in ((d or {}).get('data') or [] if isinstance(d, dict) else []):
        a = p['attributes']; chg = float((a.get('price_change_percentage') or {}).get('h24') or 0)
        tid = p['relationships']['base_token']['data']['id']; mint = tid.replace('solana_', ''); tk = toks.get(tid, {})
        if chg >= MIN_CHG and float(a.get('reserve_in_usd') or 0) >= MIN_LIQ and MIN_MCAP <= float(a.get('fdv_usd') or 0) <= MAX_MCAP and mint not in found:
            found[mint] = dict(mint=mint, sym=tk.get('symbol'), name=tk.get('name') or '', chg24h=round(chg), mcap=float(a.get('fdv_usd') or 0),
                               liq=float(a.get('reserve_in_usd') or 0), src='geckoterminal 24h')
    # descriptions (DexScreener profile text) help match themes the name doesn't show
    mints = list(found)
    for i in range(0, len(mints), 30):
        d = SS.get('https://api.dexscreener.com/tokens/v1/solana/' + ','.join(mints[i:i + 30]))
        for p in (d if isinstance(d, list) else []):
            m = (p.get('baseToken') or {}).get('address')
            if m in found and not found[m].get('desc'):
                found[m]['desc'] = ' '.join(x.get('label', '') + ' ' + x.get('url', '') for x in ((p.get('info') or {}).get('socials') or []))[:300]
    return list(found.values())


def topic_log(hours=48):
    rows = []
    for p in (os.path.join(OUT, 'narrative_snapshots.jsonl'), os.path.join(HERE, 'live', 'narrative_snapshots.jsonl')):
        if not os.path.exists(p): continue
        for l in open(p):
            try: r = json.loads(l)
            except Exception: continue
            if r.get('t', 0) >= time.time() - hours * 3600: rows.append(r)
    return sorted(rows, key=lambda r: r['t'])


def words(text):
    return {w for w in re.findall(r'[a-z][a-z0-9]{2,}', (text or '').lower()) if w not in N.STOP and w not in GENERIC}


def match(r, log):
    """Earliest scan whose topic matches the runner: all topic words appear in its name/symbol/description, or the
    symbol equals a one-word topic. Returns (t, topic, sources) or None."""
    text = f"{r['name']} {r.get('sym') or ''} {r.get('desc') or ''}".lower()
    sym = (r.get('sym') or '').lower()
    for row in log:
        ts = row.get('topic_src') or {t: ['(source not logged)'] for t in row.get('topics') or []}   # older logs: topics only
        for tp, srcs in ts.items():
            ws = [w for w in tp.split() if len(w) >= 3]
            if not ws or tp in N.STOP or len(tp) < 4: continue          # old logs hold junk topics ('they', 'fort')
            if tp == sym or all(re.search(rf'(?<![a-z]){re.escape(w)}', text) for w in ws):
                return row['t'], tp, srcs
    return None


def learn(rows):
    L = N.learned()
    recent = [r for r in rows if r['t'] >= time.time() - 30 * 86400]
    matched = [r for r in recent if r.get('topic')]
    # source weights: share of runner themes carried vs share of all topics produced (from the topic log)
    log = topic_log(24 * 7)
    produced = collections.Counter(s for row in log for srcs in (row.get('topic_src') or {}).values() for s in srcs)
    hits = collections.Counter(s for r in matched for s in r['sources'] if not s.startswith('('))
    W = dict(L.get('source_weights') or {})
    if len(matched) >= 15 and produced:
        tot_p, tot_h = sum(produced.values()), sum(hits.values())
        for s, n in produced.items():
            want = min(2.0, max(0.5, ((hits[s] + 1) / (tot_h + len(produced))) / (n / tot_p)))
            old = W.get(s, 1.0); W[s] = round(old + max(-0.25, min(0.25, want - old)), 3)
    # runner words: themes the feeds missed, shared by >= 2 unmatched runners in 7 days
    week = [r for r in rows if r['t'] >= time.time() - 7 * 86400 and not r.get('topic')]
    wc = collections.Counter(w for r in week for w in words(f"{r['name']} {r.get('sym') or ''}"))
    RW = {w: dict(n=n, added=int(time.time())) for w, n in wc.items() if n >= 2 and len(w) >= 3}
    for w, info in (L.get('runner_words') or {}).items():           # keep for 7 days after added
        if w not in RW and time.time() - info.get('added', 0) < 7 * 86400: RW[w] = info
    L.update(source_weights=W, runner_words=RW, updated=int(time.time()), matched_30d=len(matched), runners_30d=len(recent))
    json.dump(L, open(LEARNED, 'w'), indent=1)
    return L, hits


def run(force=False):
    os.makedirs(OUT, exist_ok=True)
    L = N.learned()
    if not force and time.time() - L.get('updated', 0) < 20 * 3600: return []
    log = topic_log(48)
    picks = {}
    for row in log:
        for p in row.get('picks') or []:
            picks.setdefault(p['mint'], p)
    old = [json.loads(l) for l in open(RUNNERS)] if os.path.exists(RUNNERS) else []
    seen = {(r['mint'], time.strftime('%Y-%m-%d', time.gmtime(r['t']))) for r in old}
    new = []
    R = todays_runners()
    if not R:                                       # 12-10 fix: an empty fetch (Jupiter/GeckoTerminal refused the Action's IP) used to
        return ['[trend finder] post-mortem: no runner data from the sources; retrying next hour']   # stamp 'updated' and skip a day
    for r in R:
        if (r['mint'], time.strftime('%Y-%m-%d')) in seen: continue
        m = match(r, log); p = picks.get(r['mint'])
        if not m:                                   # by meaning: the coin's own profile vs the topics of the last 48h
            try:
                import theme_linker
                cnt = collections.Counter(t for row in log for t in list((row.get('topic_src') or {}).keys())[:60])
                hit = theme_linker.link([dict(mint=r['mint'], sym=r.get('sym') or '?', name=r.get('name') or '')],
                                        [dict(topic=t) for t, _ in cnt.most_common(40)]).get(r['mint'])
                if hit:
                    first = next((row for row in log if hit[0] in (row.get('topic_src') or {})), {})
                    m = (first.get('t', time.time()), hit[0], ['(meaning) ' + hit[2]] + (first.get('topic_src') or {}).get(hit[0], []))
            except Exception:
                pass
        if not m and p and p.get('topic') not in (None, 'revival') and p['topic'] not in N.STOP and len(p['topic']) >= 4:   # the scanner already linked it to a theme (e.g. via its description)
            row = next((x for x in log if any(q['mint'] == r['mint'] for q in x.get('picks') or [])), {})
            m = (row.get('t', time.time()), p['topic'], (row.get('topic_src') or {}).get(p['topic'], ['(source not logged)']))
        r.update(t=int(time.time()), topic=m[1] if m else None, sources=m[2] if m else [], lead_h=round((time.time() - m[0]) / 3600, 1) if m else None,
                 picked=bool(p), passed=bool(p and p.get('ok')), failed=(p or {}).get('failed'))
        new.append(r)
    with open(RUNNERS, 'a') as f:
        for r in new: f.write(json.dumps(r, default=str) + '\n')
    L, hits = learn(old + new)
    notes = [f"[trend finder] post-mortem: {len(new)} runners today, {sum(1 for r in new if r['topic'])} matched a topic we tracked, "
             f"{sum(1 for r in new if r['picked'])} were picked by the scanner ({sum(1 for r in new if r['passed'])} passed checks)"]
    if L.get('runner_words'): notes.append('[trend finder] watching runner words: ' + ', '.join(sorted(L['runner_words'])[:12]))
    return notes


def report():
    rows = [json.loads(l) for l in open(RUNNERS)] if os.path.exists(RUNNERS) else []
    L = N.learned()
    out = [f"{len(rows)} runners logged; matched a tracked topic: {sum(1 for r in rows if r.get('topic'))}; "
           f"picked by the scanner: {sum(1 for r in rows if r.get('picked'))}; passed checks: {sum(1 for r in rows if r.get('passed'))}"]
    hits = collections.Counter(s for r in rows for s in r.get('sources') or [])
    out.append('sources that carried runner themes: ' + ', '.join(f'{s} {n}' for s, n in hits.most_common()))
    out.append('source weights: ' + ', '.join(f'{s} {w}' for s, w in sorted((L.get('source_weights') or {}).items(), key=lambda x: -x[1])))
    out.append('runner words: ' + ', '.join(sorted(L.get('runner_words') or {})))
    for r in rows[-25:]:
        out.append(f"  {r.get('sym')!s:10} +{r['chg24h']}%  mcap ${r.get('mcap') or 0:,.0f}  " +
                   (f"topic '{r['topic']}' ({', '.join(r['sources'][:4])}, {r['lead_h']}h before)" if r.get('topic') else 'NO TOPIC (blind spot)') +
                   ('' if not r.get('picked') else ' picked' + (' & passed' if r.get('passed') else f" but failed {r.get('failed')}")))
    return '\n'.join(out)


if __name__ == '__main__':
    if 'report' in sys.argv: print(report())
    else: print('\n'.join(run(force=True))); print(report())
