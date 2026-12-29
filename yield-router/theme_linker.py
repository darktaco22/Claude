"""Match coins to the news and memes they are a play on, by meaning rather than spelling.

Word matching misses most theme coins: CLAUDIA (an AI popstar whose songs are 'Clodyssey' and 'Fable') was a Claude
play while 'claude' was a top topic all day, and the scanner called it a no-news revival. This module:
  1. builds a short profile per coin: name, ticker, its DexScreener links, the title/description of its website,
     and the bio of its X account (fxtwitter, free);
  2. asks a fast model (Claude via the local `claude` CLI, no tools) which of today's topics each coin is a play on,
     with a confidence and a one-line reason; unrelated coins get none.
Results are cached per coin for 6 hours. If the CLI is unavailable (e.g. on GitHub Actions) it returns nothing and
the word/stem matching still applies.
  python3 theme_linker.py <mint> [...]     -> profiles + links against the current topics
"""
import json, os, re, subprocess, time, html, hashlib, threading, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, 'live', 'theme_links.json')
MODEL = os.environ.get('LINK_MODEL', 'claude-haiku-5-5')
ROOM = os.environ.get('LINK_ROOM', '/tmp/linkroom')


STOP4 = set('this that with from have will been they them were what when your more news says said also into than over just like only some year time week days best live free real coin play game show'.split())


GENERIC = set("""meme memes coin coins token tokens official viral video videos trend trends trending news memecoin crypto rage male female
gen funny cute baby king queen life world dark light song songs girl boy guy guys man men woman women people thing things
real fake game games time year week today new old big small best good bad wrapped wrap dies died dead death dying rip""".split())
# lab 12-09 11:03: crypto units and headline verbs never match alone ('sats' -> 'laura sats' linked the SATS coin; 'breaks silence'
# linked Silencio); in multi-word names a first name alone never matches ('jimmy kimmel' linked Jimmy Rustles; 'terri' also matches
# 'terrible'). The full phrase still matches ('~' stems: Laura Sats -> 'laura sats').
GENERIC |= set("""sats satoshis lamports gwei slams slam breaks silence reveals claims blasts responds reacts admits denies confirms
announces speaks sparks""".split())
# audit 12-20 19:48: legal / news-event nouns are the kind of story, not the story: 'sarkozy appeal verdict' made 'verdic' a match word
# and linked 'Netanyahu Trial' ($THE VERDICT, +559%, a different trial) to Sarkozy, then made it a coin of the day for 48h. In
# multi-word topics they never match alone (the whole phrase and the topic's names still do; one-word topics keep them). Over 1,467
# trend-memory and live topics this drops 5 stems (verdict x1, convicted, conviction, arrested, impeachment); 0 of 2,868 logged coin
# names change their link.
EVENT_WORDS = set("""verdict verdicts ruling rulings sentencing sentenced indictment indicted lawsuit lawsuits acquittal acquitted convicted
conviction testimony hearings arrest arrested jailed guilty appeals impeachment impeached resign resigns resignation probe scandal""".split())
FIRST_NAMES = set("""james john robert michael william david richard joseph thomas charles chris christopher daniel matthew anthony mark donald
steven paul andrew joshua kenneth kevin brian george timothy ronald jason edward jeffrey ryan jacob gary nicholas eric jonathan stephen
larry justin scott brandon benjamin samuel frank gregory raymond alexander patrick jack dennis jerry tyler aaron jose adam henry nathan
douglas zachary peter kyle walter ethan jeremy harold keith christian roger noah gerald carl terry sean austin arthur lawrence jesse dylan
bryan joe jordan billy bruce albert willie gabriel logan alan juan wayne roy ralph randy eugene vincent russell louis bobby philip johnny
jimmy jim tom tommy mike bob bill dan danny tony steve dave ben sam max leo luke liam mason marvin
mary patricia jennifer linda elizabeth barbara susan jessica sarah karen nancy lisa betty margaret sandra ashley kimberly emily donna
michelle dorothy carol amanda melissa deborah stephanie rebecca sharon laura cynthia kathleen amy angela shirley anna brenda pamela emma
nicole helen samantha katherine christine debra rachel carolyn janet catherine maria heather diane ruth julie olivia joyce virginia
victoria kelly lauren christina joan evelyn judith megan andrea cheryl hannah jacqueline martha gloria teresa ann sara madison frances
kathryn janice jean abigail alice judy sophia grace denise amber doris marilyn danielle beverly isabella theresa diana natalie brittany
charlotte marie kayla alexis lori terri kim kate katie jenny jen sue alexandria presley""".split())
# audit 12-10 07:48: meme mascots in a multi-word name never match alone. Coin of the day 'quantum pepe' made 'pepe' a stem, so every
# Pepe coin linked to it (Anonymous Pepe / Zpepe bought 12-05, -$8.79, and watched again all morning; PURPE, Pinu, ZEPE shadowed);
# 'starknet wolf' did the same for every wolf coin. The theme word and the whole phrase still match ('quantu', '~quantum pepe');
# a one-word topic 'pepe' (Pepe itself trending) still matches.
MASCOTS = set("""pepe pepes doge doges shib shiba bonk wojak floki pengu penguin frog frogs wolf wolves kitty kitten kittens puppy puppies
doggo pupper hamster monkey monke chad apes""".split())


def chains(topics):
    """Rejoin phrases the extractor split: 'grand theft' + 'theft auto' -> 'grand theft auto'."""
    two = [t for t in topics if len(t.split()) == 2]
    out = []
    for a in two:
        for b in two:
            if a != b and a.split()[1] == b.split()[0]: out.append(f"{a} {b.split()[1]}")
    return out


_FOLD = {'ł': 'l', 'Ł': 'L', 'ø': 'o', 'Ø': 'O', 'ß': 'ss', 'æ': 'ae', 'Æ': 'AE', 'œ': 'oe', 'Œ': 'OE', 'đ': 'd', 'Đ': 'D', 'ı': 'i',
         'þ': 'th', 'Þ': 'Th', 'ð': 'd', 'Ð': 'D'}


def fold(s):
    """Accented Latin letters as plain ones ('Timothée' -> 'Timothee', 'Schrödinger' -> 'Schrodinger', 'Kākāpō' -> 'Kakapo');
    kana, CJK, emoji and everything else untouched. 12-20 17:30: the [A-Za-z] word patterns cut accented words, so Wikipedia's
    'Timothée Chalamet' became the topic 'timoth chalamet' (stem 'timot', which any 'Timothy' coin would match) and a coin named
    'Pokémon' had no 4-letter word to match 'pokemon' on."""
    s = str(s or '')
    if s.isascii(): return s
    return ''.join((_FOLD.get(ch) or ''.join(c for c in unicodedata.normalize('NFKD', ch) if not unicodedata.combining(c)) or ch)
                   if '\u00c0' <= ch <= '\u024f' or '\u1e00' <= ch <= '\u1eff' else ch for ch in s)


def acronyms(topics):
    """Initials of 3+ word names: 'grand theft auto' -> 'gta' (coins use them: GTA, GTA6, GTAVI)."""
    # 12-18 13:19: words are split on spaces only (a hyphenated word is one word, a possessive 's is dropped) and an acronym that
    # spells a common word, mascot or major ticker is not used: 'conquers all-time' gave 'cat' and linked Mine Cat (BCAT) and Wow
    # cat; 'extended treasure hours' gave 'eth', "robert pattinson's" gave 'rps' (28 of 191 trend-memory acronyms were such splits)
    try:
        import narrative_scan as N; common = N.COMMON | N.STOP
    except Exception: common = set()
    out = {}
    for t in list(topics) + chains(topics):
        ws = [re.sub(r"[’']s$", '', w) for w in t.lower().split()]
        ws = [w for w in ws if re.match(r'[a-z]', w) and w not in ('of', 'the', 'and', 'a', 'in', 'on', 'for', 'to')]
        if len(ws) < 3: continue
        a = ''.join(w[0] for w in ws)
        if a in common or a in MASCOTS or a in GENERIC or a in STOP4 or a in TICKER_WORDS: continue
        out.setdefault(a, t)
    return out


