"""Rerun the funding-gap trade on $1,000 under different fee setups, incl. Lighter (0% fees) as the short leg."""
import sim_spread_regime as S, json, urllib.request, time, collections

LIGHTER_IDS = {'SOL': 2, 'WIF': 5, 'kBONK': 18, 'FARTCOIN': 21, 'JUP': 26}
def lighter_funding(coin):
    out, end = {}, S.NOW
    while end > S.START:
        st = max(S.START, end - 400 * 3600)
        d = S.get(f'https://mainnet.zklighter.elliot.ai/api/v1/fundings?market_id={LIGHTER_IDS[coin]}&resolution=1h&start_timestamp={st}&end_timestamp={end}&count_back=400')
        for x in d.get('fundings', []):
            r = float(x['rate']) / 100 * (1 if x['direction'] == 'long' else -1)   # + = longs pay shorts
            out[int(x['timestamp']) // 3600 * 3600] = r
        end = st
    return out

# (label, short venue, cost per trade per leg avg of both legs, $ per margin transfer)
SETUPS = [
    ('HL + Gate, market orders (taker)', 'HL', (0.045 + 0.05) / 2 / 100, 1.0),
    ('HL + Gate, limit orders (maker)',  'HL', (0.015 + 0.02) / 2 / 100, 1.0),
    ('Lighter + Gate, market orders',    'LT', (0.0 + 0.05) / 2 / 100, 1.0),
    ('Lighter + Gate, limit orders',     'LT', (0.0 + 0.02) / 2 / 100, 1.0),
    ('Lighter + Gate, limit, cheap moves','LT', (0.0 + 0.02) / 2 / 100, 0.25),
]
def main():
  for hc, gc in [('FARTCOIN', 'FARTCOIN_USDT'), ('kBONK', 'BONK_USDT'), ('WIF', 'WIF_USDT'), ('SOL', 'SOL_USDT')]:
      hl, lt, g, cnd = S.hl_funding(hc), lighter_funding(hc), S.gate_funding(gc), S.hl_candles(hc)
      yr = lambda f: sum(f.values()) / max(1, len(f)) * 24 * 365 * 100
      print(f"\n{hc}: avg funding Hyperliquid {yr(hl):+.1f}%/yr, Lighter {yr(lt):+.1f}%/yr ({len(lt)} hrs), Gate {sum(g.values())/max(1,len(g))*3*365*100:+.1f}%/yr")
      print(f"  {'setup':36} " + ' '.join(f'{L}x $/day' for L in (2, 3, 5)))
      for label, venue, fee, tr in SETUPS:
          S.FEE, S.TRANSFER_USD = fee, tr
          short = hl if venue == 'HL' else lt
          cells = []
          for L in (2, 3, 5):
              r = S.simulate((short, g, cnd), L)
              cells.append(f"{r['per_day']:+7.2f}{'*' if r['liqs'] else ' '}")
          print(f"  {label:36} " + '  '.join(cells))
  print("\n* = at least one liquidation. Price path for liquidation checks: Hyperliquid candles.")

if __name__ == '__main__':
    main()
