"""PumpPortal public data stream (owner 12-02: "find a way to access pump.fun's explore page"). pump.fun's site blocks
automated access and its list API now 404s; PumpPortal (wss://pumpportal.fun/api/data, no key for these) streams every
NEW pump.fun coin (name, symbol, creator buy) and every GRADUATION (bonding curve filled -> PumpSwap pool) in real time.
Trades need a SOL-funded key (a wallet): not used (paper only, no wallets).

A background thread (started by live_paper) keeps the last 6h in memory and mirrors it to live/pump_stream.json:
  new[mint]       = dict(t, name, sym, sol)      launches, matched to trending topics by live_paper.launch_watch
  graduated[mint] = dict(t)                       graduations: the hottest pump.fun coins, fed to the scan + viral watch
"""
import json, os, threading, time

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'live', 'pump_stream.json')
STATE = dict(new={}, graduated={}, t=0, connected=False, msgs=0)
_lock = threading.Lock()


def _on_message(ws, raw):
    try: d = json.loads(raw)
    except Exception: return
    now = time.time(); m = d.get('mint')
    with _lock:
        STATE['msgs'] += 1
        if d.get('txType') == 'create' and m:
            STATE['new'][m] = dict(t=now, name=(d.get('name') or '')[:60], sym=(d.get('symbol') or '')[:20], sol=round(float(d.get('solAmount') or 0), 3),
                                   uri=d.get('uri'))
        elif d.get('txType') == 'migrate' and m:
            STATE['graduated'][m] = dict(t=now, pool=d.get('pool'))


def _on_open(ws):
    STATE['connected'] = True
    ws.send(json.dumps({'method': 'subscribeNewToken'})); ws.send(json.dumps({'method': 'subscribeMigration'}))


def _run():
    import websocket
    while True:
        try:
            ws = websocket.WebSocketApp('wss://pumpportal.fun/api/data', on_message=_on_message, on_open=_on_open)
            ws.run_forever(ping_interval=30, ping_timeout=10)
        except Exception:
            pass
        STATE['connected'] = False
        time.sleep(10)                                  # reconnect after a drop


def _flush():
    while True:
        time.sleep(60)
        now = time.time()
        with _lock:
            for k in ('new', 'graduated'):
                STATE[k] = {m: v for m, v in STATE[k].items() if now - v['t'] < 6 * 3600}
            STATE['t'] = now
            try: json.dump(STATE, open(OUT, 'w'))
            except Exception: pass


def start():
    if STATE.get('started'): return
    STATE['started'] = True; STATE['since'] = time.time()
    threading.Thread(target=_run, daemon=True).start(); threading.Thread(target=_flush, daemon=True).start()


def snapshot():
    with _lock: return dict(new=dict(STATE['new']), graduated=dict(STATE['graduated']), connected=STATE['connected'], msgs=STATE['msgs'], since=STATE.get('since', 0))


if __name__ == '__main__':
    start(); time.sleep(75); s = snapshot()
    print('connected', s['connected'], 'messages', s['msgs'], 'new', len(s['new']), 'graduated', len(s['graduated']))
    print([(v['name'], v['sym']) for v in list(s['new'].values())[:15]])
