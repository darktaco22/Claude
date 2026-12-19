"""Long-term operator (owner 12-02): "The long term trader needs to be flexible and highly complex... constantly watching
and analyzing and making decisions based off what it finds. Farming fees where the attention is and setting up longs or
sells for support zones. USDC lending only for parking profits for future compounding when it's best served."

One paper book ($1,000), run hourly by tracker.py. Every hour it re-decides three sleeves and a parking bucket:

  farm_attention  unhedged LP in the legitimate-business pool where attention is (the trend finder has its story, or the
                  pool's last 4h trade faster than its 24h pace). Exits: carry_variants.attention_exit (+3% and the
                  story and trading fade; profit lock at half the best gain) or -10%.
  farm_hedged     hedged LP (price shorted on Hyperliquid) in the 2 best pools by fees + funding - hedging loss.
  zones           perp trades at support and resistance zones (supports.json levels + 30-day swing highs/lows):
                    long   price 0-2.5% above a support and the last hour closed green; stop 3% under the support,
                           target the next resistance (at least +6%)
                    short  breakdown (last hour closed 1%+ under a support it held a day ago) or rejection (within 1.5%
                           under a resistance and the last hour closed red); stop 3% above the level, target the next
                           support below. 2x, 10% of the book per trade, at most 3 open, real hourly funding.
  parked          realised profits are swept here daily and earn USDC lending; they go back to work (farm_hedged)
                  when the best pool pays 5x lending or more ("when it's best served").
Capital: zones take what their trades need; free cash goes to the farms (attention first when one qualifies); lending
holds only parked profits, or everything when nothing pays 3x lending.
"""
import json, math, os, re, time
import carry_book as CB, carry_variants as CV

HERE = os.path.dirname(os.path.abspath(__file__))
CAP = 1000.0
REDEPLOY_PARKED = False   # owner 12-02: banked / parked profit stays in lending
LOCK = 0.5          # book profit lock: half of the best profit
# attention farm (owner 12-02): SOL-paired pools get a SOL short so the price risk is the asset itself; a 3% bin range is
# re-centred when price leaves it (out of range earns nothing); loss stop 8%; exit when TRADING fades (not news);
# entries ranked by the current fee pace so a fresh spike wins.
# trend rotation (owner 12-02): the most popular legitimate story gets a vehicle: its pool (attention farm), else a perp
# long; a held story that a clearly bigger one overtakes is rotated out; an asset we rotated out of is shorted (perp)
# if it then falls through our stop level while its story fades.
TREND = dict(paused=True,   # owner 12-08 'yes': trend longs and rotation shorts paused (operator -$119; zones paused 12-06)
             min_score=10, beat=1.2, frac=0.15, lev=2.0, stop=0.05, tp=0.12, trail_at=0.06, max_h=72,
             short_frac=0.10, short_drop=0.05, short_stop=0.04, short_tp=0.08, short_h=48, watch_h=48)
ATT_V = dict(hedged=False, n=1, switch=0.5, pay_h=4, min_hold_h=4, stop=0.08, rising=False, range=0.03, sol_hedge=True, fade=True, rank_now=True,
             learn=True,   # learn: skip entry conditions the decision journal proved losing (carry_variants.lesson_ok)
             bank=True, dip_reentry=0.03)   # owner 12-02: bank gains (not redeployed); re-open a pool we took profit on after a 3% dip
ZONE = dict(paused=True, frac=0.10, lev=2.0, max_open=3, near=0.025, stop=0.03, min_tp=0.06, brk=0.01, rej=0.015)
ZONE_COINS = ['SOL', 'BTC', 'ETH', 'ZEC', 'JUP', 'PUMP', 'HYPE']


def candles(coin, interval, days):
    end = int(time.time() * 1000)
    d = CB._curl('https://api.hyperliquid.xyz/info', {"type": "candleSnapshot", "req": {"coin": coin, "interval": interval,
                                                       "startTime": end - days * 86400 * 1000, "endTime": end}})
    return [dict(t=c['t'], o=float(c['o']), h=float(c['h']), l=float(c['l']), c=float(c['c'])) for c in d] if isinstance(d, list) else []


def since(coin, t0):
    """Hourly candles from the last run's hour to now (audit 12-02: H[-hours:] took only the current partial candle, so a
    stop touched earlier in the hour between runs was missed)."""
    return [c for c in candles(coin, '1h', 1) if c['t'] >= t0 * 1000]


def zones(coin, px, supports):
    """Support and resistance levels: the plan's support levels plus 30-day swing lows/highs (+-3 days)."""
    D = candles(coin, '1d', 45)
    lows = [D[i]['l'] for i in range(3, len(D) - 3) if D[i]['l'] == min(x['l'] for x in D[i - 3:i + 4])]
    highs = [D[i]['h'] for i in range(3, len(D) - 3) if D[i]['h'] == max(x['h'] for x in D[i - 3:i + 4])]
    if D: highs.append(max(x['h'] for x in D[-30:]))
    sup = sorted(set([round(x, 10) for x in (supports.get(coin, {}).get('levels') or []) + lows]))
    res = sorted(set(round(x, 10) for x in highs))
    return [s for s in sup if s > 0], res


