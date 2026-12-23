"""Trend pulse: faster, wider, and able to tell a real trend from noise (owner 12-02: "our trending tracker needs to keep
improving... getting faster and having more sources to compare what's actually trending vs what is only getting
slight noise"; "whatever has the attention receives the volume").

1. More sources (free, no login), added to the full scan (narrative_scan.topics) and to the pulse:
   - investors: StockTwits trending symbols (with company names and a trending score), Yahoo Finance trending
     tickers, ApeWisdom (Reddit mention counts now vs 24h ago, stocks and crypto: velocity, not just volume).
     These carry stock stories (Buffett -> Berkshire was #1 on all three on 12-02) the crypto feeds miss.
   - x trends: trends24.in (a second X trends source next to getdaytrends).
   - press: Google News business and technology sections.
   - entertainment / culture: YouTube trending, Spotify daily chart, entertainment headlines (Google News, TMZ,
     Variety, Deadline, Billboard, Rolling Stone, IGN), Know Your Meme (owner 12-02: memes, pop culture, entertainment).
2. Pulse (every 4 min inside live_paper, between the ~20 min full scans): the fast sources only; a phrase that is
   not yet a topic becomes one at once when 2+ source families carry it, or when its mentions jumped >= 3x in 24h
   (ApeWisdom) with >= 50 mentions. New topics go straight to the fast watch stems and the 5-min attention farm.
3. Trend state for every topic, from its own history (live/topic_history.json, last 24h of scores; 'momentum' = score
   change vs ~1h ago):
   confirmed  >= 3 source families and seen for >= 30 min
   rising     new within 2h with >= 2 families, score up >= 25% vs ~1h ago, or mentions >= 3x in 24h
   fading     score <= 70% of its peak in the last 6h
   noise      everything else (one family, or a blip seen once)
   Buys record the state (feat['trend_state']); decisions.learn_short learns which states pay before anything is
   blocked (evidence first).
"""
import collections, html, json, os, re, time
import social_scan as SS
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
HIST = os.path.join(HERE, 'live', 'topic_history.json')
FAM = {'stocktwits': 'investors', 'yahoo trending': 'investors', 'apewisdom': 'investors', 'x trends': 'social',
       'youtube trending': 'entertainment', 'entertainment news': 'entertainment', 'spotify': 'entertainment', 'know your meme': 'culture',
       'bluesky': 'social', 'google news': 'press', 'news': 'press', 'google trends': 'search', 'wikipedia': 'search',
       'stock jump': 'markets'}                                     # cycle 12-23 21:33: a Yahoo-trending stock up JUMP % today
JUMP = 25.0
TICKERS = os.path.join(HERE, 'live', 'stock_tickers.json')          # {ticker: [company name, time of its last jump]}
SUFFIX = re.compile(r'\b(inc|corp|corporation|co|company|holdings?|group|ltd|plc|technologies|technology|class [ab]|-)\.?$', re.I)


def _name(title):
    """'Berkshire Hathaway Inc. - Class B' -> 'berkshire hathaway'; 'Marvell Technology Inc' -> 'marvell technology'."""
    n = re.split(r'\s+-\s+|,', html.unescape(title or ''))[0].strip()
    for _ in range(3): n = SUFFIX.sub('', n).strip(' .,')
    return n.lower()


_TICK = {}


def _get(*a, follow=False, **k):
    """SS.get plus the live trader's stop check before each fetch (audit 12-07 09:33: stop checks only ran when a feed
    yielded rows, so slow or empty feeds in a row left 67s gaps). Only on the thread that set the tick (the scan thread
    also reads these feeds and must not touch the trader's state)."""
    t = _TICK.get(threading.get_ident())
    if t:
        try: t()
        except Exception: pass
    if follow:                                         # cycle 12-11 15:33: Google News section feeds now answer 302 -> /rss/topics/<id>;
        import subprocess                              # SS.get does not follow redirects, so BUSINESS / TECHNOLOGY / ENTERTAINMENT were empty
        return subprocess.run(['curl', '-sL', '-m', '30', '-A', 'Mozilla/5.0', a[0]], capture_output=True, text=True).stdout
    return SS.get(*a, **k)


def tickers():
    try: return json.load(open(TICKERS))
    except Exception: return {}


