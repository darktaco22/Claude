"""Narrative scanner: what are people paying attention to today, and which Solana coins (new ones too) ride it?

1. Topics: phrases from the last 24h of news headlines (CoinDesk, Cointelegraph, Decrypt, The Block), public Telegram
   channels, Google Trends (daily US searches), CoinGecko trending, X via J7Tracker (if j7_feed.py runs). A topic's
   score = number of different source types mentioning it, plus how often it appears.
2. Coins: for each top topic, search DexScreener and Jupiter for Solana tokens whose name or symbol contains it.
3. Organic / safety checks for new coins (they can't have weeks of history). Two presets in checks(): 'strict' and
   'loose' (default, plan.json -> flow_chaser.narrative_checks). For new coins, mint and freeze authority disabled is
   never loosened; the loose preset lets verified tokens >= 90 days old keep them (bridged / tokenized / issuer assets).
   Strict preset:
     mint and freeze authority disabled; liquidity >= $20k; market cap >= $50k; trading >= 30 minutes;
     holders >= 200; top holders <= 35%; creator holds <= 5%; creator launched <= 10 other tokens (serial launchers);
     Jupiter organic score >= 30; >= 15 organic buyers in 6h; organic buys >= sells (1h or 6h).
Usage: python3 narrative_scan.py   (prints topics and qualifying coins; snapshot -> tracker_data/narrative_snapshots.jsonl)
"""
import json, os, re, time, collections, datetime as dt, html
import social_scan as SS

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tracker_data')
STOP = set('''a an the and or of to in on at for with by from as is are was were be been it its this that these those
new news says said report reports after over into amid vs vs. how why what who when will could would may might can
crypto bitcoin btc ethereum eth solana sol token tokens coin coins market markets price prices trading traders
trade trader exchange exchanges fund funds etf etfs sec fed rate rates week weekly daily today year years month
billion million percent first top big more most up down high low record hits hit rally falls drop drops surge surges
blockchain defi web3 nft nfts stablecoin stablecoins usd usdc usdt investors investor data deal deals plan plans
latest update breaking live watch analysis opinion explained here there just now still also than then
us u.s. uk eu china chinese america american global world hodler digest daily weekly cointelegraph coindesk decrypt
block theblock january february march april may june july august september october november december
monday tuesday wednesday thursday friday saturday sunday watcherguru lunarcrush youtube telegram twitter tweet tweets
just state states digital strategy group company companies inc corp capital labs network protocol foundation team
president minister government official officials ceo chief sources source social mentions mention category
cryptocurrency cryptocurrencies asset assets index bullish bearish analysts analyst updates performance pumpfun
three four five real prediction predictions things know backed trump-backed your you our their'''.split())


NEG = re.compile(r'\b(crash\w*|plung\w*|halve[sd]?|collaps\w*|hack\w*|exploit\w*|drain\w*|lawsuit|sued|sues|fraud|scam|'
                 r'rug\w*|dump\w*|sell-?off|liquidat\w*|bankrupt\w*|probe|charged|arrest\w*|delist\w*|ban(?:s|ned)?|outage|tumbl\w*|sink\w*|slump\w*)\b', re.I)
POS = re.compile(r'\b(surg\w*|soar\w*|rall\w*|jump\w*|record|launch\w*|partner\w*|approv\w*|breakthrough|wins?|reclaims?|'
                 r'listing|lists|adopt\w*|bull\w*|gain\w*|tops|beats?|raises?|funding|deal)\b', re.I)
MAJORS = {'CBBTC', 'WBTC', 'BTC', 'ETH', 'WETH', 'SOL', 'WSOL', 'BNSOL', 'JITOSOL', 'MSOL', 'JUPSOL', 'XBTC', 'ZBTC'}