TICKER_WORDS = set('eth btc sol bnb xrp ada trx ton usd usdc usdt dai sui apt arb op'.split()
                   # lab 12-19 05:03: the big Solana coins' tickers too: Know Your Meme's 'Who Is Fratricideboy?' gave 'wif' and linked
                   # dogwifhat ($WIF) in the false-link test (1 of 4 acronym stems live)
                   + 'wif bonk mew jup ray jto pyth bome pnut goat popcat pengu wen myro chill fwog giga ponke slerf michi orca hnt render '
                     'tnsr kmno drift mother moodeng fartcoin trump melania aura zerebro griffain arc ai16z'.split())


def stems(topics, coin=False):
    """Topic word stems: 'claude' -> 'claud' (also matches Claudia), 'anthropic' -> 'anthropi'. Only distinctive words:
    4+ letters, not a common English word or a generic meme word ('memes' in a meme title matched 'GTA memes').
    Acronyms of 3+ word names are added as exact words ('gta' for 'grand theft auto').
    12-10 20:35: the last letter is not cut when that leaves a common word ('spacex' -> 'space' linked Space Cat, 'micron' ->
    'micro'); coins of the day (coin=True) only lose a trailing 's' ('tripleb' -> 'triple' matched every 'Triple ...' coin;
    'shrincs' -> 'shrinc' still matches Shrinc's Cat). Over 1,128 logged coin names only Space Cat and Asian Lives Matter lose
    their link."""
    try:
        import narrative_scan as N; common = N.COMMON | N.STOP
    except Exception: common = set()
    out = {}
    topics = list(topics); F = {t: fold(t) for t in topics}; back = {v: k for k, v in F.items()}   # 12-20 17:30: accents folded
    for t in topics:
        # audit 12-19 07:48: 'one word' means one word after punctuation splits: coin of the day 'three.ws' made 'three' a match word
        # (any 'Three ...' coin would link); 'counter-strike', 'post-quantum', 'trump-linked' had the same gap. The whole phrase still matches.
        # cycle 12-20 12:33: a hashtag with a digit inside is one token but several words: x trend '#True5GxTeeTeeGraduation' made
        # 'true' a match word (audit MED 12:12, no link yet). Over 1,068 trend-memory topics only that stem drops; 0 of 1,790 coin names hit it.
        ws = re.findall(r'[a-z]{4,}', F[t].lower()); single = len(re.findall(r'[a-z0-9]+', F[t].lower())) == 1 and len(ws) <= 1
        for w in ws:
            if w in STOP4 or w in GENERIC or (w in common and not single): continue   # a one-word topic already earned its place
            # audit 12-20 06:03: the plural of a common word is common too: 'aew worlds' made 'worlds' a match word and linked LOLCOIN
            # ('Worlds First Memecoin', +1,382%) to AEW Worlds End, then made it a coin of the day. Over 1,028 trend-memory topics this
            # drops 12 stems (worlds, champions, globes, peaks, devs ...); of 3,085 logged coin names only LOLCOIN matched one.
            if not single and w.endswith('s') and w[:-1] in common: continue
            if not single and w in EVENT_WORDS: continue    # audit 12-20 19:48: legal / news-event words never match alone
            if not single and (w in FIRST_NAMES or w in MASCOTS): continue             # lab 12-09: 'jimmy' of 'jimmy kimmel'; audit 12-10: 'pepe' of 'quantum pepe'
            cut = len(w) >= 6 and (w.endswith('s') if coin else True) and w[:-1] not in common
            out.setdefault(w[:-1] if cut else w, t)             # 4-5 letter words ('musk', 'pepe') match as a whole prefix
    for a, t in acronyms([F[t] for t in topics]).items():
        out.setdefault('=' + a, back.get(t, t))                   # '=' marks an exact-word match
    for t in topics:                                              # lab 12-09 11:03: a multi-word topic's whole phrase always matches
        ph = ' '.join(re.findall(r'[a-z0-9]+', F[t].lower()))
        if ' ' in ph and len(ph) >= 6: out.setdefault('~' + ph, t)
    for t in topics:                                              # cycle 12-09 15:33: a numbered title ('gta 6') matches its acronym exactly
        m = re.fullmatch(r'([a-z]{3,5}) [0-9]{1,2}', F[t].lower().strip())   # ('$GTA6 Coin', 'GTAVI', 'GTA' -> 'gta 6')
        if m: out.setdefault('=' + m.group(1), t)
    for t in topics:                                              # cycle 12-08 18:33: code-like topics ('401k') match the exact word
        for w in re.findall(r'(?<![a-z0-9])[0-9]{3}[a-z](?![a-z0-9])', F[t].lower()): out.setdefault('=' + w, t)
    try:                                                          # cycle 12-23 21:33: the ticker (4+ letters, no common word) of a stock that
        for tk, (n, jump) in json.load(open(os.path.join(HERE, 'live', 'stock_tickers.json'))).items():   # jumped in the last 72h matches
            w = tk.lower()                                        # exactly: 'GPRO' = topic 'gopro' (trend_pulse 'stock jump')
            if n in F and time.time() - jump < 72 * 3600 and len(w) >= 4 and not (w in common or w in STOP4 or w in GENERIC or w in MASCOTS): out.setdefault('=' + w, n)
    except Exception: pass
    return out


AFFIX = frozenset('''s x c e z ai coin coins token cash money cat cats dog dogs doge inu pepe frog bull bear chad mas xmas claus moon mars sol eth btc zec bot gpt
    agent agents fun pad launch market markets terminal swap dex pay bank fi verse world land city club army cult gang king queen lord god baby mini mega super
    man men boy girl guy wif hat ball tree house mouse claw killer hunter army classic dao lab labs hub vault store art game games post pro max maxi mania fi'''.split())
def theme_of(name, sym, st):
    name, sym = fold(name), fold(sym)                    # 12-20 17:30: 'Timothée Camelet' -> 'timothee', 'Schrödinger' -> 'schrodinger'
    raw = re.findall(r'[a-z]+[0-9]*', f'{name} {sym}'.lower())
    exact = {re.sub(r'[0-9]+$', '', w) for w in raw} | {re.sub(r'(vi|v|6)$', '', w) for w in raw if len(w) > 3} | set(re.findall(r'(?<![a-z0-9])[0-9]{3}[a-z](?![a-z])', f'{name} {sym}'.lower()))   # lab 12-08 23:03: '401K9' (401k + K9 dog pun)
    words = [w for w in re.findall(r'[a-z]{4,}', f'{name} {sym}'.lower())]
    flat = ' ' + ' '.join(re.findall(r'[a-z0-9]+', f'{name} {sym}'.lower())) + ' '
    for stem, topic in st.items():
        if stem.startswith('='):
            if stem[1:] in exact: return topic
        elif stem.startswith('~'):
            if f' {stem[1:]} ' in flat: return topic
        else:
            # lab 12-20 23:03: a prefix stem does not match a common English word that is not the topic's own word: 'justin' linked
            # 10 'Justice for ...' coins, 'proton holiday' ('proto') 5 '... Protocol' coins, 'theo von' 3 '... Theory', 'massie' 'Xtra
            # Massive', 'buffet' 'Buffer Dog', coin of the day 'mate' would take 'Material'. Over 19 days of trend-memory topics and
            # 112 coins of the day x 3,383 logged names: 27 links change, all false; 0 sound links lost (compound names such as
            # 'Elonmoney', 'Bawkpad', misspellings such as 'Buffet' for 'buffett' and plurals still match).
            tw = None
            for w in words:
                if not w.startswith(stem): continue
                # review 12-25: a stem of 4 letters or fewer takes a longer word only as word + meme affix ('xmastree', 'zecterminal', 'NVDAx'):
                # 'meta' took 'Metaplex', 'doom' 'Doomscrolling', 'supe struggles' 'Superbowl', 'cate' 'Caterpillar', 'bank' 'Bankrupt',
                # 'tori' 'Torino'. Other words are left to the linker, which reads the meaning.
                if len(stem) <= 4 and w != stem:
                    if tw is None: tw = set(re.findall(r'[a-z]+', fold(topic).lower()))
                    if w not in tw and not any(w.startswith(x) and w[len(x):] in AFFIX for x in {stem} | {x for x in tw if x.startswith(stem)}): continue
                # watch 12-21 07:00: nor a word that has been a trend topic of its own (tracker_data/trend_memory.jsonl): the coin of the
                # day 'quant' took 'Quantum Inu', 'Post-Quantum Cat', 'Quantum Pepe' ('quantum' is its own news topic); 'fort' took
                # 'Fortnite', 'look' took 'Looksmax'. Over 20 days of topics + 115 coins of the day: 9 links change, all false.
                if w not in _common() and w not in _topic_words(): return topic
                if tw is None: tw = set(re.findall(r'[a-z]+', fold(topic).lower()))
                # audit 12-21 04:00: the 'plural' cut is only a final s or e ('clause' = 'claus'); any last letter let 'animal' match
                # the coin of the day 'anima', 'agency' match 'agenc' (AgenC) and 'super' match 'supe struggles': 13 past links, all false.
                if w in tw or (w[-1] in 'se' and w[:-1] in tw) or any(x.startswith(w) for x in tw): return topic
    return None