def _stock_name(sym, known):
    """Company name of a ticker StockTwits did not list (Yahoo's own name; each ticker is looked up once)."""
    if sym in known: return known[sym][0]
    d = _get(f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=1d')
    try: m = d['chart']['result'][0]['meta']
    except Exception: return ''
    if m.get('instrumentType') != 'EQUITY': return ''
    return _name(m.get('longName') or m.get('shortName'))


def _moves(syms):
    """{ticker: today's change in %}, 20 tickers a call."""
    out = {}
    for i in range(0, len(syms), 20):                                # Yahoo refuses more than 20 tickers a call
        d = _get('https://query1.finance.yahoo.com/v8/finance/spark?symbols=' + ','.join(syms[i:i + 20]) + '&range=1d&interval=1d')
        for s, r in (d.items() if isinstance(d, dict) else []):
            try: out[s] = 100 * (float(r.get('fulldayPrice') or r['close'][-1]) / float(r['chartPreviousClose']) - 1)
            except Exception: pass
    return out


def investor_feeds():
    """Yields (feed, text, weight, velocity). velocity = mentions now / 24h ago (ApeWisdom) or 0."""
    names = {}; T0 = tickers(); T = dict(T0)
    d = _get('https://api.stocktwits.com/api/2/trending/symbols.json')
    for s in ((d or {}).get('symbols') or [] if isinstance(d, dict) else [])[:30]:
        n = _name(s.get('title')); names[s.get('symbol', '').replace('.', '-')] = n
        if n: yield 'stocktwits', n, float(s.get('trending_score') or 0), 0.0
    d = _get('https://query1.finance.yahoo.com/v1/finance/trending/US?count=25')
    # cycle 12-23 21:33: tickers StockTwits did not list had no name here and were dropped (17 of 25, GoPro at #1 among them): GoPro
    # rose 40% by 18:30, 'The GoPro Bull' coins ran from 18:34 (+921%, +1,263%), the topic came at 21:04 from ApeWisdom. Now Yahoo's own
    # name is used, and a trending stock up JUMP % today is a story by itself (second source family 'markets').
    syms = [q.get('symbol', '') for q in ((((d or {}).get('finance') or {}).get('result') or [{}])[0].get('quotes', []) if isinstance(d, dict) else [])]
    syms = [y for y in syms if re.fullmatch(r'[A-Z]{1,5}', y)]
    mv = _moves(syms)
    for y in syms:
        n = names.get(y) or _stock_name(y, T)
        if not n: continue
        T.setdefault(y, [n, 0]); yield 'yahoo trending', n, 1.0, 0.0
        if mv.get(y, 0) >= JUMP: T[y] = [n, int(time.time())]; yield 'stock jump', n, 1.0, 0.0
    if T != T0:
        try:
            with open(TICKERS + '.tmp', 'w') as f: json.dump(T, f, indent=0, sort_keys=True)
            os.replace(TICKERS + '.tmp', TICKERS)
        except Exception: pass
    for kind in ('all-stocks', 'all-crypto'):
        d = _get(f'https://apewisdom.io/api/v1.0/filter/{kind}/page/1')
        for r in ((d or {}).get('results') or [] if isinstance(d, dict) else [])[:30]:
            m, m0 = float(r.get('mentions') or 0), float(r.get('mentions_24h_ago') or 0)
            n = _name(r.get('name')) or r.get('ticker', '').split('.')[0].lower()
            if n and m >= 10: yield 'apewisdom', n, m, (m / m0 if m0 else (9.0 if m >= 50 else 0.0))


JUNK = re.compile(r'\b(official|music video|video|audio|visualizer|lyric[s]?|trailer|teaser|review|reaction|full episode|highlights|'
                  r'pre-order|in theaters|prime video|netflix|feat\.?|ft\.?|remix|live|episode|season \d+|part \d+)\b', re.I)


def culture_feeds():
    """Memes, pop culture and entertainment (owner 12-02: "don't forget memes, pop culture references, and
    entertainment"): YouTube trending US (kworb), Spotify US daily chart (kworb), entertainment headlines (Google News
    Entertainment, TMZ, Variety, Deadline, Billboard, Rolling Stone, IGN), Know Your Meme. Yields (feed, text, w, v)."""
    x = _get('https://kworb.net/youtube/trending/us.html', js=False) or ''
    for t in re.findall(r'<td class="text">(?:<div>)?<a[^>]*>([^<]+)</a>', x)[:40]:
        t = html.unescape(t); yield 'youtube trending', re.split(r'\s[|(\[]', t)[0], 0.0, 0.0
    x = _get('https://kworb.net/spotify/country/us_daily.html', js=False) or ''
    for row in re.findall(r'<td class="text mp"><div>(.*?)</div>', x)[:30]:
        t = html.unescape(re.sub(r'<[^>]+>', '', row))            # 'Artist - Song'
        for part in t.split(' - ')[:2]: yield 'spotify', re.sub(r'\s*\(.*', '', part).strip(), 0.0, 0.0
    for url in ('https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=en-US&gl=US&ceid=US:en', 'https://www.tmz.com/rss.xml',
                'https://variety.com/feed/', 'https://deadline.com/feed/', 'https://www.billboard.com/feed/', 'https://www.rollingstone.com/feed/',
                'https://www.ign.com/rss/articles/feed'):
        x = _get(url, js=False, follow='news.google.com' in url) or ''
        for t in re.findall(r'<item>.*?<title>(.*?)</title>', x, re.S)[:20]:
            yield 'entertainment news', html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', t)).rsplit(' - ', 1)[0], 0.0, 0.0
    import narrative_scan as NS                 # lab 12-09: only memes from the last 7 days (NS.kym_titles)
    for url in ('https://knowyourmeme.com/memes.rss', 'https://knowyourmeme.com/newsfeed.rss'):
        for t in NS.kym_titles(_get(url, js=False) or '')[:20]:
            yield 'know your meme', t, 0.0, 0.0


def fast_feeds():
    """The quick sources for the pulse. Yields (feed, text, weight, velocity)."""
    yield from investor_feeds()
    x = _get('https://trends24.in/united-states/', js=False) or ''
    for t in re.findall(r'class=trend-link[^>]*>([^<]+)<', x)[:30]: yield 'x trends', html.unescape(t), 0.0, 0.0
    x = _get('https://getdaytrends.com/united-states/', js=False) or ''
    for name in re.findall(r'<td class="main"><a[^>]*>(.*?)</a>', x)[:30]: yield 'x trends', html.unescape(name), 0.0, 0.0
    d = _get('https://public.api.bsky.app/xrpc/app.bsky.unspecced.getTrends')
    for t in ((d or {}).get('trends') or [] if isinstance(d, dict) else []):
        if t.get('status') != 'stale' and t.get('displayName'): yield 'bluesky', t['displayName'], float(t.get('postCount') or 0), 0.0
    yield from culture_feeds()
    for sec in ('', '/headlines/section/topic/BUSINESS', '/headlines/section/topic/TECHNOLOGY'):
        x = _get(f'https://news.google.com/rss{sec}?hl=en-US&gl=US&ceid=US:en', js=False, follow=True) or ''
        for t in re.findall(r'<item>.*?<title>(.*?)</title>', x, re.S)[:25]:
            yield 'google news', html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', t)).rsplit(' - ', 1)[0], 0.0, 0.0


def phrases_of(feed, text):
    import narrative_scan as NS
    whole = text.lstrip('#').strip().lower()
    if feed in ('stocktwits', 'yahoo trending', 'apewisdom', 'stock jump'): return {whole} if len(whole) >= 3 else set()
    if feed in ('spotify', 'know your meme'):            # artist / song / meme names are whole topics
        w = re.split(r'\s*[/:]\s*', whole)[0].strip()
        return {w} if 4 <= len(w) <= 40 and w not in NS.STOP else set()
    if feed == 'youtube trending':                      # a trending video title: its names ('gta 6', 'star wars') minus video words
        text = JUNK.sub(' ', text)
    ps = {p for p in NS.phrases(text) if ' ' in p}
    if feed in ('x trends', 'bluesky') and 4 <= len(whole) <= 40 and whole not in NS.STOP and NS.named(whole): ps.add(whole)   # audit 12-21 18:23
    return ps


def collect(feeds, tick=None):
    """{phrase: dict(feeds, fams, weight, velocity, example)}. tick: called when the feed changes (the live trader's
    stop checks; audit 12-06 22:48: the pulse took 34s with no stop check)."""
    out = collections.defaultdict(lambda: dict(feeds=set(), fams=set(), weight=0.0, velocity=0.0, example=''))
    last = None
    for feed, text, w, v in feeds:
        if tick and feed != last: tick(); last = feed
        for p in phrases_of(feed, text):
            o = out[p]; o['feeds'].add(feed); o['fams'].add(FAM.get(feed, 'social')); o['weight'] = max(o['weight'], w)
            o['velocity'] = max(o['velocity'], v); o['example'] = o['example'] or f'{feed}: {text[:90]}'
    return out


def pulse(known, tick=None):
    """New topics since the last full scan. known: set of current topic strings. Returns [topic dicts]."""
    new = []
    if tick: _TICK[threading.get_ident()] = tick
    try: got = collect(fast_feeds(), tick)
    finally: _TICK.pop(threading.get_ident(), None)
    for p, o in got.items():
        if p in known or any(p in k.split() or k in p for k in known if len(k) >= 5): continue
        if re.search(r'\b(etf|trust|fund|index|s&p|spdr|invesco|ishares)\b', p): continue     # funds are not stories
        hot = o['velocity'] >= 3 and o['weight'] >= 50
        # lab 12-10 02:03: a stock trending on all three investor feeds at once with rising mentions is a story, not noise
        # (Micron, the S&P 500's top gainer on 12-09 after its buyback news, was on StockTwits + Yahoo + ApeWisdom at 2.75x and never
        # became a topic; its MU-USDC pools spiked 1.7x with 'no story')
        three = len(o['feeds']) >= 3 and o['velocity'] >= 1.5
        if len(o['fams']) >= 2 or hot or three:
            score = 4 * min(len(o['fams']) - 1, 3) + 0.5 * (len(o['feeds']) - len(o['fams'])) + (4 if hot else 0) + 2
            new.append(dict(topic=p, score=round(score, 1), sources=sorted(o['feeds']), families=sorted(o['fams']), example=o['example'],
                            velocity=round(o['velocity'], 1), via='pulse'))
    return sorted(new, key=lambda t: -t['score'])[:10]


def _hist():
    try: return json.load(open(HIST))
    except Exception: return {}


def label(topics, now=None):
    """Adds 'state' (confirmed / rising / fading / noise) and 'velocity' to each topic dict, and saves the history."""
    now = now or time.time(); H = _hist()
    for t in topics:
        h = H.setdefault(t['topic'], [])
        h.append([int(now), t.get('score', 0)])
        h[:] = [x for x in h if now - x[0] < 86400][-300:]
        first = h[0][0]; ago = [s for ts, s in h if 2400 <= now - ts <= 5400]
        peak6 = max([s for ts, s in h if now - ts <= 6 * 3600] or [0])
        fams = len(t.get('families') or []) or (1 + int(t.get('score', 0) >= 8))
        vel = t.get('velocity') or 0; sc = t.get('score', 0)
        up = (sc >= 1.25 * ago[-1]) if ago else False
        t['momentum'] = round(sc - ago[-1], 1) if ago else None     # score change vs ~1h ago
        t['state'] = ('fading' if peak6 and sc <= 0.7 * peak6 and now - first > 3600 else
                      'confirmed' if fams >= 3 and now - first >= 1800 else
                      'rising' if (fams >= 2 and (now - first < 7200 or up)) or vel >= 3 else
                      'noise')
    for k in [k for k, v in H.items() if not v or now - v[-1][0] > 86400]: del H[k]
    try: json.dump(H, open(HIST, 'w'))
    except Exception: pass
    return topics


if __name__ == '__main__':
    t0 = time.time(); C = collect(fast_feeds())
    print(f'{len(C)} phrases from the fast sources in {time.time() - t0:.0f}s')
    for p, o in sorted(C.items(), key=lambda kv: (-len(kv[1]['fams']), -kv[1]['velocity']))[:25]:
        print(f"  {p:35} {', '.join(sorted(o['feeds']))}" + (f"  velocity {o['velocity']:.1f}x" if o['velocity'] else ''))


# ---------- Wikipedia view spikes (owner 12-02, "Add both"): a page jumping far above its own normal is the cleanest
# "this just went viral" alarm (Fiona the hippo: 60-90 views/day -> 84k on 11-19, 124k on 11-20, the day her coin
# launched). Wikimedia publishes yesterday's top-1,000 pages (floor ~7k views/day); a page with >= 20k views that was
# not in the list a week earlier, or is >= 5x its views then, has spiked. Two requests a day, cached.
SPIKES = os.path.join(HERE, 'live', 'wiki_spikes.json')
WIKI_SKIP = re.compile(r'^(Main_Page|Special:|Wikipedia:|Portal:|File:|Help:|Talk:|User:|Template:|Category:|Deaths_in_|List_of_|\d{4}_in_|XXX|Cleopatra)', re.I)


def _wiki_top(day):
    import urllib.request
    url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{day.strftime('%Y/%m/%d')}"
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'paper-trend-research/1.0'})
            d = json.loads(urllib.request.urlopen(req, timeout=20).read())
            return {a['article']: a['views'] for a in d['items'][0]['articles']}
        except Exception:
            continue
    return None


