"""python3 card.py radio.wav OUT.mp4 : the radio play with captions (who speaks, in their colour), for listening before anything is animated"""
import json
import subprocess
import sys

from script import L
C = dict(PEPE='6CC04A', CHILL='D9A066', APU='A6E05A', BONK='F28C28', TERNUS='9FC5FF', COOK='C9C9C9', SUNDAR='FFD35C', KYLE='7FD1C7', TOLY='B388FF', DOG='FF9A3C', TESTER='B0B0B0', CARD='FFFFFF')
NM = dict(CHILL='CHILL GUY', DOG='THIS IS FINE', TERNUS='JOHN TERNUS', COOK='TIM COOK')
ts = lambda t: '%d:%02d:%05.2f' % (t // 3600, t // 60 % 60, t % 60)
bgr = lambda h: f'&H{h[4:]}{h[2:4]}{h[:2]}&'


def video(J, wav, out, A='/root/rej/card.ass'):
    o = ['[Script Info]', 'PlayResX: 1280', 'PlayResY: 720', 'WrapStyle: 0', '[V4+ Styles]', 'Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Italic,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV',
         'Style: L,DejaVu Sans,44,&H00FFFFFF,&H00000000,&H00000000,1,0,1,2,0,5,110,110,0', 'Style: B,DejaVu Sans,30,&H00999999,&H00000000,&H00000000,0,1,1,2,0,5,140,140,0', 'Style: S,DejaVu Sans,28,&H00777777,&H00000000,&H00000000,1,0,1,1,0,8,40,40,40',
         '[Events]', 'Format: Layer,Start,End,Style,Text']
    sc = list(J['scenes'].items())
    for k, (n, a) in enumerate(sc):
        o.append(f"Dialogue: 0,{ts(a)},{ts(sc[k + 1][1] if k + 1 < len(sc) else J['end'])},S,{n[2:]}")
    for i, (a, d) in J['lines'].items():
        w, tx = L[i][0], L[i][1]
        y = 470 if i == 'b12' else 340
        o.append(f"Dialogue: 1,{ts(a)},{ts(a + d + .12)},L,{{\\pos(640,{y})}}{{\\c{bgr(C[w])}\\fs30}}{NM.get(w, w)}\\N{{\\c&HFFFFFF&\\fs44}}{tx}")
    for a, d, tx in J['biz']:
        o.append(f"Dialogue: 1,{ts(a)},{ts(a + d)},B,({tx})")
    open(A, 'w').write('\n'.join(o))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f"color=0x14161f:s=1280x720:r=24:d={J['end']}", '-i', wav, '-vf', 'ass=/root/rej/card.ass', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '224k', '-shortest', '-movflags', '+faststart', out], check=True)


if __name__ == '__main__':
    video(json.load(open('/root/rej/time.json')), sys.argv[1], sys.argv[2])