_TOPICW = [0.0, frozenset()]
def _topic_words():
    """Words (5+ letters, not common) of every topic in the trend memory; reloaded when the file changes."""
    f = os.path.join(HERE, 'tracker_data', 'trend_memory.jsonl')
    try: mt = os.path.getmtime(f)
    except OSError: return _TOPICW[1]
    if mt != _TOPICW[0]:
        ws = set()
        try:
            for l in open(f):
                try: ws |= set(re.findall(r'[a-z]{5,}', fold(json.loads(l).get('topic') or '').lower()))
                except Exception: pass
        except OSError: return _TOPICW[1]
        _TOPICW[:] = [mt, frozenset(ws - _common())]
    return _TOPICW[1]


_COMMON = None
def _common():
    global _COMMON
    if _COMMON is None:
        try:
            import narrative_scan as N; _COMMON = N.COMMON | N.STOP
        except Exception: _COMMON = set()
    return _COMMON


def _get(url, ua='Mozilla/5.0', t=8):
    try: return subprocess.run(['curl', '-s', '-L', '-m', str(t), '-A', ua, url], capture_output=True, text=True).stdout
    except Exception: return ''


def _json(url):
    try: return json.loads(_get(url))
    except Exception: return None


_GT_LOCK = threading.Lock(); _GT_T = [0.0]; _GT_SEEN = {}


def _gt_info(mint):
    """Lab 12-12 17:03: GeckoTerminal's token info carries the creator's own description, X handle and websites (the token's
    metadata) for coins DexScreener and Jupiter show nothing on: 'NBR' (+9,126%) says 'National Bitcoin Reserve', 'The Swiftie Era'
    lists @taylorswift13. 153 of 279 missed runners since 12-11 had only 'Name ($SYM)' to link on. Calls are spaced >= 3 s apart
    (GeckoTerminal's free limit is shared with the sweep, pump_hot and replays); a refusal or error returns {} and is not cached."""
    c = _GT_SEEN.get(mint)                              # audit 12-12 19:48: an answer (even 'not found') is kept 6h per coin; bare
    if c and time.time() - c[0] < 6 * 3600: return c[1]   # coins stay bare, so every scan's alias check and every sweep asked again
    with _GT_LOCK:
        w = _GT_T[0] + 3 - time.time()
        if w > 0: time.sleep(w)
        _GT_T[0] = time.time()
    try: d = json.loads(_get(f'https://api.geckoterminal.com/api/v2/networks/solana/tokens/{mint}/info', ua='curl/8.5.0', t=6))
    except Exception: return {}
    if not isinstance(d, dict) or not ('data' in d or 'errors' in d): return {}   # refusal (429) or junk: ask again later
    a = (d.get('data') or {}).get('attributes')
    a = a if isinstance(a, dict) else {}
    if len(_GT_SEEN) > 3000:
        for k in [k for k, v in list(_GT_SEEN.items()) if time.time() - v[0] >= 6 * 3600]: _GT_SEEN.pop(k, None)
    _GT_SEEN[mint] = (time.time(), a)
    return a


PROFILE_CACHE = os.path.join(HERE, 'live', 'coin_profiles.json'); _PROF = {}


def profile(mint, name='', sym='', links=()):
    """Lab 12-10 08:03: the richest profile fetched for a coin in the last 24h. A failed site / listing fetch leaves only
    'Name ($SYM)', and on the name alone the linker answers None (tested: SHRINCS, Engrave, LAMPORT -> None twice each with
    the bare name, 'quantum' with the site text). Live, Engrave was asked 6 times since 12-09 14:09 and linked only 3, so it
    was logged missed at +1,961% and LAMPORT at +486%. A rich profile (with site / X text) is reused for 6h without refetching;
    a fetch that comes back poorer than the cached one is replaced by the cached one."""
    global _PROF
    if not _PROF:
        try: _PROF = {k: v for k, v in json.load(open(PROFILE_CACHE)).items() if time.time() - v['t'] < 24 * 3600
                      and not re.search(r'site: [\[{]', v.get('p', ''))}   # audit 12-12 13:48: JSON error text cached as a 'site' is
        except Exception: _PROF = {}                                     # dropped on load (the tracker's copy brought 5 back after the
        # 12:34 purge, and a longer cached profile beats a clean refetch for 24h)
    c = _PROF.get(mint)
    if c and ' ; ' in c['p'] and time.time() - c['t'] < 6 * 3600: return _unshared(c['p'])
    p = _profile_fetch(mint, name, sym, links)
    if c and time.time() - c['t'] < 24 * 3600 and len(c['p']) > len(p): return _unshared(c['p'])
    _PROF[mint] = dict(t=time.time(), p=p)
    return _unshared(p)


_SHARED = [0.0, {}]


def _unshared(p):
    """Cycle 12-13 00:33: a site text that 3+ coins with DIFFERENT names share is a launchpad or platform page, not the coin's own
    words. Etchy's 'The first fully Bitcoin-native launchpad on Solana ... cash out in BTC' is the site of every coin launched there
    (9 cached: OP_CAT, Honey Badger, sats, RTAIL, ...); RTAIL ($TAIL, +8,782%) had nothing else and was linked to 'bitcoin' as a
    coin of the day (12-13 00:19), ETCHY the same in the 23:03 false-link test. Same for Heartbeat (10), Cloudflare 'Just a moment'
    (12), Vercel checkpoint (8), YouTube's loader script (3). Copies of one story sharing a news page keep it (same name: Starknet x3,
    Python / The Python share a word). The raw text stays in the cache; only what the linker reads changes."""
    if ' ; site: ' not in p: return p
    now_ = time.time()
    if now_ - _SHARED[0] > 600:
        idx = {}
        for k, v in list(_PROF.items()):
            pp = v.get('p', '') if isinstance(v, dict) else ''
            nm = pp.split(' ; ')[0]
            for part in pp.split(' ; ')[1:]:
                if part.startswith('site: '): idx.setdefault(part[6:86].lower(), {})[k] = nm
        _SHARED[0], _SHARED[1] = now_, idx
    out = []
    for part in p.split(' ; '):
        if part.startswith('site: '):
            names = set(_SHARED[1].get(part[6:86].lower(), {}).values()) | {p.split(' ; ')[0]}
            words = [set(re.findall(r'[a-z]{4,}', re.sub(r'\(\$[^)]*\)', '', n.lower()))) for n in names]
            common_ = set.intersection(*words) if words else set()
            shared_w = any(sum(w in ws for ws in words) * 2 >= len(words) for w in set().union(*words)) if words else False
            if len(names) >= 3 and not common_ and not shared_w: continue   # dropped, not annotated: a note ('not this coin's own
            # words') made the model cautious on the coin's other text in the A/B (Vice City Narcos lost its GTA 6 link)
        out.append(part)
    return ' ; '.join(out)