def phrases(text):
    """Capitalized words and 2-word names from a headline/post, lowercased; numbers and stopwords dropped."""
    out = []
    words = re.findall(r"[A-Za-z][A-Za-z0-9'\-]{2,}", text)
    caps = [w for w in words if w[0].isupper() and w.lower() not in STOP]
    out += [re.sub(r"['’]s$", '', w.lower()).strip("'-") for w in caps]
    for a, b in zip(words, words[1:]):
        if a[0].isupper() and b[0].isupper() and a.lower() not in STOP and b.lower() not in STOP:
            out.append(f'{a.lower()} {b.lower()}')
    return set(out)


def google_trends(geo='US'):
    x = SS.get(f'https://trends.google.com/trending/rss?geo={geo}', js=False) or ''
    items = []
    for it in re.findall(r'<item>(.*?)</item>', x, re.S):
        t = re.search(r'<title>(.*?)</title>', it, re.S); tr = re.search(r'<ht:approx_traffic>(.*?)</ht:approx_traffic>', it)
        heads = [html.unescape(h) for h in re.findall(r'<ht:news_item_title>(.*?)</ht:news_item_title>', it, re.S)]
        if t: items.append((html.unescape(t.group(1)).strip(), tr.group(1) if tr else '', heads))
    return items


def topics():
    src = collections.defaultdict(set); count = collections.Counter(); example = {}; tone = collections.defaultdict(lambda: [0, 0])
    def mood(p, text):
        tone[p][0] += len(NEG.findall(text)); tone[p][1] += len(POS.findall(text))
    for s, title, full in SS.news_items():
        for p in phrases(title): src[p].add('news'); count[p] += 1; example.setdefault(p, title); mood(p, title)
    for ch, post in SS.telegram_posts():
        for p in phrases(post[:400]): src[p].add('telegram'); count[p] += 1; example.setdefault(p, post[:120]); mood(p, post[:400])
    for geo in ('US', 'GB'):
        for title, traffic, heads in google_trends(geo):
            ps = {title.lower()} | phrases(title) | set().union(*[phrases(h) for h in heads[:2]]) if heads else {title.lower()} | phrases(title)
            for p in ps: src[p].add('google trends'); count[p] += 2; example.setdefault(p, f'Google Trends {geo}: {title} ({traffic} searches)')
    cg = SS.get('https://api.coingecko.com/api/v3/search/trending')
    if isinstance(cg, dict):
        for c in cg.get('coins', []):
            n = c['item']['name'].lower(); src[n].add('coingecko'); count[n] += 1; example.setdefault(n, 'CoinGecko trending coin')
        for c in cg.get('categories', []) or []:
            n = c.get('name', '').lower()
            if n: src[n].add('coingecko'); count[n] += 1; example.setdefault(n, 'CoinGecko trending category')
    try:
        import j7_feed
        for m, o in j7_feed.recent(24).items():
            if o.get('symbol'):
                n = o['symbol'].lower(); src[n].add('x (j7)'); count[n] += len(o['authors']); example.setdefault(n, f"{len(o['authors'])} X accounts (J7)")
    except Exception:
        pass
    ranked = []
    for p, s in src.items():
        if len(p) < 4 or p.isdigit(): continue
        score = 2 * len(s) + min(count[p], 8)
        neg, pos = tone[p]
        if len(s) >= 2 or count[p] >= 3: ranked.append(dict(topic=p, score=score, sources=sorted(s), mentions=count[p], example=example.get(p, ''),
                                                            negative=neg > pos, tone=f'{pos} positive / {neg} negative words'))
    ranked.sort(key=lambda r: -r['score'])
    # drop single words already covered by a stronger 2-word topic
    out, seen = [], set()
    for r in ranked:
        if any(r['topic'] in o['topic'].split() for o in out[:30]) and ' ' not in r['topic']: continue
        out.append(r)
    return out


