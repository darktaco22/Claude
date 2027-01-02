"""Question 142: round-trip cost of NIO by size (Jupiter quotes, 3 s apart). python3 quotes.py <out.json>"""
import json, subprocess, sys, time
NIO, USDC = '7SL2VnfYsChvog5oQY9Nmtqu1wceaMiQzWoqoLQpump', 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v'
def q(a, b, n):
    time.sleep(3); r = subprocess.run(['curl', '-s', '-m', '15', f'https://lite-api.jup.ag/swap/v1/quote?inputMint={a}&outputMint={b}&amount={int(n)}&slippageBps=300'], capture_output=True, text=True)
    try: return int(json.loads(r.stdout)['outAmount'])
    except Exception: return None
O = []
for r in range(3):
    for s in (25, 50, 95, 150, 200, 250):
        x = q(USDC, NIO, s * 1e6); y = q(NIO, USDC, x) if x else None
        if y: O.append([s, 1 - y / 1e6 / s]); print(r, s, f'{100 * O[-1][1]:.2f}%', flush=True)
    time.sleep(20)
json.dump(O, open(sys.argv[1], 'w'))
