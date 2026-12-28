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
     holders >= 200; top holders <= 35%; creator holds <= 5% (owner 12-02: creators are judged by supply held, not launch count);
     Jupiter organic score >= 30; >= 15 organic buyers in 6h; organic buys >= sells (1h or 6h).
Usage: python3 narrative_scan.py   (prints topics and qualifying coins; snapshot -> tracker_data/narrative_snapshots.jsonl)
"""
import json, os, re, sys, time, collections, datetime as dt, html, urllib.parse, threading
import social_scan as SS

HERE = os.path.dirname(os.path.abspath(__file__))
# tracker_data/ belongs to the hourly GitHub Action; anywhere else (live trader, scheduled cycles, tests) writes to live/
# (audit 12-02 15:49: both wrote tracker_data/narrative_cache.json, the 15:30 tracker push hit a merge conflict and was lost)
OUT = os.path.join(HERE, 'tracker_data' if os.environ.get('GITHUB_ACTIONS') else 'live')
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
three four five real prediction predictions things know backed trump-backed your you our their
stock stocks financial finance people person man woman men women life world-wide thread threads anon anons buy sell will'''.split())
STOP |= set('''bank banks banking crypto-friendly report reported reports billion trillion company's market's coin's today's year's new-york about above across act add again against age ago agree ahead air all almost alone along already also always among amount another answer any anyone anything appear area around art ask away back bad bag base be bear beat become bed before begin behind believe best better between beyond bill bit black blue board body book both box boy break bring brother build business but buy call came camp car card care carry case catch cause center chance change charge check child choice city class clear close club cold come common cook cool cost could count country course cover cross cup cut dark day dead deal dear death decide deep did die different do does dog done door double down draw dream dress drive drop dry due during each early earth east easy eat edge else end enough enter even event ever every exactly example eye face fact fail fall family far fast father fear feel feet few field fight figure fill final find fine fire firm fish five floor fly follow food foot force form fort forward free fresh friend front full fun future game gave get girl give glass go god gold gone good got great green ground group grow guess guy had hair half hand hang happen happy hard has hat have head hear heart heat heavy held help her here hers him his hit hold hole home hope horse hot hour house huge human hundred idea if image important inside into issue item job join jump keep key kid kill kind king know land large last late laugh law lay lead learn least leave left leg less let letter level lie light like line list listen little live long look lose lost lot love main major make man many map mark matter mean meet member memory middle might mile mind minute miss model moment money more morning most mother move movie much music must my name nation near need never next nice night none north not note nothing notice number off offer office often oil old once one only open order other out over own page paint pair paper part party pass past path pay peace pick picture piece place plant play point police poor power present press pretty prime problem program pull push put quick quiet race radio rain raise reach read ready reason red rest return rich ride right ring rise river road rock role room round rule run safe same save saw say school sea season seat second see seem send sense series serve set seven shape share she ship shop short shot should show side sign simple since sing single sister sit six size skin sky sleep small smile snow so soft some son song soon sort sound south space speak special spend sport spring stage stand star start stay step still stop story street strong student study style such summer sun sure system table take talk tax teach tell ten term test thank thing think third those though thought three through throw time tiny today together too took total touch toward town track train tree trip true try turn two type under unit until upon use used usual very video view voice wait walk wall want war warm watch water way wear weather west where white whole why wide wife win wind window winter wish within without word work worker wrong yard yeah yes yet young'''.split())   # common English words: title-case headlines capitalize them


NEG = re.compile(r'\b(crash\w*|plung\w*|halve[sd]?|collaps\w*|hack\w*|exploit\w*|drain\w*|lawsuit|sued|sues|fraud|scam|'
                 r'rug\w*|dump\w*|sell-?off|liquidat\w*|bankrupt\w*|probe|charged|arrest\w*|delist\w*|ban(?:s|ned)?|outage|tumbl\w*|sink\w*|slump\w*)\b', re.I)
POS = re.compile(r'\b(surg\w*|soar\w*|rall\w*|jump\w*|record|launch\w*|partner\w*|approv\w*|breakthrough|wins?|reclaims?|'
                 r'listing|lists|adopt\w*|bull\w*|gain\w*|tops|beats?|raises?|funding|deal)\b', re.I)
COMMON_CTX = set('''https http www com html status with from that this have will been they their more about after says said into over than also would could which while other there what when just like only some most were still being them into make made does even many much'''.split())
STOP |= set('''while whilst whenever because although unless whether whereas however meanwhile despite amidst therefore instead
otherwise anyway'''.split())   # audit 12-10 22:58: a sentence-opening 'While' became topic 'while' (4 feeds) and a coin of the day's theme
STOP |= set('''reportedly allegedly apparently finally recently currently possibly likely confirmed announced revealed
claims'''.split())   # review 12-11 01:24: 'reportedly' was topic #26 (3 families: 'Foreign Hackers Reportedly Breached ...'); reporting words are no story
STOP |= set('''they them their theirs we us our ours i me mine he him his she her hers it its you your yours who whom whose
which what that this these those not no nor any all some none each every both either neither one ones another other others
very really just only also even still yet ever never always again here there where when why how than then thus hence
been being have has had having do does did doing done get gets got gotten make makes made making go goes went going
can cannot could would should shall must might may will wont dont doesnt didnt isnt arent wasnt werent cant couldnt
like likes liked video videos photo photos clip clips post posts posted watch watching viral trending story stories
breaking exclusive update updates latest official officially new news report reports reported says said tells told'''.split())   # pronouns and filler that slipped through as topics ('they', 'like', 'video')
MAJORS = {'CBBTC', 'WBTC', 'BTC', 'ETH', 'WETH', 'SOL', 'WSOL', 'BNSOL', 'JITOSOL', 'MSOL', 'JUPSOL', 'XBTC', 'ZBTC'}


ROMAN = {'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9}   # audit 12-09 16:48: lone I / X / XI are words ('Elon Musk X Post'
                                                                                         # -> 'em 10', 'TRUMP SAYS I' -> 'says 1', 'MEETS XI' -> 'meets 11')


def named(s):
    """Audit 12-21 18:23: a whole X / Bluesky trend name is a topic only with one word that is not a stop word or a number: 'My 3'
    (X trends, 156,600 posts) became the topic 'my 3' (only 'whole not in STOP' was checked, for the phrase as one word). Over 2,079
    remembered topics since 11-30, the 11 made only of stop words / numbers ('the house', 'let me know', 'the 20%') linked no coin."""
    # audit 12-21 19:48: words in any script count ([^\W_]+, not [a-z0-9]+), so a Korean / Japanese X trend is not dropped as wordless
    return any(w not in STOP and not w.isdigit() for w in re.findall(r'[^\W_]+', (s or '').lower()))


def sequels(text):
    """Numbered titles as one topic: an acronym or a Title-Case name of 2-4 words followed by a number (1-2 digits) or a Roman
    numeral -> '<initials> <n>' ('GTA 6', 'GTA VI', 'Grand Theft Auto VI' -> 'gta 6'; 'Final Fantasy VII' -> 'ff 7')."""
    out = []
    for m in re.finditer(r"(?<![\w$])((?:[A-Z][a-z]+\s){2,4}|[A-Z]{2,5}\s?)(\d{1,2}|[IVX]{1,4})(?![\w.])", text):
        name, num = m.group(1).split(), m.group(2)
        if num.isalpha() and num.lower() not in ROMAN: continue
        if any(w.lower() in STOP for w in name): continue
        acr = name[0].lower() if len(name) == 1 else ''.join(w[0] for w in name).lower()
        if len(acr) >= 2: out.append(f"{acr} {num if num.isdigit() else ROMAN[num.lower()]}")
    return out


def phrases(text):
    """Capitalized words and 2-word names from a headline/post, lowercased; numbers and stopwords dropped."""
    from theme_linker import fold; text = fold(text)    # 12-20 17:30: 'Timothée Chalamet' was cut to the topic 'timoth chalamet'
    out = []
    ms = list(re.finditer(r"[A-Za-z][A-Za-z0-9'\-]{2,}", text)); words = [m.group() for m in ms]
    caps = [w for w in words if w[0].isupper() and w.lower() not in STOP]
    out += [re.sub(r"['’]s$", '', w.lower()).strip("'-") for w in caps]
    for (a, b), (ma, mb) in zip(zip(words, words[1:]), zip(ms, ms[1:])):
        if re.search(r'[,;.!?|\n]', text[ma.end():mb.start()]): continue   # lab 12-08 11:03: no pair across punctuation ('Mariah Carey, John Legend' made 'carey john')
        if a[0].isupper() and b[0].isupper() and a.lower() not in STOP and b.lower() not in STOP:
            out.append(f'{a.lower()} {b.lower()}')
    for w in words:                      # trend lab 12-03: sentence-case headlines hide the story in hyphenated words
        if '-' in w:                     # ('post-quantum', 'quantum-safe', 'quantum-resistant' -> 'quantum'; NSA story missed)
            out += [x for x in w.lower().strip("'-").split('-') if len(x) >= 5 and x not in STOP and x not in COMMON]
    out += sequels(text)                 # cycle 12-09 15:33: 'GTA 6', 'GTA VI', 'Grand Theft Auto VI' -> 'gta 6' (release day: 16 gaming
                                         # headlines, IGN, Wikipedia #1 page; 'gta' is 3 letters and the number was dropped, so no topic)
    out += [a + b for a, b in re.findall(r"(?<![\w$.])(\d{3})\(([a-z])\)", text)]   # cycle 12-08 18:33: '401(k)' -> '401k' (DOL crypto-in-401(k)
    return set(out)                                                                  # rule: 3 Telegram posts + CoinDesk, '401k' coins +1,551%; digit-led words were dropped)


def google_trends(geo='US'):
    x = SS.get(f'https://trends.google.com/trending/rss?geo={geo}', js=False) or ''
    items = []
    for it in re.findall(r'<item>(.*?)</item>', x, re.S):
        t = re.search(r'<title>(.*?)</title>', it, re.S); tr = re.search(r'<ht:approx_traffic>(.*?)</ht:approx_traffic>', it)
        heads = [html.unescape(h) for h in re.findall(r'<ht:news_item_title>(.*?)</ht:news_item_title>', it, re.S)]
        if t: items.append((html.unescape(t.group(1)).strip(), tr.group(1) if tr else '', heads))
    return items


FAMILY = {'news': 'press', 'google news': 'press', 'google trends': 'search', 'wikipedia': 'search', 'hacker news': 'forum',
          '4chan /biz/': 'forum', 'telegram': 'social', 'x (j7)': 'social', 'polymarket': 'markets', 'coingecko': 'markets',
          'urban dictionary': 'culture', 'x trends': 'social', 'know your meme': 'culture', 'bluesky': 'social',
          'mastodon': 'social', 'tiktok': 'social', 'lemmy': 'forum', 'coinmarketcap search': 'markets', 'runner words': 'markets',
          'stocktwits': 'investors', 'yahoo trending': 'investors', 'apewisdom': 'investors', 'stock jump': 'markets',   # investors: trend_pulse.py (12-02)
          'youtube trending': 'entertainment', 'entertainment news': 'entertainment', 'spotify': 'entertainment',
          'wikipedia spike': 'search', 'scheduled event': 'calendar', 'gaming news': 'gaming'}   # gaming: 12-03 (Rockstar, Game Informer Vault)   # trend_pulse.wiki_spikes / events (12-02)


def extra_feeds():
    """More free attention sources (ideas from the open-source cashcow.exe trend detector). Yields (feed, text)."""
    d = SS.get('https://gamma-api.polymarket.com/markets?active=true&closed=false&order=volume24hr&ascending=false&limit=30')
    for m in (d if isinstance(d, list) else []):
        if isinstance(m, dict) and m.get('question'): yield 'polymarket', m['question']
    y = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)).strftime('%Y/%m/%d')
    d = SS.get(f'https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{y}')
    try:
        for a in d['items'][0]['articles'][:60]:
            t = a['article']
            if ':' in t or t in ('Main_Page',) or t.startswith('Deaths_in'): continue
            yield 'wikipedia', t.replace('_', ' ')
    except Exception:
        pass
    d = SS.get('https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage=30')
    for h in ((d or {}).get('hits') or [] if isinstance(d, dict) else []):
        if h.get('title'): yield 'hacker news', h['title']
    d = SS.get('https://a.4cdn.org/biz/catalog.json')
    for p in (d if isinstance(d, list) else []):
        for t in (p.get('threads') or [])[:40]:
            txt = html.unescape(re.sub(r'<[^>]+>', ' ', (t.get('sub') or '') + ' ' + (t.get('com') or '')))[:300]
            if txt.strip(): yield '4chan /biz/', txt
    d = SS.get('https://api.urbandictionary.com/v0/words_of_the_day')
    for w in ((d or {}).get('list') or [] if isinstance(d, dict) else [])[:10]:
        yield 'urban dictionary', w.get('word', '')
    x = SS.get('https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en', js=False) or ''
    for t in re.findall(r'<item>.*?<title>(.*?)</title>', x, re.S)[:40]:
        yield 'google news', html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', t)).rsplit(' - ', 1)[0]
    # Gaming press (12-03: Rockstar +1114% and VAULT, GameStop's Game Informer Vault, ran on gaming news we didn't read)
    for url in ('https://www.ign.com/rss/articles/feed', 'https://www.gamespot.com/feeds/news/', 'https://www.pcgamer.com/rss/',
                'https://www.eurogamer.net/feed', 'https://www.gamesradar.com/feeds.xml'):
        x = SS.get(url, js=False) or ''
        for t in re.findall(r'<item>.*?<title>(.*?)</title>', x, re.S)[:25]:
            yield 'gaming news', html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', t)).strip()


PUBLISHERS = set('yahoo times post journal reuters bloomberg cnbc cnn bbc guardian forbes fortune barron barrons wsj fool motley axios politico verge wired tribune herald gazette daily weekly magazine coindesk cointelegraph decrypt'.split())


def drill_down(parents, n=8, per=5, min_pubs=3):
    """Trend lab 12-05: the story INSIDE a trending topic. Our feeds had 'openai' and 'quantum', but not Martin Shkreli's
    'OpenAI revealed P=BQP' claim (12-04 20:05, a dozen outlets), and the P=NP joke coins ran unlinked (P=NIS +25,900%,
    B=LLS, Polynomial Coin, i=nu). For the top-n topics, Google News search (last 12h) -> names / terms carried by 3+
    publishers that are not common words. first_t = the earliest of those headlines, so the fresh-story clock starts at
    the story, not when we found it."""
    import email.utils
    out, seen = [], set(parents)
    for parent in parents[:n]:
        try:
            x = SS.get('https://news.google.com/rss/search?q=%22' + urllib.parse.quote(parent) + '%22+when:12h&hl=en-US&gl=US&ceid=US:en', js=False) or ''
        except Exception:
            continue
        pubs = collections.defaultdict(set); ex = {}; first = {}; named = set()
        for t, d, src in re.findall(r'<item>.*?<title>(.*?)</title>.*?<pubDate>(.*?)</pubDate>.*?<source[^>]*>(.*?)</source>', x, re.S):
            t = html.unescape(t).rsplit(' - ', 1)[0]
            ws_ = re.findall(r"[A-Za-z][A-Za-z0-9'=\-]+", t)
            if ws_ and sum(w[0].isupper() for w in ws_[1:]) <= 0.4 * max(1, len(ws_) - 1):   # sentence-case headline: its capitalised
                named |= {re.sub(r"['’]s$", '', w.lower()) for w in ws_[1:] if w[0].isupper()}   # words are names ('Shkreli'), not 'Delays'
            try: ts = email.utils.parsedate_to_datetime(d).timestamp()
            except Exception: ts = time.time()
            for ph in phrases(t):
                ws = ph.split()
                if ph in parent or parent in ph or any(w in STOP or w in COMMON or w in PUBLISHERS for w in ws) or len(ph) < 3: continue
                pubs[ph].add(src); ex.setdefault(ph, t); first[ph] = min(first.get(ph, ts), ts)
        best = sorted((p_ for p_ in pubs if len(pubs[p_]) >= min_pubs and p_ not in seen and all(w in named for w in p_.split())), key=lambda p_: -len(pubs[p_]))
        best = [p_ for p_ in best if not any(p_ != q and p_ in q.split() for q in best)][:per]   # 'martin shkreli' over 'shkreli'
        for p_ in best:
            seen.add(p_); out.append(dict(topic=p_, sources=[f"news drill-down of '{parent}'"], example=ex[p_][:110], first_t=first[p_]))
        time.sleep(1)
    return out


def viral_feeds():
    """Memes and viral social stories, not just news: X trending topics with post counts (getdaytrends, US and
    worldwide) and Know Your Meme (newly confirmed memes + meme news). Most meme runners are named after a cat, dog,
    catchphrase or viral clip that is everywhere on social media; these catch them. Yields (feed, text, posts)."""
    for geo in ('united-states', ''):
        x = SS.get(f'https://getdaytrends.com/{geo}/' if geo else 'https://getdaytrends.com/', js=False) or ''
        for name, vol in re.findall(r'<td class="main"><a[^>]*>(.*?)</a>(?:<div class="desc"><span[^>]*>([^<]*)</span>)?', x)[:50]:
            m = re.match(r'([\d.]+)\s*([KM]?)', vol or '')
            posts = float(m.group(1)) * {'K': 1e3, 'M': 1e6, '': 1}[m.group(2)] if m else 0
            yield 'x trends', html.unescape(name), posts
    d = SS.get('https://public.api.bsky.app/xrpc/app.bsky.unspecced.getTrends')            # Bluesky trending (post counts)
    for t in ((d or {}).get('trends') or [] if isinstance(d, dict) else []):
        if t.get('status') != 'stale' and t.get('displayName'): yield 'bluesky', t['displayName'], float(t.get('postCount') or 0)
    d = SS.get('https://mastodon.social/api/v1/trends/tags?limit=20')                        # Mastodon trending hashtags
    for t in (d if isinstance(d, list) else []):
        if isinstance(t, dict) and t.get('name'):
            yield 'mastodon', '#' + t['name'], float(sum(int(h.get('uses') or 0) for h in (t.get('history') or [])[:2]))
    d = SS.get('https://mastodon.social/api/v1/trends/links?limit=20')
    for t in (d if isinstance(d, list) else []):
        if isinstance(t, dict) and t.get('title'): yield 'mastodon', t['title'], 0
    d = SS.get('https://www.tiktok.com/node/share/discover')                                  # TikTok Discover: trending hashtags + views
    for b in ((d or {}).get('body') or [] if isinstance(d, dict) else []):
        for c in (b.get('exploreList') or []):
            it = c.get('cardItem') or {}; ttl = it.get('title') or ''
            # review 12-11 01:24: Discover is a pinned list (9 hashtags in 10 days: TikTok Shop / TikTok GO / Black Friday campaigns, IDs
            # from 2021-2026, 8 of the top 40 topics, 0 trades or shadows). A hashtag counts only when it is not TikTok's own campaign and
            # was created in the last 30 days (the challenge id's top 32 bits are its creation time; old-format ids are pre-2019)
            cid = int(str((it.get('extraInfo') or {}).get('challengeId') or 0) or 0) if str((it.get('extraInfo') or {}).get('challengeId') or '0').isdigit() else 0
            low = ttl.lower().lstrip('#')
            if 'tiktok' in low or low.startswith('tt') or time.time() - (cid >> 32) > 30 * 86400: continue
            if ttl.startswith('#'): yield 'tiktok', ttl, float((it.get('extraInfo') or {}).get('views') or 0) / 100   # views >> posts
    d = SS.get('https://lemmy.world/api/v3/post/list?sort=TopDay&limit=30')                  # Lemmy (Reddit-like) top posts today
    for p in ((d or {}).get('posts') or [] if isinstance(d, dict) else []):
        if p.get('post', {}).get('name'): yield 'lemmy', p['post']['name'], 0
    for url in ('https://knowyourmeme.com/memes.rss', 'https://knowyourmeme.com/newsfeed.rss'):
        for t in kym_titles(SS.get(url, js=False) or '')[:30]:
            yield 'know your meme', t, 0


KYM_MAX_DAYS = 7


def kym_titles(x, max_days=KYM_MAX_DAYS):
    """Know Your Meme RSS titles published in the last `max_days` (lab 12-09 05:03): the 'confirmed' feed's newest entry was 15 days
    old (11-24) yet its entries took the top meme slots and linked JUP / JLP to 'Jupiter Incident 2011'. Items without a date stay."""
    import email.utils
    out = []
    for it in re.findall(r'<item>(.*?)</item>', x, re.S):
        m = re.search(r'<title>(.*?)</title>', it, re.S)
        if not m: continue
        d = re.search(r'<pubDate>(.*?)</pubDate>', it, re.S)
        try:
            if d and time.time() - email.utils.parsedate_to_datetime(d.group(1).strip()).timestamp() > max_days * 86400: continue
        except Exception: pass
        out.append(html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', m.group(1))).strip())
    return out


ALL_TOPICS = []
LEARNED = os.path.join(HERE, 'tracker_data', 'learned.json')
try: COMMON = {w.strip() for w in open(os.path.join(HERE, 'common_words.txt')) if w.strip() and not w.startswith('#')}
except Exception: COMMON = set()
COMMON |= set('bull bulls bullish bullrun bearish dump dumps dip dips rekt fomo hodl wagmi ngmi'.split())   # cycle 12-12 21:33: market-mood words
# are no themes ('bear' was already common, 'bull' was not): 'bull' (4chan /biz/ + a Telegram weekly digest) became a topic and its stem
# linked 'The White Bullfrog' (+3,078%) as a coin of the day; 11 of 1,517 logged coin names start with 'bull' (Bully, Bullseyes, ...), none
# about a story. Multi-word topics keep the word in their phrase ('chicago bulls' still matches as a phrase).
COMMON |= set('reward rewards airdrop airdrops giveaway giveaways presale whitelist referral referrals cashback staking callout callouts'.split())
COMMON |= set('props happening'.split())   # review 12-28: everyday words from Telegram posts; 'props' took the PUMP coin in the 40-coin test
# review 12-13 01:24: crypto promo words are no themes either: 'rewards' (#15, google trends + a Telegram post 'anyone can earn Callout
# Rewards') linked WHAT THE CRAP (a Heartbeat-pad coin) as 'trend watch #10' that 'passes every check' (only the lessons skipped it);
# 'callouts' was a coin of the day from the junk topic 'while'. Of 1,558 logged coin names only 2 'Callout' coins lose a link (to that one).
COIN_SRC = {'know your meme', 'runner words', 'coingecko', 'coinmarketcap search', 'x (j7)'}   # written by runner_postmortem.py (source weights, runner words)


def learned():
    try: return json.load(open(LEARNED))
    except Exception: return {}


DROPPED = []   # everyday words dropped by the one-story check (last topics() call; for the lab)
SAME_STORY = []   # (phrase, feed) skipped because that headline already counted for the phrase (last topics() call; for the lab)


def story_key(text):
    """A headline's identity across feeds: lowercase words, outlet suffix (' - Variety') and HTML dropped, first 12 words."""
    t = re.sub(r'<[^>]+>', ' ', html.unescape(text or ''))
    if ' - ' in t and len(t.rsplit(' - ', 1)[1]) <= 40: t = t.rsplit(' - ', 1)[0]
    w = re.findall(r'[a-z0-9]+', t.lower())
    return ' '.join(w[:12]) if len(w) >= 5 else ''       # a list entry ('Microsoft' on StockTwits, Yahoo, ApeWisdom) is each feed's own signal