def wiki_spikes():
    """[(topic, views, x_vs_week_ago, article)] for yesterday (UTC); cached per day in live/wiki_spikes.json."""
    import datetime as dt
    y = dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1)
    try:
        C = json.load(open(SPIKES))
        if C.get('day') == str(y): return C['spikes']
    except Exception: pass
    now_l, ago = _wiki_top(y), _wiki_top(y - dt.timedelta(days=7))
    if not now_l or not ago: return []
    floor = min(ago.values())
    out = []
    for art, v in now_l.items():
        if v < 20000 or WIKI_SKIP.search(art): continue
        x = v / ago.get(art, floor)
        if art not in ago or x >= 5:
            name = html.unescape(art.replace('_', ' '))
            base, _, desc = name.partition(' (')                 # 'Fiona (hippopotamus)' -> 'fiona hippopotamus'
            topic = (base + (' ' + desc.rstrip(')') if desc and len(base.split()) == 1 else '')).lower()
            out.append((topic, v, round(x, 1), art))
    out.sort(key=lambda r: -r[2])
    json.dump(dict(day=str(y), spikes=out[:40]), open(SPIKES, 'w'))
    return out[:40]


# ---------- Scheduled events (owner 12-02, "Add both"): attention is predictable around dated events (a memorial or
# celebration of life, a launch, premiere, release, keynote, trial verdict, vote). Every 3h, Google News headlines for
# the top topics + the entertainment feeds go to the model, which returns events in the next 14 days with a date.
# An event within 72h boosts its topic (narrative_scan.topics) so its coins are linked and watched before the day.
EVENTS = os.path.join(HERE, 'live', 'events.json')
EVENT_PROMPT = """From these news headlines and snippets (today is {today} UTC, a {weekday}), list SCHEDULED future events in the next 14 days that
the public will pay attention to: memorials / celebrations of life / funerals, launches, product releases, premieres,
album / game / film releases, keynotes, award shows, big sports finals, trial verdicts, votes, listings, earnings.
Only events with a date you can tell from the headline (exact date, weekday or 'tomorrow' -> convert to YYYY-MM-DD).

HEADLINES:
{heads}

Reply with ONLY a JSON list of {{"topic": "<2-4 word name people use>", "event": "<under 10 words>", "date": "YYYY-MM-DD"}}."""