def zone_setups(P, supports, held):
    out = []
    for coin in ZONE_COINS:
        if coin in held or coin not in P: continue
        H = candles(coin, '1h', 2)
        if len(H) < 26: continue
        px = H[-1]['c']; last = H[-2] if H[-1]['t'] > time.time() * 1000 - 3600 * 1000 else H[-1]   # last CLOSED hour
        green = last['c'] > last['o']; day_ago = H[-25]['c']
        sup, res = zones(coin, px, supports)
        below = [s for s in sup if s < px]; above = [r for r in res if r > px]
        s0 = max(below) if below else None; r0 = min(above) if above else None
        if s0 and px <= s0 * (1 + ZONE['near']) and green:
            tp = max(r0 or 0, px * (1 + ZONE['min_tp']))
            out.append(dict(coin=coin, side='long', px=px, stop=s0 * (1 - ZONE['stop']), tp=tp,
                            why=f"{(px / s0 - 1) * 100:.1f}% above support {s0:.6g}, last hour green; target {tp:.6g}"))
        broke = [s for s in sup if last['c'] < s * (1 - ZONE['brk']) and day_ago > s]
        lvl = min(broke) if broke else None   # audit 12-06: was max(broke) = the FARTHEST broken level (ETH short 1294 with stop at 1536+3% = +22%, target -6%)
        if broke and px >= lvl * (1 - ZONE['brk'] - ZONE['near']):   # only short a fresh break near the level (stop ~3% past it, like the long side's 'near')
            nxt = max([s for s in sup if s < px * 0.99] or [px * (1 - ZONE['min_tp'])])
            out.append(dict(coin=coin, side='short', px=px, stop=lvl * (1 + ZONE['stop']), tp=min(nxt, px * (1 - ZONE['min_tp'])),
                            why=f"broke support {lvl:.6g} (held a day ago)"))
        elif r0 and px >= r0 * (1 - ZONE['rej']) and not green:
            nxt = max([s for s in sup if s < px] or [px * (1 - ZONE['min_tp'])])
            out.append(dict(coin=coin, side='short', px=px, stop=r0 * (1 + ZONE['stop']), tp=min(nxt, px * (1 - ZONE['min_tp'])),
                            why=f"rejected under resistance {r0:.6g}, last hour red"))
    return out


def load_supports():
    for p in ('tracker_data/supports.json', 'data/supports.json'):
        try: return json.load(open(os.path.join(HERE, p))).get('rows', {})
        except Exception: pass
    return {}