def topics():
    DROPPED.clear()
    src = collections.defaultdict(set); count = collections.Counter(); example = {}; tone = collections.defaultdict(lambda: [0, 0]); news_heads = collections.defaultdict(list)
    ctx = collections.defaultdict(collections.Counter)   # words that appear alongside each topic (for linking coins)
    SAME_STORY.clear(); used = set()
    def dup(p, feed, text):                              # lab 12-09 14:03: one headline syndicated to two feeds counted as two independent
        k = (p, story_key(text))                         # families ('entertainment news' + 'google news'), so one Aaron Carter headline made
        if not k[1] or k not in used: used.add(k); return False   # 4 top-40 topics ('allegedly found', 'scene prescription', ...)
        SAME_STORY.append((p, feed)); return True
    def mood(p, text):
        tone[p][0] += len(NEG.findall(text)); tone[p][1] += len(POS.findall(text))
        for w in re.findall(r"[a-z][a-z0-9\-]{3,}", text.lower()):
            if w not in STOP and w not in p.split(): ctx[p][w] += 1
    for s, title, full in SS.news_items():
        for p in phrases(title):
            if dup(p, 'news', title): continue
            src[p].add('news'); count[p] += 1; example.setdefault(p, title); mood(p, full)
            if title[:110] not in news_heads[p] and len(news_heads[p]) < 4: news_heads[p].append(title[:110])   # 12-05: sub-stories (bitcoin -> 'freeze Satoshi's coins') for the linker
    for ch, post in SS.telegram_posts():
        for p in phrases(post[:400]):
            if dup(p, 'telegram', post[:400]): continue
            src[p].add('telegram'); count[p] += 1; example.setdefault(p, post[:120]); mood(p, post[:400])
    for feed, text in extra_feeds():
        for p in phrases(text):
            if dup(p, feed, text): continue
            src[p].add(feed); count[p] += 1; example.setdefault(p, f'{feed}: {text[:90]}'); mood(p, text)
        if feed in ('wikipedia', 'urban dictionary') and len(text) >= 4:   # whole titles are topics too
            p = text.lower(); src[p].add(feed); count[p] += 1; example.setdefault(p, f'{feed}: {text}')
    posts = collections.Counter()
    try:
        for feed, text, n in viral_feeds():
            whole = text.lstrip('#').lower()
            # whole meme / trend names and 2-word names only: title-case meme headlines leak common single words
            ps = {p for p in phrases(text) if ' ' in p} | ({whole} if 4 <= len(whole) <= 40 and whole not in STOP and named(whole) else set())
            short = re.split(r'\s*[/(:]\s*', text)[0].strip().lower()        # 'Snow Leopard Paws at You / ...' -> first part
            if feed == 'know your meme':   # the meme's own name only ('Snow Leopard Paws at You'), not headline fragments
                ps = {short} if 4 <= len(short) <= 40 and short not in STOP else set()
            if text.startswith('#'):   # #CatsOfX -> 'cats of x' too
                ps.add(re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', text[1:]).lower())
            for p in ps:
                if dup(p, feed, text): continue
                src[p].add(feed); count[p] += 1 + (n >= 2e4) + (n >= 1e5); posts[p] = max(posts[p], n)
                example.setdefault(p, f'{feed}: {text}' + (f' ({n:,.0f} posts)' if n else ''))
    except Exception as e:
        print('viral feeds:', e, file=sys.stderr)
    velocity = collections.Counter()
    try:                                  # trend_pulse (owner 12-02: more sources, real trend vs noise): investor chatter with
        import trend_pulse as TP          # 24h velocity, a second X trends source, Google News business / tech sections
        for feed, text, w, v in TP.fast_feeds():
            if feed in ('bluesky', 'know your meme'): continue                                   # already counted above
            for p in TP.phrases_of(feed, text):
                if dup(p, feed, text): continue
                src[p].add(feed); count[p] += 1; velocity[p] = max(velocity[p], v if w >= 50 else 0)
                example.setdefault(p, f'{feed}: {text[:90]}')
    except Exception as e:
        print('trend pulse feeds:', e, file=sys.stderr)
    spike_x = {}
    try:                                   # Wikipedia pages far above their own normal (trend_pulse.wiki_spikes, 12-02)
        for topic, views, x, art in TP.wiki_spikes():
            src[topic].add('wikipedia spike'); count[topic] += 2; spike_x[topic] = x
            example.setdefault(topic, f'Wikipedia: {art.replace("_", " ")} {views:,} views yesterday ({x:.0f}x its normal)')
    except Exception as e:
        print('wiki spikes:', e, file=sys.stderr)
    for geo in ('US', 'GB'):
        for title, traffic, heads in google_trends(geo):
            ps = {title.lower()} | phrases(title) | set().union(*[phrases(h) for h in heads[:2]]) if heads else {title.lower()} | phrases(title)
            for p in ps: src[p].add('google trends'); count[p] += 2; example.setdefault(p, f'Google Trends {geo}: {title} ({traffic} searches)')
    cmc = SS.get('https://api.coinmarketcap.com/data-api/v3/topsearch/rank')               # most-searched coins on CoinMarketCap
    for c in (((cmc or {}).get('data') or {}).get('cryptoTopSearchRanks') or [] if isinstance(cmc, dict) else [])[:30]:
        n = (c.get('name') or '').lower()
        if n and n not in STOP: src[n].add('coinmarketcap search'); count[n] += 1; example.setdefault(n, 'CoinMarketCap top search')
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
    L = learned()
    for w, info in (L.get('runner_words') or {}).items():          # words shared by recent runners' names
        src[w].add('runner words'); count[w] += 2; example.setdefault(w, f"in the names of {info.get('n', 2)} recent runners")
    weights = L.get('source_weights') or {}
    ranked = []
    for p, s in src.items():
        if len(p) < 4 or p.isdigit(): continue
        if ' ' not in p and (p in COMMON or p.replace("'", '') in COMMON or p.split("'")[0] in STOP) and len(s) < 4 and not (s & COIN_SRC): continue   # 'everything', 'leader': everyday words, not themes
        if ' ' not in p and (p in COMMON or p.replace("'", '') in COMMON) and not (s & COIN_SRC) and 'scheduled event' not in s:
            # lab 12-08 05:03: an everyday word on 4+ feeds is still no theme unless its texts share ONE story ('everything' #5 from
            # 4 unrelated items: a Wikipedia page 'You Can See Everything', news...; 'michael' #10). Same idea as news_hits.
            top = max((k for w, k in ctx[p].items() if w not in COMMON and w not in COMMON_CTX), default=0)
            if top < max(2, 0.3 * count[p]):
                DROPPED.append((p, count[p], top)); continue
        fams = {FAMILY.get(x, 'social') for x in s}
        # corroboration by independent families (one family = 0, three or more saturate), small bonus for extra feeds
        score = 4 * min(len(fams) - 1, 3) + 0.5 * (len(s) - len(fams)) + min(count[p], 8) / 2
        score += 2 * (posts[p] >= 1e5) + (posts[p] >= 2e4) + 2 * ('know your meme' in s)   # social virality, not just press
        score += 3 * (velocity[p] >= 3)                   # mentions >= 3x in 24h (ApeWisdom): attention arriving, not standing
        score += 2 * (spike_x.get(p, 0) >= 5) + 2 * (spike_x.get(p, 0) >= 30)   # Wikipedia views jumped vs a week ago
        score += 3 * sum(min(2.0, max(0.5, weights.get(x, 1.0))) - 1 for x in s)   # sources that found past runners count more
        neg, pos = tone[p]
        if len(fams) >= 2 or count[p] >= 3 or 'know your meme' in s or 'runner words' in s:   # a newly confirmed meme counts on its own
            related = [w for w, k in ctx[p].most_common(12) if w not in COMMON_CTX][:6]
            ranked.append(dict(topic=p, score=round(score, 1), sources=sorted(s), families=sorted(fams), mentions=count[p], example=example.get(p, ''), heads=news_heads.get(p, [])[:4], posts=posts[p],
                               viral_meme='know your meme' in s or posts[p] >= 1e5, velocity=round(velocity[p], 1),
                               negative=neg > pos, tone=f'{pos} positive / {neg} negative words', related=related))
    try:                                   # scheduled events in the next 72h (trend_pulse.events, 12-02): boost or add their topic
        import datetime as dt2
        now_d = dt2.datetime.now(dt2.timezone.utc).date()
        for e in TP.events([r['topic'] for r in sorted(ranked, key=lambda r: -r['score'])[:15]]):
            days = (dt2.date.fromisoformat(e['date']) - now_d).days
            if days > 3: continue
            et = e['topic'].lower(); hit = next((r for r in ranked if r['topic'] == et or et in r['topic'] or r['topic'] in et), None)
            note = f"scheduled: {e['event']} on {e['date']}"
            if hit: hit['score'] += 3; hit['sources'] = sorted(set(hit['sources']) | {'scheduled event'}); hit['event'] = dict(e, in_days=days)
            else: ranked.append(dict(topic=et, score=8.0, sources=['scheduled event'], families=['calendar'], mentions=1, example=note, posts=0,
                                     viral_meme=False, negative=False, tone='', related=[], event=dict(e, in_days=days)))
    except Exception as e:
        print('events:', e, file=sys.stderr)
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
LOOSE = dict(liq=4e3, mcap=2.5e4, age_h=0.25, holders=75, top=55, dev_pct=10, dev_mints=50, organic=10, buyers6h=4, flow='any',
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
        f"organic score >= {L['organic']}": (t.get('organicScore') or 0) >= L['organic'],
        f">= {L['buyers6h']} organic buyers (6h)": (s6.get('numOrganicBuyers') or 0) >= L['buyers6h'],
        'buying >= selling': flow_ok,
    }
    return c, age_h



CACHE = os.path.join(OUT, 'narrative_cache.json')
VIRAL_OVERRIDE = 1_000_000   # owner 12-02: "allow viral posts over 1M views to override the serial launcher rule" (only that rule)


def _cache():
    try: return json.load(open(CACHE))
    except Exception: return dict(tweets={}, meta={})


_SAVE_LOCK = threading.Lock()


def save_cache(cache):
    """Audit 12-11 22:48: the scan (background thread) and the live trader's viral watch / runner sweep (main loop) each loaded the
    post cache, worked, then wrote it back whole with open(CACHE, 'w'): the later writer dropped the other's new posts, and a read
    during a write got a half file (-> empty cache -> saved wiped). Now: merge with the file as it is (newest read of each post
    wins; a failed read never replaces a good one), atomic write."""
    with _SAVE_LOCK:
        D = _cache(); T = D.setdefault('tweets', {})
        for k, v in (cache.get('tweets') or {}).items():
            w = T.get(k)
            if k not in T or not w or (v and (v.get('fetched') or 0) >= (w.get('fetched') or 0)): T[k] = v
        for k, v in cache.items():
            if k != 'tweets': D[k] = v
        tmp = f"{CACHE}.{os.getpid()}.{threading.get_ident()}.tmp"
        with open(tmp, 'w') as f: json.dump(D, f)
        os.replace(tmp, CACHE)


TWEET_REFRESH = ((6, 900), (48, 3600))   # lab 12-11 17:03: post age under N hours -> read its views / likes again every S seconds


def tweet(url, cache):
    """Text and likes of an X post linked by a coin (free fxtwitter API). Cached; young posts are re-read (lab 12-11 17:03:
    the first reading was kept forever, so a post fetched minutes after it went up stayed at its first count: @elonmusk's post
    behind CNT +652% cached at 18,877 views, 1.43M now; of 183 posts < 72h old linked by missed runners since 12-09, 4 were
    viral in the cache and 12 are viral now; 96 of 112 posts read when under 6h old had under half their current views)."""
    m = re.search(r'(?:x|twitter)\.com/([A-Za-z0-9_]+)/status/(\d+)', url or '')
    if not m: return None
    tid = m.group(2); w = cache['tweets'].get(tid)
    try: age_h = (time.time() - ((int(tid) >> 22) + 1288834974657) / 1000) / 3600   # X post ids carry their creation time
    except Exception: age_h = 1e9
    every = next((s for h, s in TWEET_REFRESH if age_h < h), None)
    stale = bool(w) and every is not None and time.time() - (w.get('fetched') or 0) > every
    if tid not in cache['tweets'] or (w and 'quote_views' not in w) or stale \
            or (w and (w.get('quote_views') or 0) >= 1_000_000 and 'quote_url' not in w):   # lab 12-14 17:03: re-read once for the quoted post's link and date
        d = SS.get(f'https://api.fxtwitter.com/{m.group(1)}/status/{tid}')
        t = (d or {}).get('tweet') if isinstance(d, dict) else None
        if not t and w:                              # a failed re-read keeps the last good reading (and waits a full interval)
            w['fetched'] = time.time(); w.setdefault('quote_url', None)   # audit 12-14 19:48: else the quote-link re-read was retried on every call
            time.sleep(0.3); return w
        cache['tweets'][tid] = dict(fetched=time.time(), author=(t.get('author') or {}).get('screen_name'), text=(t.get('text') or '')[:500], likes=t.get('likes') or 0,
                                    retweets=t.get('retweets') or 0, views=t.get('views') or 0, created=t.get('created_at'),
                                    followers=(t.get('author') or {}).get('followers'),   # cycle 12-13 03:33: big-account posts (live_paper.big_post)
                                    quote_views=(t.get('quote') or {}).get('views') or 0, quote_text=((t.get('quote') or {}).get('text') or '')[:120],
                                    quote_author=((t.get('quote') or {}).get('author') or {}).get('screen_name'),
                                    quote_url=(t.get('quote') or {}).get('url'), quote_created=(t.get('quote') or {}).get('created_at'),
                                    quote_likes=(t.get('quote') or {}).get('likes') or 0,
                                    parent=f"https://x.com/{t['replying_to']}/status/{t['replying_to_status']}" if t.get('replying_to') and t.get('replying_to_status') else None) if t else None
        time.sleep(0.3)
    return cache['tweets'][tid]


def description(uri, cache):
    """pump.fun metadata description via the Pinata IPFS gateway (ipfs.io no longer serves files directly). Cached."""
    cid = (uri or '').rstrip('/').split('/ipfs/')[-1] if '/ipfs/' in (uri or '') else None
    if not cid: return ''
    if cid not in cache['meta']:
        d = SS.get(f'https://gateway.pinata.cloud/ipfs/{cid}')
        cache['meta'][cid] = ((d or {}).get('description') or '')[:400] if isinstance(d, dict) else ''
        time.sleep(0.2)
    return cache['meta'][cid]


PUMP_HOT = os.path.join(HERE, 'live', 'pump_hot.json')


def pump_hot(max_age=300):
    """The hot pump.fun coins (owner 12-02: "you need to be watching the trending coins on pump.fun, that's where I am
    finding these, mostly the hot coins"). pump.fun's own list API now 404s, so: GeckoTerminal's pump.fun bonding-curve
    pools by 24h volume and PumpSwap (graduated pump coins) by 24h volume and by trade count, plus pump.fun live streams.
    Cached 5 min (GeckoTerminal rate-limits hard). Returns {mint: dict(sources, name, h1, vol24)}."""
    try:
        C = json.load(open(PUMP_HOT))
        if time.time() - C.get('t', 0) < max_age: return C['coins']
    except Exception: C = dict(t=0, coins={})
    out = {}
    for dex, sort in (('pump-fun', 'h24_volume_usd_desc'), ('pumpswap', 'h24_volume_usd_desc'), ('pumpswap', 'h24_tx_count_desc')):
        d = SS.get(f'https://api.geckoterminal.com/api/v2/networks/solana/dexes/{dex}/pools?sort={sort}&page=1')
        for p in ((d or {}).get('data') or [] if isinstance(d, dict) else []):
            try:
                mint = p['relationships']['base_token']['data']['id'].replace('solana_', ''); a = p['attributes']
                x = out.setdefault(mint, dict(sources=[], name=a.get('name', ''), h1=float(a['price_change_percentage'].get('h1') or 0),
                                              vol24=float(a['volume_usd'].get('h24') or 0)))
                x['sources'].append(f'pump.fun hot ({dex} {sort.split("_")[1]})')
            except Exception: continue
        time.sleep(2.5)
    for dur in ('6h',):                                # GeckoTerminal trending (6h = DexScreener's 6h trending view; its site blocks automation)
        time.sleep(4); d = SS.get(f'https://api.geckoterminal.com/api/v2/networks/solana/trending_pools?duration={dur}&page=1')
        if isinstance(d, dict) and 'status' in d: time.sleep(15); d = SS.get(f'https://api.geckoterminal.com/api/v2/networks/solana/trending_pools?duration={dur}&page=1')   # 429: once more
        for p in ((d or {}).get('data') or [] if isinstance(d, dict) else []):
            try:
                mint = p['relationships']['base_token']['data']['id'].replace('solana_', ''); a = p['attributes']
                x = out.setdefault(mint, dict(sources=[], name=a.get('name', ''), h1=float(a['price_change_percentage'].get('h1') or 0),
                                              vol24=float(a['volume_usd'].get('h24') or 0)))
                x['sources'].append(f'trending {dur}')
            except Exception: continue
        time.sleep(2.5)
    try:                                               # graduations in the last 2h (PumpPortal stream, running inside live_paper)
        import pump_stream
        for m, g in pump_stream.snapshot()['graduated'].items():
            if time.time() - g['t'] < 7200: out.setdefault(m, dict(sources=[], name='', h1=0, vol24=0))['sources'].append('pump.fun graduated')
    except Exception: pass
    d = SS.get('https://frontend-api-v3.pump.fun/coins/currently-live?limit=60&offset=0&includeNsfw=false')
    for c in (d if isinstance(d, list) else []):
        if isinstance(c, dict) and c.get('mint') and float(c.get('usd_market_cap') or 0) >= 20000:
            out.setdefault(c['mint'], dict(sources=[], name=c.get('name', ''), h1=0, vol24=0))['sources'].append('pump.fun livestream')
    if out or not C.get('coins'):
        C = dict(t=time.time(), coins=out)
        try: json.dump(C, open(PUMP_HOT, 'w'))
        except Exception: pass
    return C['coins']


def movers():
    """Coins moving right now, whatever their name: pump.fun most active, Jupiter trending / top traded, GeckoTerminal
    trending + new pools, DexScreener profiles / boosts / CTOs. Returns {mint: dict(sources, twitter, website, meta_uri)}."""
    M = collections.defaultdict(lambda: dict(sources=set(), twitter=None, website=None, meta_uri=None))
    for mint, h in pump_hot().items():               # hot pump.fun coins (the old pump.fun list API below 404s since 12-02)
        M[mint]['sources'].update(h['sources'])
    for off in (0, 50, 100):
        d = SS.get(f'https://frontend-api-v3.pump.fun/coins?offset={off}&limit=50&sort=last_trade_timestamp&order=DESC&includeNsfw=false')
        for c in (d if isinstance(d, list) else []):
            if not isinstance(c, dict) or 'mint' not in c or float(c.get('usd_market_cap') or 0) < 5000: continue
            x = M[c['mint']]; x['sources'].add('pump.fun active'); x['twitter'] = c.get('twitter'); x['website'] = c.get('website'); x['meta_uri'] = c.get('metadata_uri')
    d = SS.get('https://frontend-api-v3.pump.fun/coins/currently-live?limit=60&offset=0&includeNsfw=false')   # live streams = live attention
    for c in (d if isinstance(d, list) else []):
        if not isinstance(c, dict) or 'mint' not in c or float(c.get('usd_market_cap') or 0) < 20000: continue
        x = M[c['mint']]; x['sources'].add('pump.fun livestream'); x['twitter'] = x['twitter'] or c.get('twitter')
        x['website'] = x['website'] or c.get('website'); x['meta_uri'] = x['meta_uri'] or c.get('metadata_uri'); x['desc'] = (c.get('description') or '')[:400]
    for l in ('toptrending/1h', 'toptrending/6h', 'toptraded/1h', 'toptraded/6h'):
        d = SS.get(f'https://lite-api.jup.ag/tokens/v2/{l}?limit=100')
        for t in (d if isinstance(d, list) else []):
            if isinstance(t, dict) and 'id' in t:
                x = M[t['id']]; x['sources'].add('jupiter ' + l); x['twitter'] = x['twitter'] or t.get('twitter'); x['website'] = x['website'] or t.get('website')
    for path in ('trending_pools?duration=1h', 'trending_pools?duration=6h', 'new_pools?page=1'):
        d = SS.get(f'https://api.geckoterminal.com/api/v2/networks/solana/{path}&include=base_token' if '?' in path else f'https://api.geckoterminal.com/api/v2/networks/solana/{path}?include=base_token')
        for p in ((d or {}).get('data') or [] if isinstance(d, dict) else []):
            M[p['relationships']['base_token']['data']['id'].replace('solana_', '')]['sources'].add('geckoterminal ' + path.split('?')[0])
        time.sleep(2.2)
    for kind, url in (('dexscreener profile', 'https://api.dexscreener.com/token-profiles/latest/v1'),
                      ('dexscreener CTO', 'https://api.dexscreener.com/community-takeovers/latest/v1')):
        d = SS.get(url)
        for x in (d if isinstance(d, list) else []):
            if isinstance(x, dict) and x.get('chainId') == 'solana' and x.get('tokenAddress'):
                m = M[x['tokenAddress']]; m['sources'].add(kind); m['desc'] = (x.get('description') or '')[:400]
                for l in x.get('links') or []:
                    if isinstance(l, dict) and 'x.com' in (l.get('url') or '') and not m['twitter']: m['twitter'] = l['url']
    M.pop('So11111111111111111111111111111111111111112', None)
    return M


def jupiter_many(mints):
    out = {}
    for i in range(0, len(mints), 50):
        r = SS.get('https://lite-api.jup.ag/tokens/v2/search?query=' + ','.join(mints[i:i + 50]))
        for t in (r if isinstance(r, list) else []):
            if isinstance(t, dict) and 'id' in t: out[t['id']] = t
    return out


def link_topics(text, tops):
    """Which topics a coin's story matches: the topic itself, or 2+ of its related words. Returns [(topic, how)]."""
    low = text.lower(); hits = []
    for tp in tops:
        words = [w for w in tp['topic'].split() if len(w) >= 4]
        # cycle 12-09 21:33: a topic whose distinctive words are all everyday words ('the house' -> 'house', 'they', 'bitcoin')
        # is no mention link: 'Justice For Poppy' (an opossum killed at a frat house) was bought on X trend 'The House'
        if words and not all(w in STOP for w in words) and all(re.search(rf'(?<![a-z]){re.escape(w)}', low) for w in words):
            hits.append((tp, f"mentions '{tp['topic']}'")); continue
        rel = [w for w in tp.get('related', []) if re.search(rf'(?<![a-z]){re.escape(w)}', low)]
        if len(rel) >= 2: hits.append((tp, f"related words: {', '.join(rel[:3])}"))
    return hits


def scan(n_topics=15, n_memes=10):
    now = dt.datetime.now(dt.timezone.utc)
    global ALL_TOPICS
    allt = ALL_TOPICS = topics(); tops = allt[:n_topics]
    memes = [t for t in allt[n_topics:] if t.get('viral_meme') and t['topic'].isascii()]
    memes.sort(key=lambda t: (-('know your meme' in t['sources']), -t['score']))   # confirmed memes first, then big X trends
    words = set()
    for t in memes:                                       # one slot per meme: 'ttp spread' and 'ttp bb spread happiness' are the same
        w = set(t['topic'].split())
        if len(tops) >= n_topics + n_memes: break
        if w & words: continue
        words |= w; tops.append(t)                        # meme / viral slots so news doesn't crowd them out
    picks, seen = [], set()
    try:                                   # owner 12-02: widen every trending topic's search (Warren Currency, Claudia): model-made
        import theme_linker as TL          # aliases (nicknames, characters, products, puns) for the top topics, cached 24h
        AL = TL.aliases([tp['topic'] for tp in tops[:12]])
    except Exception as e:
        AL = {}; print('topic aliases:', e, file=sys.stderr)
    confirm = []                           # coins found only through an alias: the linker must confirm the meaning
    def terms(tp):
        """Search the topic, and for a long meme name also its key word ('snow leopard paws at you' -> 'leopard')."""
        out = [tp['topic']]
        if len(tp['topic'].split()) >= 2:     # 'warren buffett' -> also 'warren' and 'buffett' (12-02: after the topic merged into
            out += [w for w in re.findall(r'[a-z]{5,}', tp['topic'])          # 'warren buffett', 'Warren Currency' ($3M, +2,317%)
                    if w not in STOP and w not in COMMON and w not in ('memes', 'controversy', 'scandal')][:2]   # stopped showing up)
        if tp.get('viral_meme') and len(tp['topic'].split()) >= 3:
            key = max((w for w in re.findall(r'[a-z]{5,}', tp['topic']) if w not in STOP and w not in ('memes', 'controversy', 'scandal')), key=len, default=None)
            if key: out.append(key)
        return list(dict.fromkeys(out))
    def own_words(tp, t):
        nm = f"{t.get('name') or ''} {t.get('symbol') or ''}".lower()
        return any(re.search(rf'(?<![a-z]){re.escape(w)}', nm) for w in re.findall(r'[a-z0-9]{3,}', tp['topic']) if w not in STOP)
    for tp in tops:
        found = [(x, False) for q in terms(tp) for x in search(q)] + [(x, True) for q in (AL.get(tp['topic']) or [])[:6] for x in search(q)]
        for t, via_alias in found:
            if t['id'] in seen or (t.get('symbol') or '').upper() in MAJORS: continue
            if via_alias and not own_words(tp, t):            # e.g. 'Claudia' for 'claude', 'Oracle of Omaha' for Buffett
                if len(confirm) < 40: confirm.append((t, tp))
                seen.add(t['id']); continue
            seen.add(t['id'])
            c, age_h = checks(t, now)
            c['topic news not negative'] = not tp.get('negative')
            s1 = t.get('stats1h') or {}; s24 = t.get('stats24h') or {}
            picks.append(dict(mint=t['id'], sym=t.get('symbol'), name=t.get('name'), topic=tp['topic'], topic_score=tp['score'], viral_meme=tp.get('viral_meme', False), posts=tp.get('posts', 0),
                              ok=all(c.values()), failed=[k for k, v in c.items() if not v], age_h=round(age_h, 1),
                              issuer=not ((t.get('audit') or {}).get('mintAuthorityDisabled') and (t.get('audit') or {}).get('freezeAuthorityDisabled')),
                              tags=[x for x in (t.get('tags') or []) if x in ('rwa', 'stocks', 'prestocks', 'verified')],
                              price=t.get('usdPrice'), mcap=t.get('mcap'), liq=t.get('liquidity'), holders=t.get('holderCount'),
                              organic=t.get('organicScore'), buyers1h=s1.get('numOrganicBuyers'),
                              ratio1h=((s1.get('buyOrganicVolume') or 0) + 500) / ((s1.get('sellOrganicVolume') or 0) + 500),
                              chg1h=s1.get('priceChange'), chg24h=s24.get('priceChange')))
        time.sleep(0.5)
    if confirm:
        try:
            hits = TL.link([dict(mint=t['id'], sym=t.get('symbol') or '', name=t.get('name') or '') for t, _ in confirm],
                           [dict(topic=tp['topic'], sources=tp.get('sources', [])) for tp in {id(tp): tp for _, tp in confirm}.values()])
        except Exception as e:
            hits = {}; print('alias confirm:', e, file=sys.stderr)
        for t, tp in confirm:
            h = hits.get(t['id'])
            if not h or h[0] != tp['topic']: continue
            c, age_h = checks(t, now)
            c['topic news not negative'] = not tp.get('negative')
            s1 = t.get('stats1h') or {}; s24 = t.get('stats24h') or {}
            picks.append(dict(mint=t['id'], sym=t.get('symbol'), name=t.get('name'), topic=tp['topic'], topic_score=tp['score'], viral_meme=tp.get('viral_meme', False),
                              posts=tp.get('posts', 0), ok=all(c.values()), failed=[k for k, v in c.items() if not v], age_h=round(age_h, 1),
                              issuer=not ((t.get('audit') or {}).get('mintAuthorityDisabled') and (t.get('audit') or {}).get('freezeAuthorityDisabled')),
                              tags=[x for x in (t.get('tags') or []) if x in ('rwa', 'stocks', 'prestocks', 'verified')], price=t.get('usdPrice'), mcap=t.get('mcap'), liq=t.get('liquidity'), holders=t.get('holderCount'),
                              organic=t.get('organicScore'), buyers1h=s1.get('numOrganicBuyers'),
                              ratio1h=((s1.get('buyOrganicVolume') or 0) + 500) / ((s1.get('sellOrganicVolume') or 0) + 500),
                              chg1h=s1.get('priceChange'), chg24h=s24.get('priceChange'), link=f"alias: {h[2][:60]}"))
    # movers: coins moving now whose story (name, description, linked X post, website) matches a topic, plus coins
    # whose linked X post is going viral (>= 5,000 likes) even if the story isn't in the news yet
    cache = _cache(); M = movers(); J = jupiter_many(list(M))
    stories, enriched = {}, 0
    for mint, x in M.items():
        t = J.get(mint)
        if not t or mint in seen or (t.get('symbol') or '').upper() in MAJORS: continue
        desc = x.get('desc') or (description(x.get('meta_uri'), cache) if enriched < 80 and x.get('meta_uri') else '')
        # every X post the coin links (its X field AND posts quoted in its description): the viral one is often in the
        # description (12-02 Jellykit: own X link dead, description linked a 75,754-like / 16M-view post; missed +35,000%)
        urls = [u for u in [x.get('twitter'), t.get('twitter')] + re.findall(r'https?://(?:x|twitter)\.com/\w+/status/\d+', desc or '') if u]
        tws = [tweet(u, cache) for u in dict.fromkeys(urls)][:3] if enriched < 80 else []
        tw = max([w for w in tws if w], key=lambda w: w.get('likes') or 0, default=None)
        enriched += 1
        stories[mint] = (t, x, tw, ' '.join(filter(None, [t.get('name'), t.get('symbol'), desc, (tw or {}).get('text'), x.get('website') or t.get('website')])))
    # pass 1 links coins that mention a topic; pass 2 adds the distinctive words from those coins' stories
    # (e.g. 'anthropic' -> quantum, encryption, security) so coins that ride the story under another name also link
    for tp in tops:
        linked = [st for (_, _, _, st) in stories.values() if any(h[0] is tp for h in link_topics(st, [tp]))]
        words = collections.Counter(w for st in linked for w in set(re.findall(r"[a-z][a-z0-9\-]{3,}", st.lower())) if w not in STOP and w not in COMMON_CTX)
        learned = [w for w, k in words.most_common(20) if k >= 2 and w not in tp['topic']][:8]   # must recur across coins
        tp['related'] = list(dict.fromkeys(tp.get('related', []) + learned))[:14]
        tp['learned'] = learned
    # cycle 12-14 12:33: a link through 'related words' alone is confirmed by the linker (as alias-only links are), and a coin that NAMES
    # a topic links to that one first. In 824 scans since 12-03, 37 picks (15 coins) came only through related words and nearly all were
    # wrong: words learned from coin stories are crypto filler (GMBL / GAS / Krillion -> 'christmas' on 'comp, trades' / 'spot, trades',
    # ZK256 -> 'trump' on 'estimated, terminal', MM -> 'trump' on 'fees, launch', UGR / USPR -> 'quantum' on 'reserve, united', David ->
    # 'jacky liang' on 'killed, york'), and CALYPSO (a Claude coin) went to 'spacex' on 'tech, anthropic' while 'anthropic' was a topic.
    # Their shadows: 17, -3.1% vs mention links 38, +4.5% ('buy 20% under the peak').
    LK = {m: sorted(link_topics(st, tops), key=lambda h: not h[1].startswith('mentions')) for m, (t, x, tw, st) in stories.items()}
    rel_only = [m for m, ls in LK.items() if ls and not ls[0][1].startswith('mentions')][:40]
    if rel_only:
        try:
            ok_ = TL.link([dict(mint=m, sym=stories[m][0].get('symbol') or '', name=stories[m][0].get('name') or '') for m in rel_only],
                          [dict(topic=tp['topic'], sources=tp.get('sources', [])) for tp in tops])
        except Exception as e:
            ok_ = {}; print('related-words confirm:', e, file=sys.stderr)
        for m in rel_only:
            h = ok_.get(m)
            LK[m] = [(tp, f"{how} (linker: {(h[2] or '')[:50]})") for tp, how in LK[m] if h and h[0] == tp['topic']][:1]
    for mint, (t, x, tw, story) in stories.items():
        links = LK.get(mint) or []
        viral = tw and ((tw.get('likes') or 0) >= 5000 or (tw.get('views') or 0) >= VIRAL_OVERRIDE)
        s24 = t.get('stats24h') or {}
        age_d = 0
        fp = (t.get('firstPool') or {}).get('createdAt')
        if fp: age_d = (now - dt.datetime.fromisoformat(fp.replace('Z', '+00:00'))).days
        revival = age_d >= 30 and (s24.get('priceChange') or 0) >= 100
        if not links and not viral and not revival: continue
        seen.add(mint)
        tp = links[0][0] if links else dict(topic=('viral X post' if viral else 'revival'), score=6, negative=bool(tw and NEG.search(tw.get('text') or '')))
        c, age_h = checks(t, now)
        c['topic news not negative'] = not tp.get('negative')
        s1 = t.get('stats1h') or {}
        picks.append(dict(mint=mint, sym=t.get('symbol'), name=t.get('name'), topic=tp['topic'], topic_score=tp['score'], viral_meme=tp.get('viral_meme', False), posts=tp.get('posts', 0),
                          ok=all(c.values()), failed=[k for k, v in c.items() if not v], age_h=round(age_h, 1),
                          issuer=not ((t.get('audit') or {}).get('mintAuthorityDisabled') and (t.get('audit') or {}).get('freezeAuthorityDisabled')),
                          tags=[x for x in (t.get('tags') or []) if x in ('rwa', 'stocks', 'prestocks', 'verified')], price=t.get('usdPrice'), mcap=t.get('mcap'), liq=t.get('liquidity'), holders=t.get('holderCount'),
                          organic=t.get('organicScore'), buyers1h=s1.get('numOrganicBuyers'),
                          ratio1h=((s1.get('buyOrganicVolume') or 0) + 500) / ((s1.get('sellOrganicVolume') or 0) + 500),
                          chg1h=s1.get('priceChange'), chg24h=s24.get('priceChange'),
                          via='movers', link=(links[0][1] if links else 'viral linked X post' if viral else f'revival: old coin +{s24.get("priceChange", 0):.0f}% in 24h'),
                          tweet=(f"@{tw['author']} ({tw['likes']:,} likes): {tw['text'][:140]}" if tw else None), sources=sorted(x['sources'])))
    save_cache(cache)
    # saturation (idea from cashcow.exe): many coins chasing one topic split the attention. Trade only the leader
    # (most liquidity, weighted by organic score); the copies are marked as such.
    by_topic = collections.defaultdict(list)
    for p in picks: by_topic[p['topic']].append(p)
    for tp, ps in by_topic.items():
        stock = lambda p: bool({'stocks', 'prestocks', 'rwa'} & set(p.get('tags') or [])) or 'xstock' in (p.get('name') or '').lower()
        memes = [p for p in ps if not stock(p)]          # stock tokens (BRK.Bx 'Berkshire Hathaway xStock') don't lead a meme story
        lead = max(memes or ps, key=lambda p: (p['liq'] or 0) * (1 + (p['organic'] or 0) / 100))   # (12-02: BRK.Bx 'led' Buffett, Warren lost)
        for p in ps:
            p['competitors'] = len(ps) - 1
            if p is not lead and p['ok'] and tp not in ('revival', 'viral X post'):
                p['ok'] = False; p['failed'] = p['failed'] + [f"not the leading coin on '{tp}' ({len(ps)} coins chase it; leader {lead['sym']})"]
    picks.sort(key=lambda p: (-p['ok'], -p['topic_score'], -(p['ratio1h'] or 0)))
    snap = dict(t=int(time.time()), topics=tops, picks=picks,     # lab 12-08 20:03: the coin matchers link against the top 40 news topics,
                ranked=[dict(topic=x['topic'], sources=x.get('sources', []), example=x.get('example', ''), heads=x.get('heads', [])[:4])   # not only
                        for x in ALL_TOPICS[:60]])                # the 15 searched here ('401k' #31, 'elon musk' #24 were invisible)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'narrative_snapshots.jsonl'), 'a') as f:
        keep = ('mint', 'sym', 'topic', 'topic_score', 'viral_meme', 'posts', 'ok', 'price', 'via', 'link', 'chg1h', 'chg24h', 'liq', 'mcap', 'holders', 'organic',
                'ratio1h', 'age_h', 'competitors', 'issuer')
        logged = [p for p in picks if p['ok'] or p.get('via') == 'movers' or p['topic_score'] >= 8][:80]
        f.write(json.dumps(dict(t=snap['t'], topics=[x['topic'] for x in tops], topic_src={x['topic']: x['sources'] for x in ALL_TOPICS[:150]},
                                picks=[dict({k: p.get(k) for k in keep}, failed=p['failed'][:3]) for p in logged]), default=str) + '\n')
    return snap


if __name__ == '__main__':
    s = scan()
    print(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC\n\nTOP TOPICS (news, Telegram, Google Trends, CoinGecko, X via J7):")
    for t in s['topics']:
        print(f"  {t['score']:5}  {t['topic']:26} {len(t['families'])} families: {', '.join(t['sources'])[:52]:52} {'NEGATIVE ' if t['negative'] else ''}e.g. {t['example'][:50]}")
    ok = [p for p in s['picks'] if p['ok']]
    mv = [p for p in s['picks'] if p.get('via') == 'movers']
    print(f"\nMOVING COINS LINKED TO A TOPIC, A VIRAL X POST OR A REVIVAL: {len(mv)}")
    for p in mv[:20]:
        print(f"  {'PASS' if p['ok'] else 'fail'} {(p['sym'] or '?')[:12]:12} {p['topic'][:18]:18} via {p['link'][:40]:40} 24h {p['chg24h'] or 0:+6.0f}%  liq ${(p['liq'] or 0) / 1e3:,.0f}k  holders {p['holders']}")
        if p.get('tweet'): print(f"       linked post: {p['tweet']}")
        if not p['ok']: print(f"       failed: {', '.join(p['failed'][:4])}")
    print(f"\nCOINS THEMED ON THOSE TOPICS: {len(s['picks'])} found, {len(ok)} pass every organic / safety check")
    for p in ok[:15]:
        print(f"  PASS {p['sym'][:10]:10} {'(issuer-controlled ' + '/'.join(p['tags']) + ') ' if p['issuer'] else ''}topic '{p['topic']}'  age {p['age_h']:.0f}h  mcap ${(p['mcap'] or 0) / 1e3:,.0f}k  liq ${(p['liq'] or 0) / 1e3:,.0f}k  "
              f"holders {p['holders']}  organic buyers 1h {p['buyers1h']}  buy/sell 1h {p['ratio1h']:.2f}  1h {p['chg1h'] or 0:+.1f}%")
    near = [p for p in s['picks'] if not p['ok']][:12]
    print("\n  closest misses:")
    for p in near:
        print(f"  FAIL {(p['sym'] or '?')[:10]:10} topic '{p['topic']}'  failed: {', '.join(p['failed'][:4])}")
