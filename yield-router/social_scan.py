"""Attention scan: which Solana tokens are trending on social media, trackers and in the news right now (free sources).

Sources (all public, no keys):
  trending lists : Jupiter top-trending (1h/6h/24h), GeckoTerminal trending pools (Solana), CoinGecko trending (search interest),
                   pump.fun currently-live coins
  DexScreener    : community takeovers (CTO), new token profiles, boosts (boosts and profiles are PAID promotion; tracked,
                   not counted as attention)
  news           : RSS from CoinDesk, Cointelegraph, Decrypt, The Block (last 24h), matched on $TICKER / token name
  Telegram       : public channel pages (t.me/s/...), last ~20 posts, matched on $TICKER / token name
  X / social via J7Tracker: optional, needs your own J7 account and j7_feed.py running (records token mentions from
                   tracked accounts to tracker_data/j7_mentions.jsonl); adds up to 3 points for distinct accounts in 24h.
Paid (not used): X/Twitter API, LunarCrush / Santiment APIs.

attention = trending lists + CoinGecko + news mentions + Telegram mentions + 1 if a community takeover + J7 accounts (max 3).
Usage: python3 social_scan.py   (prints the top tokens by attention; snapshot -> tracker_data/social_snapshots.jsonl)
"""
import json, os, re, subprocess, time, html, collections, datetime as dt, email.utils

HERE = os.path.dirname(os.path.abspath(__file__))
# tracker_data/ belongs to the hourly GitHub Action; anywhere else (live trader, scheduled cycles, tests) writes to live/
# (audit 12-02 15:49: both wrote tracker_data/narrative_cache.json, the 15:30 tracker push hit a merge conflict and was lost)
OUT = os.path.join(HERE, 'tracker_data' if os.environ.get('GITHUB_ACTIONS') else 'live')
RSS = {'CoinDesk': 'https://www.coindesk.com/arc/outboundfeeds/rss/', 'Cointelegraph': 'https://cointelegraph.com/rss',
       'Decrypt': 'https://decrypt.co/feed', 'The Block': 'https://www.theblock.co/rss.xml'}
TELEGRAM = ['WatcherGuru', 'lunarcrush', 'solana', 'cointelegraph', 'CoinDeskGlobal', 'pumpfun']
COMMON = {'SOL', 'THE', 'AI', 'ONE', 'BTC', 'ETH', 'USD', 'US', 'IT', 'CAT', 'DOG', 'MOON', 'BUY', 'SELL', 'NEW', 'NOW', 'ALL', 'TOP', 'GO'}


def get(url, js=True):
    r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', url], capture_output=True, text=True)
    if not js: return r.stdout
    try: return json.loads(r.stdout)
    except Exception: return None


def trending_lists():
    lists = collections.defaultdict(set); info = {}
    for w in ('1h', '6h', '24h'):
        lst = get(f'https://lite-api.jup.ag/tokens/v2/toptrending/{w}?limit=100')
        for t in (lst if isinstance(lst, list) else []):
            if not isinstance(t, dict) or 'id' not in t: continue
            lists[t['id']].add(f'jupiter {w}'); info[t['id']] = (t.get('symbol'), t.get('name'))
        d = get(f'https://api.geckoterminal.com/api/v2/networks/solana/trending_pools?duration={w}&include=base_token')
        for p in (d.get('data') or [] if isinstance(d, dict) else []):
            m = p['relationships']['base_token']['data']['id'].replace('solana_', ''); lists[m].add(f'geckoterminal {w}')
        time.sleep(2.2)
    cg = get('https://api.coingecko.com/api/v3/search/trending')
    cg_syms = {c['item']['symbol'].upper(): i + 1 for i, c in enumerate(cg.get('coins', []) if isinstance(cg, dict) else [])}
    live = get('https://frontend-api-v3.pump.fun/coins/currently-live?limit=50&offset=0&includeNsfw=false')
    for c in (live if isinstance(live, list) else []):
        if not isinstance(c, dict) or 'mint' not in c: continue
        lists[c['mint']].add('pump.fun live'); info.setdefault(c['mint'], (c.get('symbol'), c.get('name')))
    dex = {}
    for kind, url in (('community takeover', 'https://api.dexscreener.com/community-takeovers/latest/v1'),
                      ('paid profile', 'https://api.dexscreener.com/token-profiles/latest/v1'),
                      ('paid boost', 'https://api.dexscreener.com/token-boosts/top/v1')):
        lst = get(url)
        for x in (lst if isinstance(lst, list) else []):
            if isinstance(x, dict) and x.get('chainId') == 'solana' and x.get('tokenAddress'): dex.setdefault(x['tokenAddress'], set()).add(kind)
    return lists, info, cg_syms, dex