def search(term):
    found = {}
    d = SS.get(f'https://api.dexscreener.com/latest/dex/search?q={term.replace(" ", "%20")}')
    for p in (d.get('pairs') or [] if isinstance(d, dict) else []):
        if p.get('chainId') == 'solana': found[p['baseToken']['address']] = p['baseToken'].get('name', '')
    j = SS.get(f'https://lite-api.jup.ag/tokens/v2/search?query={term.replace(" ", "%20")}')
    jt = {t['id']: t for t in (j if isinstance(j, list) else []) if isinstance(t, dict) and 'id' in t}
    missing = [m for m in found if m not in jt]
    for i in range(0, len(missing), 50):   # fill Jupiter data (audit, organic stats) for DexScreener-only hits
        r = SS.get('https://lite-api.jup.ag/tokens/v2/search?query=' + ','.join(missing[i:i + 50]))
        for t in (r if isinstance(r, list) else []):
            if isinstance(t, dict) and 'id' in t: jt[t['id']] = t
    words = [w for w in term.lower().split() if len(w) >= 4] or [term.lower()]
    return [t for t in jt.values() if any(w in (t.get('name') or '').lower() or w in (t.get('symbol') or '').lower() for w in words)]


STRICT = dict(liq=2e4, mcap=5e4, age_h=0.5, holders=200, top=35, dev_pct=5, dev_mints=10, organic=30, buyers6h=15, flow='1h_or_6h')
LOOSE = dict(liq=8e3, mcap=2.5e4, age_h=0.25, holders=75, top=55, dev_pct=10, dev_mints=50, organic=10, buyers6h=4, flow='any',
             issuer_ok=True)   # verified tokens >= 90 days old may keep mint/freeze (bridged / tokenized / issuer assets)


def limits():
    """Thresholds from plan.json -> flow_chaser.narrative_checks ('strict', 'loose' or a dict); default loose."""
    try:
        c = json.load(open(os.path.join(HERE, 'plan.json')))['flow_chaser'].get('narrative_checks', 'loose')
    except Exception:
        c = 'loose'
    return STRICT if c == 'strict' else LOOSE if c == 'loose' else {**LOOSE, **c}


def checks(t, now, L=None):
    L = L or limits()
    a = t.get('audit') or {}; s1 = t.get('stats1h') or {}; s6 = t.get('stats6h') or {}; s24 = t.get('stats24h') or {}
    fp = (t.get('firstPool') or {}).get('createdAt')
    age_h = (now - dt.datetime.fromisoformat(fp.replace('Z', '+00:00'))).total_seconds() / 3600 if fp else 0
    up = lambda s: (s.get('buyOrganicVolume') or 0) >= (s.get('sellOrganicVolume') or 0) and (s.get('buyOrganicVolume') or 0) > 0
    flow_ok = (up(s1) or up(s6)) if L['flow'] == '1h_or_6h' else (up(s1) or up(s6) or up(s24) or (s1.get('numNetBuyers') or 0) > 0)
    c = {
        'mint/freeze off': bool(a.get('mintAuthorityDisabled') and a.get('freezeAuthorityDisabled'))
                           or (L.get('issuer_ok') and t.get('isVerified') and age_h >= 24 * 90),   # new coins: never loosened
        'not a stablecoin': not ({'stablecoin'} & set(t.get('tags') or [])) and (t.get('symbol') or '').upper() not in ('USD1', 'USDC', 'USDT', 'PYUSD', 'USDS', 'USDG'),
        f"liquidity >= ${L['liq'] / 1e3:.0f}k": (t.get('liquidity') or 0) >= L['liq'],
        f"mcap >= ${L['mcap'] / 1e3:.0f}k": (t.get('mcap') or 0) >= L['mcap'],
        f"age >= {L['age_h'] * 60:.0f} min": age_h >= L['age_h'],
        f"holders >= {L['holders']}": (t.get('holderCount') or 0) >= L['holders'],
        f"top holders <= {L['top']}%": (a.get('topHoldersPercentage') or 100) <= L['top'],
        f"creator holds <= {L['dev_pct']}%": (a.get('devBalancePercentage') or 0) <= L['dev_pct'],
        f"creator launched <= {L['dev_mints']} tokens": (a.get('devMints') or 0) <= L['dev_mints'] or age_h > 24 * 30,
        f"organic score >= {L['organic']}": (t.get('organicScore') or 0) >= L['organic'],
        f">= {L['buyers6h']} organic buyers (6h)": (s6.get('numOrganicBuyers') or 0) >= L['buyers6h'],
        'buying >= selling': flow_ok,
    }
    return c, age_h