def run(state, lend_apy):
    O = state.setdefault('lt_operator', dict(start=int(time.time()) // 3600 * 3600, last_t=None, cash=CAP, parked=0.0, principal=CAP,
                                              farm_attention=dict(val=0.0, cash=0.0, holds=[], skip={}, days={}),
                                              farm_hedged=dict(val=0.0, cash=0.0, holds=[], skip={}, days={}),
                                              zones=[], closed=[], days={}, log=[], last_sweep=None))
    now = int(time.time()) // 3600 * 3600; notes = []
    if O['last_t'] == now: return notes
    if not O.get('fix_1202'):
        O['farm_attention']['skip'] = {}; O['fix_1202'] = True     # BRK.Bx ban from the 12-02 02:00 exit bug
    if not O.get('fix_1203'):                          # 12-03: the hedged farm's day peak (+$169) was a cash sweep counted as gain
        FH_ = O['farm_hedged']; FH_['day_peak'] = {}; O['fix_1203'] = True   # (carry_variants.step v0 fix); unblock its entries
    if not O.get('fix_1202c'):
        O['peak'] = value(O); O['fix_1202c'] = True     # reset the stale 06:00 peak (see the lock below)
        if O.get('derisk_until') == 1796234400: O['derisk_until'] = 0   # the 12:00 pause came from that re-fire bug: lift it
    if not O.get('fix_1202b'):     # 12-02 06:00 profit lock dropped the BRK.Bx-SOL SOL-short margin ($66.15 at 04:00, SOL flat
        O['cash'] += 65.50; O['fix_1202b'] = True; O['days']['2026-12-02'] = O['days'].get('2026-12-02', 0) + 65.50   # 72.4 -> 72.4 by 06:00) less the short's close cost: credit it back
    if not O.get('fix_1206'):     # audit 12-06 13:48: breakdown shorts opened by the max(broke) bug (fixed 04:48) kept stops ~22%
        for z in O['zones']:      # past entry (ETH 1294 -> stop 1583); give them the stop the fixed rule allows (entry + brk+near+stop)
            m_ = re.search(r'broke support ([0-9.e+-]+)', z.get('why', ''))
            if z['side'] == 'short' and m_ and z['entry'] < float(m_.group(1)) * (1 - ZONE['brk'] - ZONE['near']):
                z['stop'] = min(z['stop'], z['entry'] * (1 + ZONE['brk'] + ZONE['near'] + ZONE['stop']))
        O['fix_1206'] = True
    hours = min(6, (now - O['last_t']) // 3600) if O['last_t'] else 0
    v0 = value(O)
    HC, P = CB.candidates(lend_apy); UC = CV.unhedged_candidates(); sol = CV._sol()
    if not P or not UC or not sol:   # cycle 12-19 09:33: Hyperliquid 502 -> P {}: zone trades were marked at their ENTRY price (the SOL
        # short's +$14 vanished for an hour, enough to trip the book's profit lock) and the hedged farm saw no pools. Skip the hour;
        # the next good hour marks and checks stops over the missed hours (candles since last_t).
        notes.append('[operator] pool or hedge prices unavailable (feed down): no change this hour'); return notes
    topics = state.get('last_topics') or []
    sol_c = max((c for c in CV.UC_all() if c['name'] in ('SOL-USDC', 'USDC-SOL')), key=lambda c: c['tvl'], default=None)
    # 1. idle cash and parked profits earn lending
    if hours:
        O['cash'] *= (1 + lend_apy / 8760) ** hours; O['parked'] *= (1 + lend_apy / 8760) ** hours
    # 2. zone trades: mark, stop / target, funding
    for z in list(O['zones']):
        H = since(z['coin'], O['last_t']) if hours else []
        px = P.get(z['coin'], {}).get('px', z['entry']); sgn = 1 if z['side'] == 'long' else -1
        hi = max([c['h'] for c in H] + [px]); lo = min([c['l'] for c in H] + [px])   # current price counts too
        if hours: z['funding'] -= sgn * z['size'] * px * P.get(z['coin'], {}).get('funding_h', 0) * hours
        hit = ((min(z['stop'], px) if sgn > 0 else max(z['stop'], px)) if (lo <= z['stop'] if sgn > 0 else hi >= z['stop']) else
               z['tp'] if (hi >= z['tp'] if sgn > 0 else lo <= z['tp']) else None)
        z['px'] = px
        if hit:
            pnl = sgn * z['size'] * (hit - z['entry']) + z['funding'] - z['size'] * hit * CB.TAKER
            O['cash'] += z['margin'] + pnl; O['zones'].remove(z)
            if pnl > 0: O['cash'] -= pnl; O['parked'] += pnl   # owner 12-02: bank the profit
            O['closed'] = (O['closed'] + [dict(coin=z['coin'], side=z['side'], pnl=round(pnl, 2), t=now, why='target' if hit == z['tp'] else 'stop')])[-100:]
            notes.append(f"[operator] {z['side']} {z['coin']} closed at {'target' if hit == z['tp'] else 'stop'} {hit:.6g}: ${pnl:+.2f}")
    # 3. new zone setups (10% of the book each, at most 3 open)
    held = {z['coin'] for z in O['zones']}
    sol24 = CV.sol_24h()
    # owner 12-06 "Pause the operator zone trades" (11 closed, 3 won, -$50.45): new setups go to a shadow record
    # (O['zone_shadow'], 2x like the live trades) until it shows they win; open trades run to their stop/target
    ZS = O.setdefault('zone_shadow', []); ZSC = O.setdefault('zone_shadow_closed', [])
    for z in list(ZS) if hours else []:
        H = since(z['coin'], O['last_t']); sgn = 1 if z['side'] == 'long' else -1
        if not H: continue
        hi = max(c['h'] for c in H); lo = min(c['l'] for c in H)
        hit = z['stop'] if (lo <= z['stop'] if sgn > 0 else hi >= z['stop']) else z['tp'] if (hi >= z['tp'] if sgn > 0 else lo <= z['tp']) else None
        if hit is None and now - z['t'] > 7 * 86400: hit = H[-1]['c']
        if hit is not None:
            ZS.remove(z); ZSC.append(dict(coin=z['coin'], side=z['side'], t=z['t'], t_out=now, pct=round(sgn * (hit / z['entry'] - 1) * ZONE['lev'], 4),
                                          why='stop' if hit == z['stop'] else 'target' if hit == z['tp'] else 'timeout'))
    del ZSC[:-200]
    if ZONE.get('paused'): held = held | {z['coin'] for z in ZS}
    for s in ([] if O.get('derisk_until', 0) > now else zone_setups(P, load_supports(), held)):
        if len(O['zones']) >= ZONE['max_open']: break
        if s['side'] == 'long' and s['coin'] != 'SOL' and sol24 is not None and sol24 <= 0:   # owner 12-05: "only long when sol is
            notes.append(f"[operator] skipped long {s['coin']} ({s['why']}): SOL {sol24:+.1%} in 24h")   # positive" (12-04 ETH long -$18.63);
            continue                                   # SOL's own trades unchanged (owner 12-04: don't change SOL)
        if s['side'] == 'short' and s['coin'] != 'SOL' and sol24 is not None and sol24 >= 0:   # owner 12-06 approved: shorts only
            notes.append(f"[operator] skipped short {s['coin']} ({s['why']}): SOL {sol24:+.1%} in 24h")   # when SOL is falling (12-05:
            continue                                   # ETH/JUP shorts lost while SOL rose)
        if ZONE.get('paused'):
            ZS.append(dict(coin=s['coin'], side=s['side'], entry=s['px'], stop=s['stop'], tp=s['tp'], t=now, why=s['why']))
            notes.append(f"[operator] zone trades paused (owner 12-06): shadow {s['side']} {s['coin']} at {s['px']:.6g} ({s['why']})"); continue
        margin = ZONE['frac'] * value(O)
        if O['cash'] < margin: free_cash(O, margin - O['cash'], now, notes)
        if O['cash'] < margin * 0.5: break
        margin = min(margin, O['cash']) / (1 + ZONE['lev'] * CB.TAKER); size = margin * ZONE['lev'] / s['px']
        O['cash'] -= margin + size * s['px'] * CB.TAKER
        O['zones'].append(dict(coin=s['coin'], side=s['side'], entry=s['px'], px=s['px'], size=size, margin=margin, stop=s['stop'], tp=s['tp'],
                               funding=0.0, t=now, why=s['why']))
        notes.append(f"[operator] {s['side']} {s['coin']} at {s['px']:.6g} (2x, ${margin:.0f} margin): {s['why']}; stop {s['stop']:.6g}")
    # 3c. trend rotation: lead story vehicle, rotation shorts
    lead_pool = trend_step(O, topics, UC, P, now, hours, notes)
    # 4. farms: attention first (unhedged, only pools with a story or rising trading), then hedged
    hot = lambda c: CV.topic_score(topics, tok(c['name'])) > 0 or c['f4'] > 1.5 * c['f24'] or c.get('f1', 0) > 1.5 * c['f24']   # story, or a trading spike
    att = [c for c in UC if hot(c)]
    derisk = O.get('derisk_until', 0) > now
    FA0 = O['farm_attention']
    B5 = fast_att()
    if B5 and not O.get('fast_att'):      # hand the attention farm over to the 5-minute book (owner 12-02): once, its capital
        for h in list(FA0['holds']):
            out = (h['lp'] + h.get('margin', 0)) * (1 - CB.POOL_COST - (2 * CB.TAKER if h.get('ssol') else 0))
            FA0['holds'].remove(h); FA0['cash'] += out; CV.record(FA0, 'operator attention', h, out, 'handed to the 5-minute farm', now)
        O['cash'] += FA0['cash']; FA0['cash'] = 0.0
        if O['cash'] < B5['capital']: free_cash(O, B5['capital'] - O['cash'], now, notes)
        short = max(0.0, B5['capital'] - O['cash'])          # anything we could not free (trend margin) is owed from cash later
        O['cash'] -= B5['capital'] - short; O['fast_att'] = B5['capital']; O['fast_att_owed'] = round(short, 2)
        notes.append(f"[operator] attention farm now runs every 5 min in the live trader with ${B5['capital']:,.2f}" + (f" (${short:.2f} owed)" if short else ''))
    if O.get('fast_att_owed', 0) > 0 and O['cash'] > 0:     # settle what could not be freed at handover
        pay = min(O['cash'], O['fast_att_owed']); O['cash'] -= pay; O['fast_att_owed'] = round(O['fast_att_owed'] - pay, 2)
    for h in list(FA0['holds']):          # a clearly bigger story with a paying pool: rotate the attention farm into it
        cur = next((c for c in UC if c['pool'] == h['pool']), None) or CV.held_cand(h, UC) or {}
        if lead_pool and lead_pool['pool'] != h['pool'] and lead_pool.get('net_now', lead_pool['net']) >= 5 * lend_apy \
                and lead_pool.get('net_now', lead_pool['net']) >= 0.5 * cur.get('net_now', cur.get('net', 0)) \
                and CV.topic_score(topics, tok(h['name'])) * TREND['beat'] < O['lead']['score']:
            hv = h['lp'] + h.get('margin', 0); FA0['holds'].remove(h); out = hv * (1 - CB.POOL_COST - (2 * CB.TAKER if h.get('ssol') else 0))
            FA0['cash'] += out; FA0['skip'][h['pool']] = now + 6 * 3600; CV.record(FA0, 'operator attention', h, out, f"rotated to '{O['lead']['topic']}'", now)
            notes.append(f"[operator] rotated the attention farm out of {h['name']} into the bigger story '{O['lead']['topic']}' ({lead_pool['name']})")
            perp = next((k for k in P if CV.topic_score([dict(topic=' '.join(CV.words_for(tok(h['name']))), score=1)], k) > 0
                         and (k.startswith('xyz:') or k in CB.universe())), None)
            O.setdefault('watch_out', {})[tok(h['name'])] = dict(t=now, px=P[perp]['px'] if perp else 0, coin=perp,
                                                                 score_peak=h.get('topic_peak', CV.topic_score(topics, tok(h['name']))))
    # when the farm is empty (or just rotated) and the lead story's pool pays, enter that pool rather than the top fee pool
    prefer = (lead_pool['pool'] if lead_pool and not FA0['holds'] and FA0['skip'].get(lead_pool['pool'], 0) < now
              and lead_pool.get('net_now', lead_pool['net']) >= 3 * lend_apy else None)
    entry_ok = (lambda c: c['pool'] == prefer) if prefer else hot
    FA, FH = O['farm_attention'], O['farm_hedged']
    best_net = max([c['net'] for c in HC[:1]] + [0])
    top = max(att, key=lambda c: c.get('net_now', c['net']), default=None)
    if top and not derisk and not O.get('fast_att') and FA['skip'].get(top['pool'], 0) < now and top.get('net_now', top['net']) >= 3 * lend_apy:
        # a pool paying 10x the hedged farm's best (a news spike: BRK.Bx 23:00 paid ~$18/h on $1,000) gets 70% of the book
        share = 0.7 if top.get('net_now', top['net']) >= 10 * max(best_net, lend_apy) else 0.5
        want = share * value(O) - sleeve_val(FA)
        if 20 < want and O['cash'] < want: free_cash(O, want - O['cash'], now, notes)
        mv = min(want, O['cash'])
        if mv > 50: O['cash'] -= mv; FA['cash'] += mv
    if O['cash'] > 50 and best_net >= 3 * lend_apy:
        FH['cash'] += O['cash']; O['cash'] = 0.0
    # entries need attention; a held pool is judged on the full list, so a one-hour dip in the topic list doesn't force an exit
    # (12-02 02:00: BRK.Bx-SOL, ~1,970% APR with Buffett the top topic, was dropped and banned 24h)
    if not O.get('fast_att'):            # after the handover the 5-minute book is the attention farm
        CV.step('operator attention', dict(**ATT_V, entry_ok=entry_ok, block=derisk), FA, now, hours, lend_apy, HC, UC, P, sol, notes, topics, sol_c)
    # audit 12-10 13:48: 13 switches, new pools +$0.89 fees vs $2.16 moving costs; the carry book's 12-05 churn guard (repay in 2 days,
    # same leader two hourly checks running) applies here too
    CV.step('operator hedged', dict(hedged=True, n=2, switch=0.3, stop=0.01, bank=True, pay_h=48, confirm=True), FH, now, hours, lend_apy, HC, UC, P, sol, notes, topics, sol_c)
    if FH.get('banked', 0) > 0: O['parked'] += FH['banked']; FH['banked'] = 0.0     # the hedged farm's banked gains join parked profit
    # 4b. profit lock (checked after the farms are marked) (owner 12-02: "we should never lose that $4"): once the book is up $2+, half of its best profit is
    # locked; if the value falls to the lock, the risky parts (unhedged attention farm, zone trades) close and pause 6h.
    O.setdefault('peak', value(O))                    # rule starts from the value when it was added
    gain = O['peak'] - O['principal'] - O['parked']
    lock = O['principal'] + O['parked'] + LOCK * gain if gain >= 2 else None
    if lock and value(O) < lock and not derisk:
        for z in list(O['zones']):
            sgn = 1 if z['side'] == 'long' else -1
            pnl = sgn * z['size'] * (z['px'] - z['entry']) + z['funding'] - z['size'] * z['px'] * CB.TAKER
            O['cash'] += z['margin'] + pnl; O['zones'].remove(z)
            O['closed'] = (O['closed'] + [dict(coin=z['coin'], side=z['side'], pnl=round(pnl, 2), t=now, why='profit lock')])[-100:]
        for h in list(O['farm_attention']['holds']):
            # LP plus the SOL-short margin, less exit costs (audit 12-02 07:48: the margin, ~$66, was dropped here)
            O['farm_attention']['holds'].remove(h)
            out = (h['lp'] + h.get('margin', 0)) * (1 - CB.POOL_COST - (2 * CB.TAKER if h.get('ssol') else 0))
            O['cash'] += out; CV.record(O['farm_attention'], 'operator attention', h, out, 'profit lock', now)
        O['cash'] += O['farm_attention']['cash']; O['farm_attention']['cash'] = 0.0
        O['derisk_until'] = now + 6 * 3600
        O['peak'] = value(O)       # the lock has done its job: measure the next lock from here (audit 12-02 12:33: an unchanged
                                   # peak re-fired the lock every time the pause ended, closing zone trades opened that same run)
        notes.append(f"[operator] profit lock: value ${value(O):,.2f} fell under ${lock:,.2f} (half of the best ${gain:.2f} gain); "
                     "closed the unhedged farm and zone trades, risky parts paused 6h")
    O['peak'] = max(O['peak'], value(O))
    for F in (FA, FH):                                   # a farm with nothing to hold returns its cash to the book
        if not F['holds'] and F['cash'] > 0: O['cash'] += F['cash']; F['cash'] = 0.0
    # 5. daily: sweep profits above principal into parked; redeploy parked when the best pool pays 5x lending
    if now - (O['last_sweep'] or O['start']) >= 86400:
        excess = value(O) - O['parked'] - O['principal']
        if excess > 1 and O['cash'] >= excess:
            O['cash'] -= excess; O['parked'] += excess; notes.append(f"[operator] parked ${excess:.2f} of profit in USDC lending")
        O['last_sweep'] = now
    if REDEPLOY_PARKED and O['parked'] > 20 and best_net >= 5 * lend_apy:   # off since 12-02 (owner: profits are put away, not re-risked)
        FH['cash'] += O['parked']; O['principal'] += O['parked']
        notes.append(f"[operator] redeployed ${O['parked']:.2f} of parked profit: best pool pays {best_net:.0%} APR"); O['parked'] = 0.0
    O['last_t'] = now
    day = time.strftime('%Y-%m-%d', time.gmtime(now - 3600))
    O['days'][day] = round(O['days'].get(day, 0) + value(O) - v0, 4)
    O['log'] = (O['log'] + [dict(t=now, val=round(value(O), 2), zones=len(O['zones']), att=[h['name'] for h in FA['holds']],
                                 hedged=[h['name'] for h in FH['holds']], parked=round(O['parked'], 2))])[-24 * 60:]
    return notes


def lead_story(topics, UC, P):
    """Most popular corroborated, non-negative story that maps to a legitimate asset: (topic, score, pool or None, perp or None)."""
    for t in sorted(topics or [], key=lambda t: -(t.get('score') or 0)):
        if (t.get('score') or 0) < TREND['min_score']: continue     # tone doesn't matter for pool fees; perp longs check it
        one = [dict(topic=t['topic'], score=t['score'])]
        pool = next((c for c in UC if CV.topic_score(one, tok(c['name'])) > 0), None)
        perp = next((k for k in P if (k.startswith('xyz:') or k in CB.universe()) and CV.topic_score(one, k) > 0), None)
        if pool or perp: return t['topic'], t['score'], pool, perp, bool(t.get('negative'))
    return None


def close_pos(O, z, px, now, why, notes):
    sgn = 1 if z['side'] == 'long' else -1
    pnl = sgn * z['size'] * (px - z['entry']) + z['funding'] - z['size'] * px * CB.TAKER
    O['cash'] += z['margin'] + pnl
    if pnl > 0: O['cash'] -= pnl; O['parked'] += pnl   # owner 12-02: profits are put away (lending), never re-risked
    O['closed'] = (O['closed'] + [dict(coin=z['coin'], side=z['side'], kind=z.get('kind', 'zone'), pnl=round(pnl, 2), t=now, why=why)])[-100:]
    notes.append(f"[operator] {z.get('kind', 'zone')} {z['side']} {z['coin']} closed ({why}) at {px:.6g}: ${pnl:+.2f}")
    return pnl


def open_pos(O, coin, side, px, frac, stop, tp, now, kind, why, notes, **extra):
    margin = frac * value(O)
    if O['cash'] < margin: free_cash(O, margin - O['cash'], now, notes)
    margin = min(margin, O['cash']) / (1 + TREND['lev'] * CB.TAKER)
    if margin < 20: return
    size = margin * TREND['lev'] / px; O['cash'] -= margin + size * px * CB.TAKER
    O.setdefault('trend', []).append(dict(coin=coin, side=side, entry=px, px=px, size=size, margin=margin, stop=stop, tp=tp,
                                          funding=0.0, t=now, kind=kind, why=why, peak=0.0, **extra))
    notes.append(f"[operator] {kind} {side} {coin} at {px:.6g} ({TREND['lev']:.0f}x, ${margin:.0f} margin): {why}; stop {stop:.6g}, target {tp:.6g}")


def trend_step(O, topics, UC, P, now, hours, notes):
    """Mark/exit trend and rotation-short positions, open new ones. Returns the lead story's pool (for the attention farm)."""
    T = O.setdefault('trend', []); W = O.setdefault('watch_out', {})
    for z in list(T):
        m = P.get(z['coin'])
        if not m: continue
        px = m['px']; sgn = 1 if z['side'] == 'long' else -1
        H = since(z['coin'], O['last_t']) if hours else []
        hi = max([c['h'] for c in H] + [px]); lo = min([c['l'] for c in H] + [px])
        if hours: z['funding'] -= sgn * z['size'] * px * m['funding_h'] * hours
        z['px'] = px; ret = sgn * (px / z['entry'] - 1); z['peak'] = max(z['peak'], ret)
        if z['side'] == 'long' and z['peak'] >= TREND['trail_at']: z['stop'] = max(z['stop'], z['entry'])   # free ride after +6%
        sc = CV.topic_score(topics, z['coin']); z['score_peak'] = max(z.get('score_peak', 0), sc)
        why = (('stop', min(z['stop'], px) if sgn > 0 else max(z['stop'], px)) if (lo <= z['stop'] if sgn > 0 else hi >= z['stop']) else
               ('target', z['tp']) if (hi >= z['tp'] if sgn > 0 else lo <= z['tp']) else
               (f"{(now - z['t']) / 3600:.0f}h limit", px) if now - z['t'] >= (TREND['max_h'] if z['kind'] == 'trend' else TREND['short_h']) * 3600 else
               ('story faded', px) if z['kind'] == 'trend' and sc < 0.5 * z['score_peak'] else None)
        if why:
            close_pos(O, z, why[1], now, why[0], notes); T.remove(z)
            if z['kind'] == 'trend': W[z['coin']] = dict(t=now, px=px, score_peak=z['score_peak'], coin=z['coin'])
    # rotation shorts: an asset we left, now under our stop level with its story fading
    for k, w in list(W.items()):
        if now - w['t'] > TREND['watch_h'] * 3600: del W[k]; continue
        perp = w.get('coin') if w.get('coin') in P else None
        if not perp or any(z['coin'] == perp for z in T): continue
        px = P[perp]['px']; sc = CV.topic_score(topics, perp)
        s24 = CV.sol_24h()                             # owner 12-06: shorts only while SOL is falling
        if not TREND.get('paused') and px < w['px'] * (1 - TREND['short_drop']) and sc < 0.5 * w.get('score_peak', 0) and (perp == 'SOL' or s24 is None or s24 < 0):
            open_pos(O, perp, 'short', px, TREND['short_frac'], px * (1 + TREND['short_stop']), px * (1 - TREND['short_tp']), now, 'rotation',
                     f"rotated out of {k}; price {px / w['px'] - 1:+.1%} since and story score {sc:.0f} vs peak {w.get('score_peak', 0):.0f}", notes)
            del W[k]
    # lead story: pool -> attention farm (returned); no pool but a perp -> trend long
    L = lead_story(topics, UC, P)
    O['lead'] = dict(topic=L[0], score=L[1], pool=L[2]['name'] if L[2] else None, perp=L[3], negative=L[4]) if L else None
    farm_pools = {h['pool'] for h in O['farm_attention']['holds']}
    pool_pays = L and L[2] and L[2]['pool'] in farm_pools        # the farm already earns this story's fees
    if L and L[3] and not L[4] and not pool_pays and not TREND.get('paused') and not any(z['coin'] == L[3] for z in T) and not any(z['kind'] == 'trend' for z in T) \
            and now - W.get(L[3], {}).get('t', 0) > 6 * 3600:
        px = P[L[3]]['px']
        open_pos(O, L[3], 'long', px, TREND['frac'], px * (1 - TREND['stop']), px * (1 + TREND['tp']), now, 'trend',
                 f"lead story '{L[0]}' (score {L[1]:.0f}): perp long", notes, score_peak=L[1])
    elif L and any(z['kind'] == 'trend' and z['coin'] != L[3] for z in T) and L[3]:
        for z in [z for z in T if z['kind'] == 'trend' and z['coin'] != L[3]]:      # a bigger story overtook ours: rotate
            if CV.topic_score(topics, z['coin']) * TREND['beat'] < L[1]:
                close_pos(O, z, z['px'], now, f"rotated to '{L[0]}'", notes); T.remove(z)
                W[z['coin']] = dict(t=now, px=z['px'], score_peak=z.get('score_peak', 0), coin=z['coin'])
    return L[2] if L else None


def tok(name):
    a, b = name.split('-', 1) if '-' in name else (name, '')
    return b if a in CB.QUOTES else a


def free_cash(O, need, now, notes):
    """Take cash for a zone trade from the hedged farm (its cash first, then its weakest holding)."""
    FH = O['farm_hedged']
    take = min(need, FH['cash']); FH['cash'] -= take; O['cash'] += take; need -= take
    while need > 0.5 and FH['holds']:                  # trim holdings by just what's needed (not a full exit + re-entry)
        h = FH['holds'][-1]; hv = h['lp'] + h.get('margin', 0); cost = CB.POOL_COST + 2 * CB.TAKER
        if hv <= 5: FH['cash'] += max(hv, 0); FH['holds'].pop(); continue
        k = min(1.0, need / (hv * (1 - cost)))
        for f in ('lp', 'margin', 'entry', 'sx', 'sq'):
            if f in h: h[f] *= 1 - k
        O['cash'] += hv * k * (1 - cost); notes.append(f"[operator] took ${hv * k:.0f} from {h['name']}")
        need -= hv * k * (1 - cost)
        if k >= 0.99 or h['lp'] + h.get('margin', 0) < 5:
            FH['cash'] += h['lp'] + h.get('margin', 0); FH['holds'].pop()


OPF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live', 'op_attention.json')


def fast_att():
    """The operator's attention farm run every 5 min by live_paper (fast_farm.run_operator; owner 12-02)."""
    try: return json.load(open(OPF))
    except Exception: return None


def sleeve_val(F):
    return F['cash'] + sum(h['lp'] + h.get('margin', 0) for h in F['holds'])


def value(O):
    z = sum(z['margin'] + (1 if z['side'] == 'long' else -1) * z['size'] * (z['px'] - z['entry']) + z['funding'] for z in O['zones'])
    z += sum(t['margin'] + (1 if t['side'] == 'long' else -1) * t['size'] * (t['px'] - t['entry']) + t['funding'] for t in O.get('trend', []))
    fa = ((fast_att() or {}).get('val', O['fast_att']) - O.get('fast_att_owed', 0)) if O.get('fast_att') else 0   # the 5-min attention farm, once handed over
    return O['cash'] + O['parked'] + z + sleeve_val(O['farm_attention']) + sleeve_val(O['farm_hedged']) + fa


def lines(state):
    O = state.get('lt_operator')
    if not O: return ['Not started yet.']
    v = value(O); days = ((O['last_t'] or O['start']) - O['start']) / 86400
    L = [f"**${v:,.2f}** from ${CAP:,.0f} ({v - CAP:+.2f}{', %+.2f/day' % ((v - CAP) / days) if days >= 1 else ''}; target +$1/day, stretch +$50/day). "
         f"Parked profit ${O['parked']:,.2f}; idle cash ${O['cash']:,.2f}.", '']
    FA, FH = O['farm_attention'], O['farm_hedged']
    B5 = fast_att() if O.get('fast_att') else None
    if B5:
        L.append(f"- Attention farm (every 5 min in the live trader): ${B5['val']:,.2f} from ${B5['capital']:,.2f} ({B5['val'] - B5['capital']:+.2f}) in "
                 + (', '.join(f"{h['name']}{' + SOL short' if h.get('ssol') else ''} ({((h['lp'] + h.get('margin', 0)) / h['entry'] - 1) * 100:+.1f}%)"
                              for h in B5['holds']) or 'lending') + (f"; ${O['fast_att_owed']:.2f} still owed to it" if O.get('fast_att_owed') else ''))
    else: L.append(f"- Fee farm (attention, unhedged): ${sleeve_val(FA):,.2f} in " + (', '.join(
        f"{h['name']}{' + SOL short' if h.get('ssol') else ''} ({((h['lp'] + h.get('margin', 0)) / h['entry'] - 1) * 100:+.1f}%, story score {CV.topic_score(state.get('last_topics'), tok(h['name'])):.0f})" for h in FA['holds']) or 'nothing'))
    L.append(f"- Fee farm (hedged): ${sleeve_val(FH):,.2f} in " + (', '.join(
        f"{h['name']} ({((h['lp'] + h.get('margin', 0)) / max(h['entry'], 1e-9) - 1) * 100:+.1f}%)" for h in FH['holds']) or 'nothing'))
    L.append(f"- Zone trades: " + ('; '.join(
        f"{z['side']} {z['coin']} {z['entry']:.6g} -> {z['px']:.6g} (stop {z['stop']:.6g}, target {z['tp']:.6g}): {z['why']}" for z in O['zones']) or 'none open'))
    ld = O.get('lead')
    L.append(f"- Lead story: " + (f"'{ld['topic']}' (score {ld['score']:.0f}) -> " + (f"pool {ld['pool']}" if ld['pool'] else f"perp {ld['perp']}") if ld else 'none mapped to a legitimate asset'))
    if TREND.get('paused'): L.append("- Trend longs and rotation shorts PAUSED (owner 12-08); open ones run to their stop/target")
    L.append(f"- Trend / rotation positions: " + ('; '.join(
        f"{t['kind']} {t['side']} {t['coin']} {t['entry']:.6g} -> {t['px']:.6g} (stop {t['stop']:.6g}, target {t['tp']:.6g})" for t in O.get('trend', [])) or 'none')
             + (f"; watching for rotation shorts: {', '.join(O['watch_out'])}" if O.get('watch_out') else ''))
    cl = O.get('closed') or []
    if cl: L.append(f"- Closed zone trades: {len(cl)}, won {sum(c['pnl'] > 0 for c in cl)}, total ${sum(c['pnl'] for c in cl):+.2f}")
    if ZONE.get('paused'):
        zs = O.get('zone_shadow_closed') or []
        L.append(f"- Zone trades PAUSED (owner 12-06); shadow: {len(O.get('zone_shadow') or [])} open, {len(zs)} closed, "
                 f"won {sum(z['pct'] > 0 for z in zs)}, avg {(sum(z['pct'] for z in zs) / len(zs) if zs else 0):+.1%} of margin")
    if O['days']: L += ['', '| Day | P&L | $1 met |', '|---|---|---|'] + [f"| {d} | ${x:+.2f} | {'yes' if x >= 1 else 'no'} |" for d, x in sorted(O['days'].items())[-7:]]
    return L
