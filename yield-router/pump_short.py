"""Paper 'pump short' sleeve, run hourly by tracker.py: short Hyperliquid perps after a meme-style pump starts to fade.

Rule (short_pumps.py, ~208 days, every Hyperliquid perp; the only setup that made money in both halves with a small
worst trade): a coin closes >= +50% above its 72h low, its biggest run in 14 days. Wait until an hourly close is 15%
below the highest high since that signal (the top looks in), then short at 1x. Stop-loss 25% above entry (squeezes),
take profit 50% below entry, 7 days max. Backtest: 99 trades, 68% won, +5.3% per trade, worst -29%.

CLOSED FOR NEW SHORTS 12-31 (NEW = False): tested on every Binance perp since 2021, dead coins included, years the rule was not chosen on: -5.5% a trade at +100% (963 trades; what the
code really used, short_pumps.PUMP) and -4.5% at +50% (3,142 trades, down in every year). Open shorts run to their normal exit. RESEARCH.md 12-31, question 108.

Paper only: $500, 5 shorts of $100, no leverage (a 1x short is liquidated only at +100%, far past the stop).
Funding is applied every hour from the live Hyperliquid rate (shorts earn it when positive).
"""
import json, os, time
import short_pumps as SP

CAPITAL, SLOTS, SIZE, STOP, TARGET, MAX_H, DROP = 500.0, 5, 100.0, 0.25, 0.50, 168, 0.15
NEW = False   # 12-31: no new shorts, the rule loses on unseen years


def candles(coin, hours=24 * 23):   # 14 days of history before a pump + 7 days to wait for the fade + slack
    now = int(time.time()) * 1000
    d = SP.post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": now - hours * 3600000, "endTime": now}}, timeout=30)
    try: return [(x['t'] // 1000, float(x['o']), float(x['h']), float(x['l']), float(x['c'])) for x in d][:-1]
    except Exception: return []


def run(state, hl):
    """hl: tracker snapshot of Hyperliquid markets (normalized name -> px, funding_h, hl_name)."""
    B = state.setdefault('pump_short', dict(started=int(time.time()), cash=CAPITAL, banked=0.0, positions={}, trades=[], done=[], last_t=0))
    now = int(time.time()) // 3600 * 3600; notes = []
    hours = max(0, min(6, (now - B['last_t']) // 3600)) if B['last_t'] else 1; B['last_t'] = now
    byname = {v.get('hl_name', k): v for k, v in hl.items()}
    # manage open shorts
    for c in list(B['positions']):
        p = B['positions'][c]; m = byname.get(c)
        if not m: continue
        px = m['px']; p['funding'] += p['usd'] * m['funding_h'] * hours
        C = [x for x in candles(c, 24) if x[0] >= p.get('checked', p['t'])]
        hi = max([x[2] for x in C] + [px]); lo = min([x[3] for x in C] + [px]); p['checked'] = now
        age = (now - p['t']) / 3600; why = None
        if hi >= p['entry'] * (1 + STOP): exitp, why = p['entry'] * (1 + STOP), 'squeeze stop +25%'
        elif lo <= p['entry'] * (1 - TARGET): exitp, why = p['entry'] * (1 - TARGET), 'target -50%'
        elif age >= MAX_H: exitp, why = px, '7-day limit'
        p['last'] = px
        if why:
            pnl = p['usd'] * (1 - exitp / p['entry']) - p['usd'] * SP.COST * 2 + p['funding']
            B['cash'] += p['usd'] + min(0.0, pnl); B['banked'] += max(0.0, pnl)
            B['trades'].append(dict(coin=c, t_in=p['t'], t_out=now, entry=p['entry'], exit=exitp, pnl=round(pnl, 2), why=why))
            del B['positions'][c]; notes.append(f"[pump short] closed {c} ({why}): ${pnl:+.2f}")
    # new shorts: scan every non-major perp for a faded pump that triggers at the latest closed hour
    if NEW and len(B['positions']) < SLOTS:
        for name, m in sorted(byname.items(), key=lambda kv: -kv[1].get('vol24', 0)):
            if len(B['positions']) >= SLOTS or B['cash'] < SIZE: break
            if name in SP.MAJORS or name in B['positions'] or m.get('vol24', 0) < 2e5: continue
            C = candles(name)
            if len(C) < 24 * 15: continue
            for i in [i for i in SP.pumps(C) if i >= len(C) - 24 * 7]:
                key = f'{name}@{C[i][0]}'
                if key in B['done']: continue
                e = SP.entry_index(C, i, f'drop {int(DROP * 100)}%')
                if e == len(C):                        # triggered on the last closed hour: short now
                    B['cash'] -= SIZE; B['done'] = (B['done'] + [key])[-500:]
                    B['positions'][name] = dict(t=now, entry=m['px'], usd=SIZE, funding=0.0, last=m['px'], checked=now,
                                                top=max(x[2] for x in C[i:]), pump=round(C[i][4] / min(x[3] for x in C[i - 72:i + 1]) - 1, 2))
                    notes.append(f"[pump short] shorted {name} $100 at {m['px']:.6g}: pumped +{B['positions'][name]['pump'] * 100:.0f}% in 72h, "
                                 f"now {(1 - m['px'] / B['positions'][name]['top']) * 100:.0f}% off its top")
                    break
                if e is not None and e < len(C): B['done'] = (B['done'] + [key])[-500:]   # trigger passed before we saw it
            time.sleep(0.15)
    return notes


def value(B):
    return B['cash'] + B['banked'] + sum(p['usd'] + p['usd'] * (1 - p['last'] / p['entry']) + p['funding'] for p in B['positions'].values())


def lines(state):
    B = state.get('pump_short')
    if not B: return ['Not started yet.']
    tr = B['trades']; won = [t for t in tr if t['pnl'] > 0]
    L = [f"**${value(B):,.2f}** from ${CAPITAL:,.0f} (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; "
         f"stop +25%, target -50%, 7 days max. No new shorts since 12-31: on 2021 to 2026-04 the rule lost 4.5 to 5.5% a trade.",
         f"Closed {len(tr)}" + (f", won {len(won)}, P&L ${sum(t['pnl'] for t in tr):+,.2f}" if tr else '') + f"; banked ${B['banked']:,.2f}.", '']
    if B['positions']:
        L += ['| Short | Since | Entry | Now | P&L | Funding |', '|---|---|---|---|---|---|']
        for c, p in B['positions'].items():
            L.append(f"| {c} | {time.strftime('%m-%d %H:00', time.gmtime(p['t']))} | {p['entry']:.6g} | {p['last']:.6g} | "
                     f"{(1 - p['last'] / p['entry']) * 100:+.1f}% | ${p['funding']:+.2f} |")
    for t in tr[-8:]:
        L.append(f"- {t['coin']}: {t['why']}, ${t['pnl']:+.2f}")
    return L
