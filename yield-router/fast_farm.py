"""Fast attention farm (owner 12-02: aim for $50/day on the long-term side by tracking news efficiently).

The hourly operator (GitHub Action) enters a news spike an hour or more late, and spikes are short: BRK.Bx-SOL on the
Buffett story did ~$3.6M of trading at 23:00 and ~$0.2M by 03:00 (12-01/02). This paper book ($1,000) runs inside
live_paper.py every 5 minutes with the operator's attention rules (carry_variants.step, operator ATT_V): enter a
legitimate-business pool when its story is in the trend finder's topics or its trading spikes (last hour > 1.5x the 24h
pace), ranked by the current fee pace; SOL-paired pools get a SOL short; 3% bin range re-centred; 8% loss stop; leave
when trading fades. Idle cash earns lending. If it beats the hourly attention farm, the operator moves to this speed.
State: live/fast_farm.json. Paper only.
"""
import json, os, time
import carry_book as CB, carry_variants as CV, longterm_operator as LO

HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, 'live', 'fast_farm.json')
EVERY, CAP, LEND = 300, 1000.0, 0.055


def load():
    try: return json.load(open(F))
    except Exception: return dict(start=int(time.time()), val=CAP, cash=CAP, holds=[], last_t=None, skip={}, days={}, log=[])


def run(topics):
    """topics: [{'topic','score'}] from the live trend finder. Returns event notes."""
    B = load(); now = int(time.time())
    if B['last_t'] and now - B['last_t'] < EVERY: return []
    hours = (now - B['last_t']) / 3600 if B['last_t'] else 0
    hours = min(hours, 6)
    UC = CV.unhedged_candidates(); P = CB.perps(); sol = CV._sol(); notes = []
    if not UC or not P or not sol: return []
    hot = lambda c: CV.topic_score(topics, LO.tok(c['name'])) > 0 or c['f4'] > 1.5 * c['f24'] or c.get('f1', 0) > 1.5 * c['f24']
    CV.step('fast farm', dict(**LO.ATT_V, entry_ok=hot), B, now, hours, LEND, [], UC, P, sol, notes, topics, None)
    B['last_t'] = now
    B['log'] = (B['log'] + [dict(t=now, val=round(B['val'], 2), holds=[h['name'] for h in B['holds']])])[-2000:]
    json.dump(B, open(F, 'w'))
    return notes


def lines():
    B = load(); d = (time.time() - B['start']) / 86400
    out = [f"fast farm ${B['val']:,.2f} ({B['val'] - CAP:+.2f}{', %+.2f/day' % ((B['val'] - CAP) / d) if d >= 1 else ''}) in "
           + (', '.join(h['name'] for h in B['holds']) or 'lending')]
    return out + [f"  {k}: ${v:+.2f}" for k, v in sorted(B['days'].items())[-7:]]
