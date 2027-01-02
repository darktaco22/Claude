"""Question 142, stricter months: the edge itself is redrawn for every month (we do not know it), single trades instead of runs of 5; also with the weaker edges. python3 -I risk.py"""
import random
R = random.Random(1421); r = [x / 100 for x in (-17, 32, 30, -15, 31, 27, -17, 22, -15, -16, -3, 2, 11, 23, -15, 13, -7, 26, -16, 3, 18, -10, 6, 22, -5, -17, 0, -16, 2, 20, 10, 1, 7, -2, 6, 2, 24)]; m = sum(r) / 37; C = {95: 0, 150: .0024, 200: .0042, 250: .0061}
for name, edge in (('as measured', m), ('second half', .029), ('replay of 12-15 to 12-28', .015), ('no edge', 0.0)):
    for s, c in C.items():
        o = []
        for _ in range(8000): d = R.choices(r, k=37); o.append(s * sum(x - m + edge - c for x in R.choices(d, k=30)))
        o.sort(); print(f'{name:26} ${s}: month of 30 trades average {sum(o) / 8000:+.0f}, 5% worst {o[400]:+.0f}, losing {sum(x < 0 for x in o) / 8000:.0%}')