def _save_profiles():
    try:
        P = {k: v for k, v in list(_PROF.items()) if time.time() - v['t'] < 24 * 3600}
        tmp = f"{PROFILE_CACHE}.{os.getpid()}.{threading.get_ident()}.tmp"
        json.dump(P, open(tmp, 'w')); os.replace(tmp, PROFILE_CACHE)
    except Exception: pass


def _profile_fetch(mint, name='', sym='', links=()):
    """Everything the coin says about itself, in under ~900 characters. links: the caller's own X / website fields (Jupiter's
    twitter / website). Lab 12-11 20:03: DexScreener has no info block for most pump.fun coins, so 146 of 159 profiles of today's
    missed runners had no launch post; Jupiter carried an X link for 418 of 515 missed runners since 12-09. A launch post that
    quotes another post adds the quoted text (Q=9 quoted @GoogleResearch's announcement; Crypto Bros quoted Waller on 'crypto bros')."""
    d = _json(f'https://api.dexscreener.com/tokens/v1/solana/{mint}') or []
    # lab 12-14 11:03: the answer lists every pair the token is in, as base OR quote; the top pair of Zcash (A7bd..) had another coin as
    # its base, so ZEC's profile read 'Elf On Shelf ($ELF)' (and that coin's site / X) for 24h and the linker tied ZEC to 'christmas'
    d = [x for x in d if isinstance(x, dict) and (x.get('baseToken') or {}).get('address') == mint] if isinstance(d, list) else []
    p = sorted(d, key=lambda p: -((p.get('liquidity') or {}).get('usd') or 0))[0] if d else {}
    b = p.get('baseToken') or {}; info = p.get('info') or {}
    name, sym = name or b.get('name') or '', sym or b.get('symbol') or ''
    parts = [f'{name} (${sym})']
    webs = [w.get('url') or '' for w in (info.get('websites') or [])]; socs = [x.get('url') or '' for x in (info.get('socials') or [])]
    for u in links or ():
        if not u or not isinstance(u, str): continue
        (socs if re.search(r'(?:x|twitter)\.com/', u) else webs).append(u)
    webs, socs = list(dict.fromkeys(webs))[:2], list(dict.fromkeys(socs))[:3]
    if not webs and not socs and threading.current_thread() is not threading.main_thread():   # lab 12-12 17:03: a bare coin asks
        g = _gt_info(mint)                              # GeckoTerminal (off the trader's main loop: stop checks never wait on it)
        webs = [u for u in (g.get('websites') or []) if isinstance(u, str)][:2]
        th = g.get('twitter_handle')
        if isinstance(th, str) and re.fullmatch(r'[A-Za-z0-9_]{1,15}', th): socs = [f'https://x.com/{th}']
        gd = html.unescape(re.sub(r'\s+', ' ', g.get('description') or '')).strip() if isinstance(g.get('description'), str) else ''
        if gd and gd.lower() != name.lower(): parts.append('description: ' + gd[:250])
    for u in webs:
        if not u.startswith('http') or any(x in u for x in ('x.com', 'twitter.com', 't.me', 'pump.fun')): continue
        page = _get(u, t=6)[:200000]
        if not page and threading.current_thread() is not threading.main_thread():   # lab 12-10: one retry (a slow site left only
            page = _get(u, t=10)[:200000]               # the name); never in the trader's main loop (09:07 slow loop: stop checks wait)
        if page.lstrip()[:1] in ('{', '['): continue    # cycle 12-12 12:33: a JSON answer is an error, not a site (the cloud proxy's
        # GitHub refusal became the 'site' text of 5 of 1,079 profiles: PascalCoin, The AI Pizza, Hashcover, twodrawers, Zap Labs)
        title = re.search(r'<title[^>]*>(.*?)</title>', page, re.S | re.I)
        desc = re.search(r'<meta[^>]+(?:name|property)=["\'](?:og:)?description["\'][^>]+content=["\']([^"\']+)', page, re.I)
        body = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', page, flags=re.S | re.I)))
        txt = ' | '.join(x for x in (title and title.group(1), desc and desc.group(1), body[:250]) if x)
        if txt: parts.append('site: ' + html.unescape(re.sub(r'\s+', ' ', txt))[:350])
    for u in socs:
        m = re.search(r'(?:x|twitter)\.com/([A-Za-z0-9_]+)(?:/status/(\d+))?', u)
        if not m: continue
        if m.group(2):
            t = (_json(f'https://api.fxtwitter.com/{m.group(1)}/status/{m.group(2)}') or {}).get('tweet') or {}
            # cycle 12-21 00:33: the author is the post's real one, not the handle in the link: fxtwitter serves a status id under any
            # handle, so ROOTBIT's 'x.com/toly/status/...' (a post by @0xSrMessi, 12.9k followers) read 'launch post by @toly' and
            # Saylor Moon's link claimed @elonmusk (0 views). own_post_story already uses the real author (narrative_scan.tweet).
            au = (t.get('author') or {}).get('screen_name') or m.group(1)
            if t.get('text'): parts.append(f"launch post by @{au} ({t.get('views') or 0} views): {_post_text(t['text'], 300)}")
            q = t.get('quote') or {}
            if q.get('text'): parts.append(f"it quotes @{(q.get('author') or {}).get('screen_name')} ({q.get('views') or 0} views): {_post_text(q['text'], 220)}")
        else:
            u2 = (_json(f'https://api.fxtwitter.com/{m.group(1)}') or {}).get('user') or {}
            if u2.get('description'): parts.append(f"X @{m.group(1)} bio: {u2['description'][:200]}")
    return ' ; '.join(parts)[:1000]


_POST_JUNK = re.compile(r'(?:solana:)?\b[1-9A-HJ-NP-Za-km-z]{32,44}\b|https?://\S+')


def _post_text(t, n):
    """Cycle 12-13 12:33: a post's words, without contract addresses and links, cut to n characters. 31 of 128 cached launch
    posts carried a mint or a link (44 characters on average) inside the 200 that were kept, and 67 were cut: Concentric's post
    ('OMFGG $190m MC ATH solana:<mint> dev @lumpenspace has just released ... a live Discord-based Alternate Reality Game (ARG)
    where huma') lost 'where humans and LLM Agents play together', so the AI wave never saw it."""
    return re.sub(r'\s+', ' ', _POST_JUNK.sub(' ', t)).strip()[:n]


