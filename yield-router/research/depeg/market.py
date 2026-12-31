import json,subprocess,time,datetime as D
ID=dict(USDC='usd-coin',USDT='tether',USDP='paxos-standard',TUSD='true-usd',FDUSD='first-digital-usd',USD1='usd1-wlfi',USDE='ethena-usde',BUSD='binance-usd')
EV=[('USDT','2018-10-11 00:50',28),('USDT','2018-11-12 19:15',27),('USDT','2019-04-25 22:10',17),('USDT','2019-06-26 21:25',3),('USDT','2022-05-12 06:25',2),('USDC','2023-03-10 18:00',6),('USDP','2023-03-11 14:05',4),('TUSD','2024-01-15 23:10',31),('TUSD','2024-02-15 06:00',15),('FDUSD','2025-04-02 15:35',3),('TUSD','2025-06-13 04:15',1),('USDE','2025-10-10 21:25',1),('USDP','2026-08-19 15:35',1),('USD1','2026-11-28 06:50',1)]
for n,t,days in EV:
    s=int(D.datetime.strptime(t+' +0000','%Y-%m-%d %H:%M %z').timestamp())-7200; P=[]
    for k in range(0,max(1,-(-days*24//400))):
        u=f'https://coins.llama.fi/chart/coingecko:{ID[n]}?start={s+k*400*3600}&span={min(400,days*24+6)}&period=1h'
        try: P+=json.loads(subprocess.run(['curl','-s','-m','25',u],capture_output=True,text=True).stdout)['coins'][f'coingecko:{ID[n]}']['prices']
        except Exception as e: print(n,t,'err',type(e).__name__)
        time.sleep(1)
    if not P: print(n,t,'no prices'); continue
    p=[(x['timestamp'],x['price']) for x in P]; lo=min(p,key=lambda x:x[1]); b=next((x for x in p if x[1]<.985),None); f=lambda s:D.datetime.fromtimestamp(s,D.timezone.utc).strftime('%m-%d %H:%M')
    if b:
        i=p.index(b); nx=p[i+1] if i+1<len(p) else b; up=next((x for x in p[i+1:] if x[1]>=.997),p[-1]); r=(up[1]/nx[1]*.998-1)*500
        print(f'{n:5s} {t} points {len(p)} lowest {lo[1]:.4f} at {f(lo[0])} | first under .985 {f(b[0])} {b[1]:.4f}, bought an hour later {nx[1]:.4f}, sold {up[1]:.4f} after {(up[0]-nx[0])/3600:.0f} h = ${r:+.2f}')
    else: print(f'{n:5s} {t} points {len(p)} lowest {lo[1]:.4f} at {f(lo[0])} | NEVER under .985 market-wide')