def events(top_topics=(), every_h=3):
    """Upcoming dated events, cached in live/events.json and refreshed every `every_h` hours."""
    import datetime as dt, subprocess
    try: C = json.load(open(EVENTS))
    except Exception: C = dict(t=0, events=[])
    today = dt.datetime.now(dt.timezone.utc).date()
    if time.time() - C.get('t', 0) < every_h * 3600:
        return [e for e in C['events'] if e.get('date', '') >= str(today)]
    heads = []
    GENERIC = ['celebration of life', 'memorial service this week', 'premiere date', 'launch date', 'release date this week',
               'livestream event', 'keynote this week', 'verdict expected']   # events outside today's topics (Fiona's memorial)
    for t in list(top_topics)[:15] + GENERIC:  # Bing News RSS: headline + the article's first lines, which carry the date
        x = SS.get('https://www.bing.com/news/search?q=' + re.sub(r'\s+', '+', t) + '&format=rss', js=False) or ''
        heads += [html.unescape(f'{h} | {d}')[:300] for h, d in re.findall(r'<item>.*?<title>(.*?)</title>.*?<description>(.*?)</description>', x, re.S)[:6]]
        time.sleep(0.3)
    heads += [text for feed, text, _, _ in culture_feeds() if feed == 'entertainment news'][:60]
    heads = list(dict.fromkeys(heads))[:260]
    try:
        import theme_linker as TL
        os.makedirs(TL.ROOM, exist_ok=True)
        r = subprocess.run(['claude', '-p', '--model', TL.MODEL, '--tools', '', '--strict-mcp-config', '--output-format', 'json'],
                           input=EVENT_PROMPT.format(today=today, weekday=today.strftime('%A'), heads='\n'.join('- ' + h for h in heads)), capture_output=True, text=True, cwd=TL.ROOM, timeout=240)
        txt = json.loads(r.stdout)['result']; ev = json.loads(txt[txt.index('['):txt.rindex(']') + 1])
        ev = [e for e in ev if isinstance(e, dict) and re.match(r'\d{4}-\d{2}-\d{2}$', str(e.get('date', ''))) and str(today) <= e['date'] <= str(today + dt.timedelta(days=14))]
    except Exception:
        ev = C.get('events', [])
    C = dict(t=time.time(), events=ev); json.dump(C, open(EVENTS, 'w'), indent=1)
    return ev
