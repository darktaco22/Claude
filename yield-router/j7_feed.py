#!/usr/bin/env python3
"""J7Tracker feed listener: which tokens are tracked X / social accounts posting about right now?

Uses J7Tracker's documented Feed API with YOUR OWN account (docs.j7tracker.io: server-side use of your own account is
permitted). J7 resolves contract addresses in posts and sends a `token_meta` event per token (mint, symbol, market cap,
launchpad). This script records one line per (post, token) to tracker_data/j7_mentions.jsonl. social_scan.py counts
those mentions (and distinct authors) over the last hours as an attention source.

Setup (once, on the machine that runs it):
  1. Create a J7Tracker account yourself and log in at https://j7tracker.io in a browser.
     The docs recommend a separate login for scripts: a session shared with an open tab rotates under both.
  2. Copy the `__Host-j7_rt` cookie value for core.j7tracker.io (browser dev tools -> Application -> Cookies).
  3. Save it to ~/.j7_refresh_token (chmod 600), or set J7_REFRESH_TOKEN for the first run.
     The token ROTATES on every refresh; this script writes the newest one back to ~/.j7_refresh_token. Never commit it.
  4. pip install "python-socketio[client]"
Run:
  python3 j7_feed.py              # listen forever (reconnects, renews the 12-hour JWT every ~6 hours)
  python3 j7_feed.py --minutes 10 # listen for 10 minutes, then exit
"""
import json, os, re, sys, time, threading, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tracker_data', 'j7_mentions.jsonl')
TOKEN_FILE = os.path.expanduser(os.environ.get('J7_REFRESH_TOKEN_FILE', '~/.j7_refresh_token'))
HOSTS = ['https://nyc.j7tracker.io', 'https://dfw.j7tracker.io']
MINT_RX = re.compile(r'\b[1-9A-HJ-NP-Za-km-z]{32,44}\b')


def load_refresh():
    if os.path.exists(TOKEN_FILE): return open(TOKEN_FILE).read().strip()
    tok = os.environ.get('J7_REFRESH_TOKEN', '').strip()
    if not tok: raise SystemExit(f'No refresh token: save it to {TOKEN_FILE} or set J7_REFRESH_TOKEN (see the setup notes in this file).')
    save_refresh(tok); return tok


def save_refresh(tok):
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f: f.write(tok)


def refresh_jwt():
    """POST /api/auth/refresh with the rotating __Host-j7_rt cookie; store the new one. Returns the JWT."""
    rt = load_refresh()
    req = urllib.request.Request('https://core.j7tracker.io/api/auth/refresh', data=b'', method='POST', headers={
        'Origin': 'https://j7tracker.io', 'X-J7-Auth': '1', 'Cookie': f'__Host-j7_rt={rt}', 'User-Agent': 'yield-router-j7-feed'})
    try:
        resp = urllib.request.urlopen(req, timeout=30)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors='replace')[:200]
        raise SystemExit(f'J7 refresh failed ({e.code}): {body}. If it says reused/expired/revoked, log in again and save a new token.')
    for h in resp.headers.get_all('Set-Cookie') or []:
        m = re.match(r'__Host-j7_rt=([^;]+)', h)
        if m: save_refresh(m.group(1))
    d = json.load(resp)
    if not d.get('success'): raise SystemExit(f'J7 refresh failed: {d}')
    print(f"J7: logged in as {d.get('username')}, JWT valid until {time.strftime('%Y-%m-%d %H:%M', time.gmtime(d['expiresAt'] / 1000))} UTC", flush=True)
    return d['token']


def record(rows):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'a') as f:
        for r in rows: f.write(json.dumps(r, separators=(',', ':')) + '\n')


def listen(minutes=None):
    import socketio
    state = dict(jwt=refresh_jwt(), got=time.time()); items = {}; seen = set(); lock = threading.Lock()
    sio = socketio.Client(reconnection=True, reconnection_delay=2, reconnection_delay_max=30)

    def item_info(t):
        a = t.get('author') or {}
        return dict(handle=a.get('handle') or a.get('username') or a.get('screen_name'), followers=a.get('followers') or a.get('followersCount'),
                    platform=t.get('platform') or 'x', url=t.get('tweetUrl'))

    def remember(t):
        if not isinstance(t, dict) or not t.get('id'): return
        with lock: items[t['id']] = item_info(t)

    @sio.event
    def connect():
        sio.emit('user_connected', state['jwt'])

    @sio.on('auth_error')
    def auth_error(e):
        print('J7 auth error:', e, flush=True)

    @sio.on('initialTweets')
    def initial(lst):
        for t in lst or []: remember(t)

    for ev in ('tweet', 'tweet_update', 'external_message'):
        sio.on(ev, remember)

    @sio.on('token_meta')
    def token_meta(e):
        m = e.get('mint'); tm = e.get('tokenMeta') or {}; key = (e.get('id'), m)
        if not m or key in seen: return
        seen.add(key)
        time.sleep(3)   # token_meta can arrive before its post: give the post a moment
        with lock: info = items.get(e.get('id'), {})
        record([dict(t=int(time.time()), item=e.get('id'), mint=m, symbol=tm.get('symbol'), name=tm.get('name'), mcap=tm.get('marketCapUsd'),
                     market=tm.get('market'), chain=tm.get('chain') or 'solana', **info)])

    end = time.time() + minutes * 60 if minutes else None
    host = HOSTS[0]
    while True:
        try:
            sio.connect(host, transports=['websocket'], auth={'token': state['jwt']})
            while sio.connected and (end is None or time.time() < end):
                time.sleep(5)
                if time.time() - state['got'] > 6 * 3600:   # renew the 12-hour JWT; used on the next connect
                    state['jwt'] = refresh_jwt(); state['got'] = time.time(); sio.disconnect()
            if end and time.time() >= end: break
        except Exception as ex:
            print('J7 feed connect error:', ex, flush=True); host = HOSTS[1] if host == HOSTS[0] else HOSTS[0]; time.sleep(10)
        finally:
            try: sio.disconnect()
            except Exception: pass
    print(f'J7 feed: stopped; {len(seen)} token mentions recorded this run', flush=True)


def recent(hours=24):
    """{mint: dict(mentions, authors, symbol, last)} from the last `hours` (used by social_scan.py)."""
    if not os.path.exists(OUT): return {}
    cut = time.time() - hours * 3600; out = {}
    for line in open(OUT):
        try: r = json.loads(line)
        except Exception: continue
        if r['t'] < cut or r.get('chain', 'solana') != 'solana': continue
        o = out.setdefault(r['mint'], dict(mentions=0, authors=set(), symbol=r.get('symbol'), last=0))
        o['mentions'] += 1; o['last'] = max(o['last'], r['t'])
        if r.get('handle'): o['authors'].add(r['handle'])
    return out


if __name__ == '__main__':
    mins = float(sys.argv[sys.argv.index('--minutes') + 1]) if '--minutes' in sys.argv else None
    listen(mins)