def news_items():
    items = []; cutoff = time.time() - 86400
    for src, url in RSS.items():
        x = get(url, js=False)
        for it in re.findall(r'<item>(.*?)</item>', x, re.S):
            title = html.unescape(re.sub(r'<!\[CDATA\[|\]\]>|<[^>]+>', '', (re.search(r'<title>(.*?)</title>', it, re.S) or [None, ''])[1]))
            desc = html.unescape(re.sub(r'<!\[CDATA\[|\]\]>|<[^>]+>', '', (re.search(r'<description>(.*?)</description>', it, re.S) or [None, ''])[1]))[:400]
            pd = re.search(r'<pubDate>(.*?)</pubDate>', it)
            ts = email.utils.parsedate_to_datetime(pd.group(1)).timestamp() if pd else time.time()
            if ts >= cutoff: items.append((src, title.strip(), title + ' ' + desc))
    return items


def telegram_posts():
    posts = []
    for ch in TELEGRAM:
        x = get(f'https://t.me/s/{ch}', js=False)
        for m in re.findall(r'tgme_widget_message_text[^>]*>(.*?)</div>', x, re.S)[-20:]:
            posts.append((ch, html.unescape(re.sub(r'<[^>]+>', ' ', m))))
    return posts


def mentions(sym, name, texts):
    if not sym: return 0
    s = re.escape(sym.upper().lstrip('$'))
    rx = [re.compile(rf'\${s}\b', re.I)]                                   # $TICKER, any case
    if sym.upper() not in COMMON and len(sym) >= 3:
        rx.append(re.compile(rf'(?<![\w$]){s}(?!\w)'))                       # bare TICKER, capitals only
    if name and len(name) >= 5 and name.upper() not in COMMON:
        rx.append(re.compile(rf'(?<!\w){re.escape(name)}(?!\w)'))            # name exactly as written
    return sum(1 for t in texts if any(r.search(t) for r in rx))


def scan(extra=None):
    """extra: {mint: (symbol, name)} to always score (e.g. flow-scanner tokens and the plan's coins)."""
    lists, info, cg_syms, dex = trending_lists()
    info.update(extra or {})
    news = news_items(); tg = telegram_posts()
    try:
        import j7_feed; j7 = j7_feed.recent(24)          # tracked X / social accounts (J7Tracker), if j7_feed.py is running
    except Exception:
        j7 = {}
    for m, o in j7.items(): info.setdefault(m, (o.get('symbol'), None))
    rows = []
    for m in set(lists) | set(extra or {}) | set(j7) | {k for k, v in dex.items() if 'community takeover' in v}:
        sym, name = info.get(m, (None, None))
        nm = mentions(sym, name, [t for _, _, t in news]); tm = mentions(sym, name, [t for _, t in tg])
        cg = cg_syms.get((sym or '').upper())
        jo = j7.get(m); j7a = len(jo['authors']) if jo else 0
        att = len(lists.get(m, ())) + (1 if cg else 0) + nm + tm + (1 if 'community takeover' in dex.get(m, ()) else 0) + min(3, j7a)
        if att == 0: continue
        lst = sorted(lists.get(m, ())) + ([f"X via J7: {jo['mentions']} posts / {j7a} accounts"] if jo else [])
        rows.append(dict(mint=m, sym=sym, name=name, attention=att, lists=lst, coingecko_rank=cg, j7_accounts=j7a,
                         news=nm, telegram=tm, dex=sorted(dex.get(m, ())),
                         headlines=[t for s, t, full in news if mentions(sym, name, [full])][:2]))
    rows.sort(key=lambda r: -r['attention'])
    snap = dict(t=int(time.time()), n_news=len(news), n_tg=len(tg), rows=rows)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'social_snapshots.jsonl'), 'a') as f:
        f.write(json.dumps(dict(t=snap['t'], rows=[{k: r[k] for k in ('mint', 'sym', 'attention', 'news', 'telegram')} for r in rows[:60]])) + '\n')
    return snap


if __name__ == '__main__':
    s = scan()
    print(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC: {s['n_news']} news items (24h), {s['n_tg']} Telegram posts, {len(s['rows'])} tokens with attention\n")
    print(f"  {'token':12} {'attn':>4} {'news':>4} {'tg':>3}  on trending lists / DexScreener")
    for r in s['rows'][:25]:
        print(f"  {(r['sym'] or r['mint'][:6])[:12]:12} {r['attention']:4} {r['news']:4} {r['telegram']:3}  {', '.join(r['lists'])}{' | ' + ', '.join(r['dex']) if r['dex'] else ''}")
        for h in r['headlines']: print(f"  {'':12}   news: {h[:100]}")