PROMPT = """You match Solana memecoins to the news, memes and trends they are a play on. Traders launch coins named
after a person, product, meme, animal or event in the news, usually NOT with the exact name: nicknames, puns, a
character or product tied to it, an in-joke from the story (e.g. an AI popstar 'Claudia' with a song 'Fable' is a
play on Anthropic's Claude; 'MAGA', '47' or 'Donald' coins are Trump plays; a coin named after an animal in a viral
video is a play on that video; 'GTA' coins are Grand Theft Auto plays, abbreviations and initials count; a topic
split into pieces like 'grand theft' and 'theft auto' is one name). A coin can also ride the broader wave a topic belongs to: if Claude, OpenAI or Nvidia
are trending, an 'artificial intelligence' coin rides the AI wave, and so do coins about AI culture and its memes
('AI slop', AI art, chatbots, AI agents, robots taking jobs), and so do coins about today's news of what AI is doing to the world (AI-powered
cyberattacks or hacks on banks and infrastructure, AI leaders warning about AI), and so do AI tools, agents and apps whose own site, bio or launch post says
they run on or plug into Claude, ChatGPT / OpenAI, Grok or another AI model (link it to the closest topic and say 'AI wave');
seasonal coins ride the calendar topics marked (calendar). Most random coins are NOT linked: only link when a trader
would see the connection.
A coin's OWN words count too: if its launch post, website or bio says it is a play on one of today's topics, or a spin-off of a
coin named after one ('we had super inu, now super cat' after a quantum coin ran), link it to that topic. A post that only
name-drops a famous person or a trending word for hype ('Elon give us a narrative', 'next 100x') is not a link.

TODAY'S TOPICS (with where they were trending):
{topics}

COINS:
{coins}

Reply with ONLY a JSON object mapping each coin's ticker to either null or
{{"topic": "<one topic from the list, exactly as written>", "confidence": 0.0-1.0, "why": "<under 15 words>"}}"""


# Lab 12-12 14:03: the AI-wave sentence now also covers AI tools / agents / apps that say they run on a trending model. Missed runners
# since 12-11 that mention AI: old prompt 0/13 linked, new 4/13 (Briefed 'plugs live Solana data into Claude' +3,042%, Brok 'a language
# model on Bitcoin' +630%, Tenso 'credits for Claude Code and Codex' +313%, This is fine); 40 non-runner control 11/40 -> 11/40, same coins.
# Lab 12-13 08:03: 'AI agents' joins the AI-culture list. An old AI agent account (@zkpodai) woke up after 1,180 days and 5 coins ran
# on it (Oldest AI Agent +1,939%, ZK256 Bot +1,662%, ZKOIN +1,680%, ZKCOIN +340%, zk256); the old prompt linked the first two 0/3 runs
# (it wanted a named model), this wording 2/3; crackcoin / nova popstar / TOKEN stay 3/3 (two longer wordings lost them). Missed AI
# runners linked 4-5 -> 6-9 of 23; 40 non-runners 10-12 -> 12-13, adds GOAT / Pippin (AI agents), AI Frontier 1/3; All Inu ($AI, a poker
# 'all in' pun) was linked once (false).
CALENDAR = {1: ['new year'], 2: ['valentine', 'super bowl'], 3: ['st patrick'], 4: ['easter', '4/20'], 5: ['memorial day'],
            6: ['summer'], 7: ['fourth of july'], 9: ['back to school'], 10: ['halloween'], 11: ['thanksgiving', 'black friday', 'christmas'],
            12: ['christmas', 'new year', 'santa', 'hanukkah']}


WAVES = {'AI wave (artificial intelligence)': 'anthropic claude openai chatgpt gpt nvidia jensen huang gemini grok altman deepseek copilot llm agents',
         'Trump / US politics wave': 'trump maga melania barron vance senate congress white house election republicans democrats',
         'Elon / X / SpaceX wave': 'elon musk tesla spacex starship xai grok doge',
         'crypto market wave': 'bitcoin etf binance coinbase hyperliquid sec cftc stablecoin'}


ALIAS_CACHE = os.path.join(HERE, 'live', 'topic_aliases.json')
ALIAS_PROMPT = """Solana memecoins ride trending topics but are rarely named exactly after them. For each topic below, list the
names, nicknames, short forms, misspellings, related people/characters/products/places, catchphrases and pun or
spin-off names a coin launched on that story would likely use in its NAME or TICKER (e.g. 'warren buffett' ->
warren, buffet, oracle of omaha, berkshire, brk, omaha; 'claude' -> claudia, anthropic, opus, sonnet, haiku;
'grand theft auto' -> gta, gta6, vice city, lucia). Only distinctive words a trader would recognise as THIS story:
no generic words (coin, token, meme, ai, king, dog, cat, money, official). 3-8 per topic, lowercase.

TOPICS:
{topics}

Reply with ONLY a JSON object mapping each topic exactly as written to a list of strings."""


def aliases(topics, max_new=12):
    """Search aliases for trending topics (owner 12-02: "for every future trending topic you will need to widen its
    search range like you did with Warren coin and Claudia"). Cached 24h per topic in live/topic_aliases.json; asks the
    model only for topics not cached (max_new per call). Returns {topic: [alias, ...]}."""
    try: C = json.load(open(ALIAS_CACHE))
    except Exception: C = {}
    now = time.time(); C = {k: v for k, v in C.items() if now - v.get('t', 0) < 86400}
    todo = [t for t in dict.fromkeys(topics) if t not in C][:max_new]
    if todo:
        try:
            os.makedirs(ROOM, exist_ok=True)
            r = subprocess.run(['claude', '-p', '--model', MODEL, '--tools', '', '--strict-mcp-config', '--output-format', 'json'],
                               input=ALIAS_PROMPT.format(topics='\n'.join(f'- {t}' for t in todo)), capture_output=True, text=True, cwd=ROOM, timeout=180)
            txt = json.loads(r.stdout)['result']; ans = json.loads(txt[txt.index('{'):txt.rindex('}') + 1])
        except Exception:
            ans = {}
        try:
            import narrative_scan as N; common = N.COMMON | N.STOP
        except Exception: common = set()
        bad = GENERIC | STOP4 | {'coin', 'token', 'meme', 'memes', 'ai', 'king', 'dog', 'cat', 'money', 'official', 'the', 'inu', 'sol'}
        for t in todo:
            al = [a.strip().lower() for a in (ans.get(t) or []) if isinstance(a, str)]
            al = [a for a in al if 3 <= len(a) <= 30 and a != t and a not in bad and not (' ' not in a and a in common)][:8]
            if t in ans: C[t] = dict(t=now, aliases=al)
        _dump(ALIAS_CACHE, C)
    return {t: (C.get(t) or {}).get('aliases', []) for t in topics}


STRENGTH_CACHE = os.path.join(HERE, 'live', 'narrative_strength.json')
STRENGTH_PROMPT = """Rate how strong each Solana memecoin's NARRATIVE is as a play on its trending topic (owner 12-02: 'Warren
Currency' on the Warren Buffett story is the model of a strong one: Buffett said on video he would make a 'Warren
currency' people could have after he died; he died; the coin IS that currency, 21M units like Bitcoin: direct tie to
the #1 story, built on the person's own words, and a money / crypto story at its core).

Score 0-3:
3 = direct and native: the coin is the thing in the story (something the person said / did / owned / named), and the
    story is about money, finance, markets or crypto, OR it is the obvious meme of the story everyone will buy
2 = direct play on the story (named after the person / event / its key meme) without that extra fit
1 = loose or generic tie (pun on a related word, one copy among many with nothing special)
0 = not really about the story

TOPIC: {topic}

COINS:
{coins}

Reply with ONLY a JSON object mapping each ticker to {{"strength": 0-3, "why": "<under 15 words>"}}."""


def _tickers(coins):
    """{mint: ticker as the model sees it}. Cycle 12-29 09:33: the answers come back per ticker, so coins with one ticker in a batch ($2027 x4 before
    New Year) all took the last one's answer; the second one is asked as TICKER#2."""
    used, out = {}, {}
    for c in coins:
        u = c['sym'].lower(); used[u] = used.get(u, 0) + 1; out[c['mint']] = c['sym'] if used[u] == 1 else f"{c['sym']}#{used[u]}"
    return out