def scan(n_topics=15):
    now = dt.datetime.now(dt.timezone.utc)
    tops = topics()[:n_topics]
    picks, seen = [], set()
    for tp in tops:
        for t in search(tp['topic']):
            if t['id'] in seen or (t.get('symbol') or '').upper() in MAJORS: continue
            seen.add(t['id'])
            c, age_h = checks(t, now)
            c['topic news not negative'] = not tp.get('negative')
            s1 = t.get('stats1h') or {}; s24 = t.get('stats24h') or {}
            picks.append(dict(mint=t['id'], sym=t.get('symbol'), name=t.get('name'), topic=tp['topic'], topic_score=tp['score'],
                              ok=all(c.values()), failed=[k for k, v in c.items() if not v], age_h=round(age_h, 1),
                              issuer=not ((t.get('audit') or {}).get('mintAuthorityDisabled') and (t.get('audit') or {}).get('freezeAuthorityDisabled')),
                              tags=[x for x in (t.get('tags') or []) if x in ('rwa', 'stocks', 'prestocks', 'verified')],
                              price=t.get('usdPrice'), mcap=t.get('mcap'), liq=t.get('liquidity'), holders=t.get('holderCount'),
                              organic=t.get('organicScore'), buyers1h=s1.get('numOrganicBuyers'),
                              ratio1h=((s1.get('buyOrganicVolume') or 0) + 500) / ((s1.get('sellOrganicVolume') or 0) + 500),
                              chg1h=s1.get('priceChange'), chg24h=s24.get('priceChange')))
        time.sleep(0.5)
    picks.sort(key=lambda p: (-p['ok'], -p['topic_score'], -(p['ratio1h'] or 0)))
    snap = dict(t=int(time.time()), topics=tops, picks=picks)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'narrative_snapshots.jsonl'), 'a') as f:
        f.write(json.dumps(dict(t=snap['t'], topics=[x['topic'] for x in tops], picks=[{k: p[k] for k in ('mint', 'sym', 'topic', 'ok', 'price')} for p in picks if p['ok'] or p['topic_score'] >= 8][:60])) + '\n')
    return snap


if __name__ == '__main__':
    s = scan()
    print(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC\n\nTOP TOPICS (news, Telegram, Google Trends, CoinGecko, X via J7):")
    for t in s['topics']:
        print(f"  {t['score']:3}  {t['topic']:28} {', '.join(t['sources']):40} {'NEGATIVE ' if t['negative'] else ''}e.g. {t['example'][:60]}")
    ok = [p for p in s['picks'] if p['ok']]
    print(f"\nCOINS THEMED ON THOSE TOPICS: {len(s['picks'])} found, {len(ok)} pass every organic / safety check")
    for p in ok[:15]:
        print(f"  PASS {p['sym'][:10]:10} {'(issuer-controlled ' + '/'.join(p['tags']) + ') ' if p['issuer'] else ''}topic '{p['topic']}'  age {p['age_h']:.0f}h  mcap ${(p['mcap'] or 0) / 1e3:,.0f}k  liq ${(p['liq'] or 0) / 1e3:,.0f}k  "
              f"holders {p['holders']}  organic buyers 1h {p['buyers1h']}  buy/sell 1h {p['ratio1h']:.2f}  1h {p['chg1h'] or 0:+.1f}%")
    near = [p for p in s['picks'] if not p['ok']][:12]
    print("\n  closest misses:")
    for p in near:
        print(f"  FAIL {(p['sym'] or '?')[:10]:10} topic '{p['topic']}'  failed: {', '.join(p['failed'][:4])}")