def narrative_strength(coins, topic):
    """coins: [dict(mint, sym, name)] on one topic. Returns {mint: (strength, why)}; cached 24h per mint+topic."""
    try: C = json.load(open(STRENGTH_CACHE))
    except Exception: C = {}
    now = time.time(); C = {k: v for k, v in C.items() if now - v.get('t', 0) < 86400}
    out, todo = {}, []
    for c in coins:
        k = f"{c['mint']}:{topic}"
        if k in C: out[c['mint']] = (C[k]['s'], C[k]['why'])
        else: todo.append(c)
    if todo:
        try:
            os.makedirs(ROOM, exist_ok=True)
            key = _tickers(todo[:12]); cl = '\n'.join(f"- ${key[c['mint']]}: {c.get('profile') or profile(c['mint'], c.get('name', ''), c['sym'])}" for c in todo[:12])
            r = subprocess.run(['claude', '-p', '--model', MODEL, '--tools', '', '--strict-mcp-config', '--output-format', 'json'],
                               input=STRENGTH_PROMPT.format(topic=topic, coins=cl), capture_output=True, text=True, cwd=ROOM, timeout=180)
            txt = json.loads(r.stdout)['result']; ans = json.loads(txt[txt.index('{'):txt.rindex('}') + 1])
        except Exception:
            ans = {}
        for c in todo[:12]:
            a = ans.get(key[c['mint']]) or ans.get('$' + key[c['mint']])
            if isinstance(a, dict):
                sv = max(0, min(3, int(a.get('strength') or 0)))
                C[f"{c['mint']}:{topic}"] = dict(t=now, s=sv, why=(a.get('why') or '')[:100]); out[c['mint']] = (sv, C[f"{c['mint']}:{topic}"]['why'])
        _dump(STRENGTH_CACHE, C); _save_profiles()
    return out


WAVE_CACHE = os.path.join(HERE, 'live', 'wave_seen.json'); WAVE_HOLD = 12 * 3600
WAVE_LIVE = False   # audit 12-14 01:48: only the live trader (live_paper.main sets True) records and holds waves. fast_replay and the
                    # post-mortem pass OLD topics to link(): the 00:33 replay stamped the AI and Elon waves 'seen 00:33' (neither was in the
                    # live top 40), so the live linker would have held both until 12:33, and replays read today's held waves into the past.


def wave_topics(topics):
    """A broad wave becomes its own topic when 2+ of its names are trending (DI 'digital intelligence' rides the AI wave).
    Lab 12-13 23:03: a wave stays a topic for 12h after it last qualified. The AI wave went on and off with the top-40 mix (off
    15:02-15:25, 17:48-19:20, 20:56-22:09 when only 'nvidia' was listed), and the runners checked in those gaps went unlinked: Claude
    Official +1,050% (21:46), Ai doomers +625% and Doomer Inu +456% (22:28), all linked to the AI wave by the same linker once it is
    listed. A/B on 40 runners missed in AI-off windows (12-12/13), 2 runs: 4, 4 -> 9, 9 (Claude Official, Ai doomers, Doomer Inu,
    Uncensored AI, TOKEN); 40 controls 7, 7 -> 13, 13, the 6 extra all AI coins the linker links whenever the wave is on (Anthropic /
    OpenAI stock tokens, Act I, Claudeligula, GOAT, Pippin). Trump / Elon held on 60 runners: 3, 2 -> 5, 5 (BODEN -> US politics)."""
    txt = ' '.join((t['topic'] if isinstance(t, dict) else t).lower() for t in topics)
    on = [w for w, words in WAVES.items() if sum(1 for x in words.split() if re.search(rf'\b{x}\b', txt)) >= 2]
    if not WAVE_LIVE: return [dict(topic=w, sources=['wave of today\'s topics']) for w in on]
    t0 = time.time()
    try: seen = json.load(open(WAVE_CACHE))
    except Exception: seen = {}
    if any(t0 - seen.get(w, 0) > 600 for w in on):        # written at most every 10 min per wave (link() runs every 30 s)
        seen.update({w: t0 for w in on})
        try:
            with _SAVE_LOCK: _dump(WAVE_CACHE, seen)
        except Exception: pass
    return [dict(topic=w, sources=['wave of today\'s topics' if w in on else 'wave of the last 12h']) for w in WAVES
            if w in on or t0 - seen.get(w, 0) < WAVE_HOLD]


CRASH = re.compile(r'\b(crash\w*|plung\w*|liquidat\w*|(?:falls?|slips?|slides?|sinks?|drops?|dips?|tumbles?|tanks?|dumps?|sheds?)'
                   r' (?:back )?(?:under|below|to)|falls? back|fears?|panic\w*|capitulat\w*|bloodbath|sell-?off|selloff|rout|slump\w*|tumbl\w*'
                   r'|extreme fear|lowest (?:level )?since|wipes? out)\b', re.I)
CRYPTO = re.compile(r'\b(bitcoin|btc|crypto\w*|solana|sol|ethereum|eth|altcoins?|memecoins?)\b', re.I)
MKT_DROP = dict(BTC=-0.05, SOL=-0.07)        # lab 12-10 17:03: a 24h fall this big makes the fear itself a topic
_MKT = {}


def market_24h():
    """BTC and SOL 24h change from Hyperliquid hourly candles, cached per hour: {'BTC': (chg, price), 'SOL': (...)}."""
    h = int(time.time()) // 3600
    if h in _MKT: return _MKT[h]
    if time.time() - _MKT.get('fail_t', 0) < 300: return {}     # audit 12-10 19:48: link() runs in the 30 s fast watch; with Hyperliquid
    out = {}                                                     # down every call cost up to 2 x 15 s. Retry at most every 5 min.
    for coin in MKT_DROP:
        try:
            end = int(time.time() * 1000)
            body = json.dumps({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": end - 26 * 3600 * 1000, "endTime": end}})
            r = subprocess.run(['curl', '-s', '-m', '10', '-X', 'POST', '-H', 'Content-Type: application/json', '-d', body,
                                'https://api.hyperliquid.xyz/info'], capture_output=True, text=True, timeout=15).stdout
            d = json.loads(r); out[coin] = (float(d[-1]['c']) / float(d[-25]['c']) - 1, float(d[-1]['c']))
        except Exception: pass
    if len(out) == len(MKT_DROP): _MKT.clear(); _MKT[h] = out      # keep only a complete reading
    else: _MKT['fail_t'] = time.time()
    return out


def crash_topics(topics, mkt=True):
    """12-05 lab: on a crash day (SOL -18% in 24h, 'Bitcoin's market cap falls under $1 trillion ... Liquidations',
    'Crypto Security Fears Mount') the market fear itself is a story: PANIC 'Global Crypto Fear' ran +1,067% unlinked.
    Becomes a topic when 2+ of today's topics carry crypto crash / fear headlines.
    Lab 12-10 17:03: it never fired after 12-05 (no shadow or trade ever carried it): only each topic's first headline was read and
    the wording of a normal down day ('Bitcoin falls back to $49,000', 'slips under $49,000', 'slides') did not match. PANIC
    'Global Crypto Fear' (+1,067% / +1,629% / +1,412%), FEAR Fearcoin +683%, POLYBEAR x3 (12-05) and 'Bitcoin Panic' +1,442% (12-10,
    BTC -6.1% in 24h) all ran unlinked. Now: every headline of a topic counts, wider wording, and BTC <= -5% or SOL <= -7% in 24h
    makes the topic on its own (the move is written into the topic so the linker sees it)."""
    n = 0
    for t in topics:
        if not isinstance(t, dict): continue
        txt = ' | '.join([t.get('example') or ''] + [h for h in (t.get('heads') or [])[:6]])
        if any(CRASH.search(x) and CRYPTO.search(x) for x in txt.split(' | ') if x): n += 1
    m = market_24h() if mkt else {}
    hit = [f"{c} {v[0]:+.1%} in 24h to ${v[1]:,.0f}" for c, v in m.items() if v[0] <= MKT_DROP[c]]
    down = any(v[0] <= -0.02 for v in m.values()) if m else True    # headlines alone count only on a red day (a bullish 'crash bets fall'
    if (n >= 2 and down) or hit:                                     # headline matched on 12-10); no market data: headlines decide
        why = ', '.join(hit) or f'{n} of today\'s topics carry crypto crash / fear headlines'
        return [dict(topic='crypto crash / market fear', sources=['market data' if hit else 'crash headlines in today\'s topics'],
                     example=f"Crypto market falling: {why}")]
    return []


def calendar_topics(t=None):
    """Seasonal themes for this month and the next (coins launch ahead of the holiday)."""
    g = time.gmtime(t or time.time()); m = g.tm_mon; y = g.tm_year + (m > 1)
    note = {'new year': f"New Year {y}; coins named after the year {y} itself count"}   # cycle 12-29 09:33
    return [dict(topic=x, sources=['calendar'], **({'example': note[x][:80]} if x in note else {})) for x in dict.fromkeys(CALENDAR.get(m, []) + CALENDAR.get(m % 12 + 1, []))]


YEAREND_CACHE = os.path.join(HERE, 'live', 'yearend_memes.json')
YEAREND_PROMPT = """These are news headlines and summaries of {year}'s year-end lists (top memes, viral moments, year in search,
year in review). List the MEMES they name: viral animals, meme characters, catchphrases, internet moments and people famous
for a meme, short and lowercase, most mentioned first (e.g. 'punch the monkey', 'nihilist penguin', '67'). Only names that
appear in the text. Leave out generic words (memes, tiktok, google, youtube, india, year, viral, trends), news events,
films, games, sports results and celebrities who are only in a list of top searches. At most 25.

TEXT:
{text}

Reply with ONLY a JSON list of strings."""


def yearend_topics(t=None, refresh=False):
    """Lab 12-11 08:03: in December (and the first week of January) the year-end lists ('Top 10 memes of 2026', Google Year in
    Search, TikTok's year in review) bring the year's memes back, and coins named after them run again: 7 missed runners 12-04..12-11
    (Jimothy Attack Mode +502%, Meme of the Year +708%, The Persistent Penguin +763%, Spotify Wrapped +1,668%, Punch The Monkey
    +653%...). One calendar topic whose headlines carry the names the lists mention (Bing News, cached 12h; refresh=True only off the
    trader's main loop, from the background scan)."""
    g = time.gmtime(t or time.time())
    if not (g.tm_mon == 12 or (g.tm_mon == 1 and g.tm_mday <= 7)): return []
    year = g.tm_year if g.tm_mon == 12 else g.tm_year - 1
    try: C = json.load(open(YEAREND_CACHE))
    except Exception: C = {}
    if refresh and (C.get('year') != year or time.time() - C.get('t', 0) > 12 * 3600):
        import urllib.parse
        text = []
        for q in (f'memes of {year}', f'biggest memes {year}', f'viral moments {year}', f'year ender {year} memes'):
            x = subprocess.run(['curl', '-sL', '-m', '15', 'https://www.bing.com/news/search?format=rss&q=' + urllib.parse.quote(q)],
                               capture_output=True, text=True).stdout
            for ti, d in re.findall(r'<item><title>(.*?)</title>.*?<description>(.*?)</description>', x, re.S):
                if str(year) in ti + d: text.append(html.unescape(f'{ti} | {d}')[:320])
            time.sleep(1)                              # Google News titles too (12-11: 'Punch The Monkey, 7 Memes That Broke The Internet')
            x = subprocess.run(['curl', '-sL', '-m', '15', 'https://news.google.com/rss/search?hl=en-US&gl=US&ceid=US:en&q='
                                + urllib.parse.quote(f'{q} when:14d')], capture_output=True, text=True).stdout
            text += [html.unescape(ti)[:200] for ti in re.findall(r'<item><title>(.*?)</title>', x) if str(year) in ti]
            time.sleep(1)
        text = list(dict.fromkeys(text))[:60]; names = None
        if len(text) >= 5:
            try:
                os.makedirs(ROOM, exist_ok=True)
                r = subprocess.run(['claude', '-p', '--model', MODEL, '--tools', '', '--strict-mcp-config', '--output-format', 'json'],
                                   input=YEAREND_PROMPT.format(year=year, text='\n'.join(f'- {x}' for x in text)), capture_output=True, text=True, cwd=ROOM, timeout=180)
                txt = json.loads(r.stdout)['result']; names = json.loads(txt[txt.index('['):txt.rindex(']') + 1])
            except Exception: names = None
        if names is not None:
            bad = GENERIC | {'memes', 'tiktok', 'google', 'youtube', 'instagram', 'india', 'year', 'viral', 'trends', str(year)}
            names = [n.strip().lower() for n in names if isinstance(n, str) and 2 <= len(n.strip()) <= 40 and n.strip().lower() not in bad]
            C = dict(t=time.time(), year=year, names=list(dict.fromkeys(names))[:25], n_heads=len(text))
            _dump(YEAREND_CACHE, C)
    if C.get('year') != year or not C.get('names'): return []
    nm = ', '.join(C['names']); heads = []
    while nm and len(heads) < 4:                      # the linker shows an example (80 chars) and up to 4 headlines (90 chars each)
        cut = nm[:88].rsplit(', ', 1)[0] if len(nm) > 88 else nm; heads.append(cut); nm = nm[len(cut):].lstrip(', ')
    return [dict(topic=f'year-end memes of {year}', sources=['calendar', 'year-end lists'],
                 example=f"the year's memes back in the {year} year-end lists", heads=heads)]


CHAIN_CACHE = os.path.join(HERE, 'live', 'chain_news.json')
CHAIN_JUNK = re.compile(r'price|trades at|pivot|downtrend|uptrend|\bcharts?\b|chartbild|prediction|referral|basketball|soccer|football|varsity|maxpreps'
                        r'|\betf\b|surges?|rall(y|ies)|plunge|tumbles?|soars?|breakout|support|resistance|analysts?|forecast|how to|outlook|whales?', re.I)


def chain_news(refresh=False):
    """Lab 12-13 11:03: Solana's own stories as linker topics. Coins launch on Solana-native events that none of our feeds carry: the
    WSOP Solana Showdown (FaZe Adapt beat Botez for a WSOP bracelet, PokerNews only) ran 'Adapt WSOP' x2 +841% / +793%, All Inu
    +1,613% ('solana is fully advertising poker') and 'World Series of Poker' +550% on 12-12/13. Google News 'solana -price' (last
    24h) headlines minus price / chart / sports pages are grouped into stories (two headlines from different outlets sharing two
    distinctive words); each story of 2+ outlets is a topic named after its most shared words ('wsop showdown bahamas'). Like the
    year-end topic, the linker sees them, the name-stem matcher does not ('solana' is never a story word). Cached 2h; refreshed
    only off the trader's main loop."""
    try: C = json.load(open(CHAIN_CACHE))
    except Exception: C = {}
    if refresh and time.time() - C.get('t', 0) > 2 * 3600 and time.time() - C.get('tried', 0) > 1200:
        x = subprocess.run(['curl', '-sL', '-m', '15', '-A', 'Mozilla/5.0', 'https://news.google.com/rss/search?q=solana+-price+when:1d&hl=en-US&gl=US&ceid=US:en'],
                           capture_output=True, text=True).stdout
        items = []
        for t in re.findall(r'<item><title>(.*?)</title>', x):
            t = html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', t)).strip()
            head, _, outlet = t.rpartition(' - ')
            if not head or CHAIN_JUNK.search(head): continue   # the search matched Solana in the article; the headline may not say it
            items.append((head, outlet.strip().lower()))
        if not items:   # audit 12-13 13:48: a failed or empty fetch kept nothing and wrote empty stories with a fresh time, so
            C['tried'] = time.time(); _dump(CHAIN_CACHE, C)   # the topic was blank for 2h; now the last stories stay (until 6h old)
        else:                                              # and the fetch is retried after 20 min
            try:
                import narrative_scan as N; stop = N.STOP | N.COMMON
            except Exception: stop = set()
            skip = stop | GENERIC | {'solana', 'sol', 'million', 'billion', 'first', 'after', 'with', 'from', 'says', 'over', 'into', 'their', 'this', 'that', 'than', 'more'}
            W = [{w for w in re.findall(r'[a-z][a-z0-9]{2,}', h.lower()) if w not in skip} for h, _ in items]
            par = list(range(len(items)))
            def root(i):
                while par[i] != i: par[i] = par[par[i]]; i = par[i]
                return i
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    if len(W[i] & W[j]) >= 2: par[root(i)] = root(j)   # a story still needs 2+ outlets (below)
            groups = {}
            for i in range(len(items)): groups.setdefault(root(i), []).append(i)
            stories = []
            for g in groups.values():
                if len({items[i][1] for i in g}) < 2: continue
                cnt = {}
                for i in g:
                    for w in W[i]: cnt[w] = cnt.get(w, 0) + 1
                first = re.findall(r'[a-z][a-z0-9]{2,}', items[g[0]][0].lower())
                top = sorted((w for w, k in cnt.items() if k >= 2), key=lambda w: (-cnt[w], first.index(w) if w in first else 99))[:3]
                if not top: continue
                heads = list(dict.fromkeys(items[i][0][:100] for i in g))[:5]
                stories.append(dict(topic=' '.join(top), heads=heads, outlets=len({items[i][1] for i in g})))
            stories.sort(key=lambda s: -s['outlets'])
            C = dict(t=time.time(), stories=stories[:5], n_items=len(items))
            _dump(CHAIN_CACHE, C)
    if time.time() - C.get('t', 0) > 6 * 3600: return []
    return [dict(topic=s['topic'], sources=['solana news'], example=s['heads'][0], heads=s['heads'][1:5]) for s in C.get('stories') or []]


def _load():
    try: return json.load(open(CACHE))
    except Exception: return {}


_SAVE_LOCK = threading.Lock()


def _dump(path, obj):
    """Audit 12-11 22:48: atomic write (temp file + rename). link() runs in the runner-sweep and scan threads and in the main loop at
    the same time; a plain open(path, 'w') can be read half-written by another thread (_load -> {} -> that thread saves a wiped cache)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, 'w') as f: json.dump(obj, f)
    os.replace(tmp, path)


def answer_topic(tp, names):
    """The topic the model picked, as written in our list. Lab 12-09 20:03: the model often copies the whole topic line
    ('fed rate decision (scheduled event)'), which the exact-name check threw away: FOMC Countdown +1,973% on the Fed
    decision day was answered 0.9 and logged missed. Strip one trailing '(sources)' / ': example' and ignore case."""
    if not isinstance(tp, str): return None
    t = tp.strip().lstrip('-').strip().strip('"\'').strip()
    if t in names: return t
    low = {n.lower(): n for n in names}
    for c in (t, re.sub(r'\s*\([^()]*\)\s*$', '', t).strip(), t.split(': ')[0].strip()):
        if c in names: return c
        if c.lower() in low: return low[c.lower()]
    return None


def link(coins, topics, min_conf=0.6, fresh=False, extra=()):
    """coins: [dict(mint, sym, name)], topics: [dict(topic, sources, example)] or [str]. Returns {mint: (topic, conf, why)}.
    fresh=True asks the model again instead of reading the 6h cache (the runner sweep's second draw, cycle 12-14 03:33).
    extra: topics shown after the top 40 (the runner sweep's no-story coins of the day, lab 12-14 05:03)."""
    C = _load(); out = {}; todo = []
    topics = list(topics[:40]) + wave_topics(topics[:40]) + crash_topics(topics[:40]) + [c for c in calendar_topics() if c['topic'] not in {t['topic'] if isinstance(t, dict) else t for t in topics[:40]}]
    topics += yearend_topics()                         # lab 12-11 08:03: December year-end lists revive the year's memes (cached names only)
    topics += [x for x in extra if x['topic'] not in {t['topic'] if isinstance(t, dict) else t for t in topics}]
    topics += [c for c in chain_news(refresh=threading.current_thread() is not threading.main_thread()) if c['topic'] not in {t['topic'] if isinstance(t, dict) else t for t in topics}]   # lab 12-13 11:03
    tkey = hashlib.sha1(json.dumps(sorted(t['topic'] if isinstance(t, dict) else t for t in topics)).encode()).hexdigest()[:10]
    for c in coins:
        k = f"{c['mint']}:{tkey}"
        if k in C and time.time() - C[k]['t'] < 6 * 3600 and not fresh:
            if C[k]['topic']: out[c['mint']] = (C[k]['topic'], C[k]['conf'], C[k]['why'])
        else: todo.append(c)
    if not todo: return out
    os.makedirs(ROOM, exist_ok=True)
    tl = '\n'.join(f"- {t['topic']} ({', '.join(t.get('sources', [])[:4])}){': ' + t['example'][:80] if t.get('example') else ''}"
                   + ''.join(f" | {h[:90]}" for h in (t.get('heads') or [])[:4] if h != t.get('example'))   # 12-05: other headlines carry sub-stories
                   if isinstance(t, dict) else f'- {t}' for t in topics)
    names = {t['topic'] if isinstance(t, dict) else t for t in topics}
    for i in range(0, len(todo), 15):
        batch = todo[i:i + 15]
        for c in batch: c['_p'] = c.get('profile') or profile(c['mint'], c.get('name', ''), c['sym'], (c.get('twitter'), c.get('website')))
        key = _tickers(batch)
        cl = '\n'.join(f"- ${key[c['mint']]}: {c['_p']}" for c in batch)
        try:
            r = subprocess.run(['claude', '-p', '--model', MODEL, '--tools', '', '--strict-mcp-config', '--output-format', 'json'],
                               input=PROMPT.format(topics=tl, coins=cl), capture_output=True, text=True, cwd=ROOM, timeout=180)
            txt = json.loads(r.stdout)['result']; ans = json.loads(txt[txt.index('{'):txt.rindex('}') + 1])
        except Exception:
            continue
        for c in batch:
            a = ans.get(key[c['mint']]) or ans.get('$' + key[c['mint']])
            tp = answer_topic(a.get('topic'), names) if isinstance(a, dict) else None
            try: cf = float(a.get('confidence') or 0) if isinstance(a, dict) else 0.0
            except (TypeError, ValueError): cf = 0.0
            ok = tp is not None and cf >= min_conf
            C[f"{c['mint']}:{tkey}"] = dict(t=time.time(), topic=tp if ok else None, conf=cf if ok else 0,
                                           why=(a.get('why') or '')[:100] if ok else '', pl=len(c.get('_p') or ''))
            if ok: out[c['mint']] = (tp, cf, a.get('why', ''))
    with _SAVE_LOCK:   # audit 12-11 22:48: merge with the file as it is now (newest answer per key wins): each caller saved the cache
        D = _load()    # it loaded before its model call (30-60 s), dropping answers other threads saved meanwhile
        for k, v in C.items():
            if k not in D or (D[k].get('t') or 0) <= (v.get('t') or 0): D[k] = v
        _dump(CACHE, {k: v for k, v in D.items() if time.time() - (v.get('t') or 0) < 24 * 3600})
    _save_profiles()
    return out


if __name__ == '__main__':
    import sys
    log = [json.loads(l) for l in open(os.path.join(HERE, 'live', 'narrative_snapshots.jsonl'))][-1]
    topics = [dict(topic=t, sources=s) for t, s in list((log.get('topic_src') or {}).items())[:40]]
    coins = []
    for m in sys.argv[1:]:
        pr = profile(m); sym = re.search(r'\(\$([^)]*)\)', pr).group(1) if '($' in pr else m[:6]
        coins.append(dict(mint=m, sym=sym, profile=pr)); print(pr, '\n')
    print(link(coins, topics, min_conf=0.0))
