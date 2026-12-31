"""/root/qtts/bin/python voices.py refs [WHO,..] : one invented voice for everybody new -> /root/rej/ref/<WHO>_<k>.wav (the memes, Cook, Ternus, Toly and the bro have theirs from rejected/refs.py).
/root/qtts/bin/python voices.py say TAKES [ids] : every line of the episode in its character's own voice -> /root/bray/vq/<id>_<take>.wav (skips what exists). Exit 3 = out of time, run again.
python3 voices.py sundar : Sundar, the voice the user picked (rejected/sundar.py). Since 2026-12-31 that is only the pronunciation guide: /root/qtts/bin/python respeak.py 5,6,7 lets the cloning
model say every line again after hearing it (natural melody, same accent), sundar_pick.py takes the best -> <id>_2.wav.   python3 voices.py diane"""
import json
import os
import sys
import time
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'rejected')]
import soundfile as sf
from lines import EVERY as L
T = ' Ordinary untrained speaking voice, not a voice actor, not theatrical, not dramatic. Flat, dry, quick everyday American speech, like an improvised comedy podcast.'
WHO = dict(
    NURSE='Woman in her forties, hospital receptionist, tired, dry, professional, low pitched.' + T,
    BRAYMAN='Man, twenty seven years old, relaxed, friendly, dry, normal guy with an office job, medium pitched voice, a little tired, the only sane person in the room.' + T,
    TURTLE='Man in his thirties, soft spoken, polite, gentle store employee, calm, almost whispering, very sincere.' + T,
    DAD='Man in his forties, big suburban father, deep, loud, blunt, Midwestern.' + T,
    MOM='Woman in her late thirties, suburban mother, sweet on the surface, nasal, Midwestern.' + T,
    OLDA='Ninety year old great-grandmother in an animated comedy: high, nasal, croaky, crackling voice that wobbles strongly on every long vowel, sing-song melody swooping up and down, proper and a little offended, loud and very clear, bright, no bass.',
    OLDB='Ancient little old lady, comedy character voice: thin, reedy, high-pitched and shaky, with a strong quaver, exaggerated sing-song intonation, crisp old-fashioned diction, speaking up loudly because she is hard of hearing, bright nasal tone.',
    GRANDMA='Very old woman, eighty eight years old, thin, weak, creaky, slow voice, complaining quietly.',
    GRANNY='Extremely old woman, ninety four years old, frail and sick in bed. Her voice shakes and trembles, thin, hoarse, raspy, breathy, cracking, toothless, very slow, short of breath, a long tired sigh between words. A real old great-grandmother recorded in a nursing home.',
    NANA='Ninety year old grandmother, low, gravelly, croaky, wavering old voice, worn out by age, slow, weak, sweet, out of breath, trembling with every word.',
    DOCTOR='Man in his fifties, calm, reasonable, slightly annoyed physician, medium low voice.' + T,
    LADY='Woman in her late thirties, calm, slightly annoyed, dry, medium low voice, like someone who has been waiting in line for an hour.' + T,
    GUEST='Man in his forties, calm, disappointed, slightly annoyed, medium low voice, like someone returning a toaster.' + T,
    MAN='Man in his thirties, over excited fan, high strung, emotional, about to cry.' + T,
    WOMAN='Woman in her thirties shouting an excited question from a crowd, loud, nasal.' + T,
    GUY='Twenty five year old office guy, loud, happy, a bit stupid.' + T,
    JOHN='Man in his late forties, middle manager, friendly, eager to please, a little nervous, talks fast, light tenor voice, sounds like a dad trying to be cool at work on his first day as the boss.' + T)
REF = dict(
    NURSE="Okay, take a seat. No, the other seat. That one's wet. Somebody will call your name, or something close to your name, in about four hours.",
    BRAYMAN="Yeah, no, I got off work at like six, and then I just sat in the car for a while. It was nice, actually. Nobody talked to me. I had a burrito.",
    TURTLE="Hi there, welcome in. I'm just gonna slide past you real quick. You're fine, you're totally fine. Is this your chair? Okay. I'm gonna go ahead and take that.",
    DAD="I'm not mad. I'm just asking who parked a boat in my driveway. I don't own a boat. You think I'm gonna mow around it? Get it out of here.",
    MOM="Honey, we talked about this. We don't lick the neighbor's car. I don't care what your brother said. Go inside and wash your tongue.",
    OLDA="Oh, hello dear! Speak up, I can't hear you! I am ninety years old, you know. I came here for my hip on Tuesday, and nobody has brought me my pudding!",
    OLDB="Oh, hello dear! Speak up, I can't hear you! I am ninety years old, you know. I came here for my hip on Tuesday, and nobody has brought me my pudding!",
    GRANDMA="Nobody ever calls. I sit here all day by the window. I had a sandwich on Tuesday. It was dry. I told them it was dry.",
    GRANNY="Oh, dear. Is that you, honey? I can't see so good anymore. My hip, it hurts. When I was a girl, we had a horse. He was a good horse.",
    NANA="Oh, dear. Is that you, honey? I can't see so good anymore. My hip, it hurts. When I was a girl, we had a horse. He was a good horse.",
    DOCTOR="So we looked at the pictures, and it's not great, but it's not terrible. I would stop eating the batteries. Otherwise, you're in pretty good shape.",
    LADY="Yeah, hi. So I've been standing here since about nine, and nobody has told us anything. I took the day off for this. I paid for parking.",
    GUEST="Yeah, so I bought this last week, and it doesn't do anything. I have the receipt. I drove forty minutes to get here, so, you know.",
    MAN="Oh my God, I waited nine days in the rain for this. I sold my car. I lost my job. It's so worth it. Look at it. It's beautiful.",
    WOMAN="Excuse me! Hello! Over here! Does it come in white? My sister got the white one, and she won't shut up about it!",
    GUY="Dude, I love this place. There's free cereal. There's a guy who just does pancakes. I haven't been home since March. This is awesome!")
REF['JOHN'] = "Okay, so, hi, sorry, I'm still kind of finding where everything is. I had the badge upside down all morning, and nobody told me. But no, it's great. I got a parking spot. It's got my name on it and everything."
REF['ELDER'] = REF['GRANNY']                                   # GRANNY_0 made older by old.py: python3 old.py ref/GRANNY_0.wav ref/ELDER_0.wav 1.2
AS = dict(WOMAN='LADY', MAN='GUEST', GRANDMA='OLDA', TERNUS='JOHN', BONKTV='BONK', NURSETEL='NURSE', BRO='KYLE', BRAYDEN='BRAYMAN')
K = dict(APU=1, BONK=1, BRAYMAN=1, TURTLE=2)                                          # which reference take won
K.update({a: int(b) for a, b in (q.split('=') for q in os.environ.get('CASTX', '').split(',') if q)})
SKIP = ('SUNDAR', 'DIANE')
if __name__ == '__main__':
    os.makedirs('/root/bray/vq', exist_ok=True)
    if sys.argv[1] in ('refs', 'say'):
        import torch
        from qwen_tts import Qwen3TTSModel
        torch.set_num_threads(int(os.environ.get("THR", 2)))
    if sys.argv[1] == 'refs':
        m = Qwen3TTSModel.from_pretrained('/root/qtts/vd', device_map='cpu', dtype=torch.bfloat16)
        ids = sys.argv[2].split(',') if len(sys.argv) > 2 else list(REF)
        for k in range(int(os.environ.get('N', 2))):
            for q in range(0, len(ids), 3):
                b = [i for i in ids[q:q + 3] if not os.path.exists(f'/root/rej/ref/{i}_{k}.wav')]
                if b:
                    t = time.time()
                    torch.manual_seed(140 + k * 7 + q)
                    w, sr = m.generate_voice_design(text=[REF[i] for i in b], language=['English'] * len(b), instruct=[WHO[i] for i in b], max_new_tokens=190, do_sample=True, temperature=.8, top_p=1.0, repetition_penalty=1.05)
                    for i, x in zip(b, w):
                        sf.write(f'/root/rej/ref/{i}_{k}.wav', x, sr)
                    print(k, b, [round(len(x) / sr, 1) for x in w], round(time.time() - t), 's', flush=True)
    if sys.argv[1] == 'say':
        import refs
        R = {**refs.REF, **REF}
        T0 = time.time()
        ids = sys.argv[3].split(',') if len(sys.argv) > 3 else [i for i in L if L[i][0] not in SKIP and i not in json.load(open(os.path.join(H, 'picks.json')))]
        m = Qwen3TTSModel.from_pretrained('/root/qtts/base', device_map='cpu', dtype=torch.bfloat16)
        P = {}

        def voice(w):
            w = AS.get(w, w)
            if w not in P:
                P[w] = m.create_voice_clone_prompt(ref_audio=f'/root/rej/ref/{w}_{K.get(w, 0)}.wav', ref_text=R[w])[0]
            return P[w]
        for k in map(int, sys.argv[2].split(',')):
            todo = sorted((i for i in ids if not os.path.exists(f'/root/bray/vq/{i}_{k}.wav')), key=lambda i: len(L[i][1]))
            for q in range(0, len(todo), 4):
                if time.time() - T0 > 6500:
                    print('RELAUNCH')
                    sys.exit(3)
                b, t = todo[q:q + 4], time.time()
                torch.manual_seed(900 + 13 * k + sum(map(ord, ''.join(b))))
                w, sr = m.generate_voice_clone(text=[L[i][1] for i in b], language=['English'] * len(b), voice_clone_prompt=[voice(L[i][0]) for i in b], max_new_tokens=int(30 + 1.35 * max(len(L[i][1]) for i in b)),
                                               do_sample=True, temperature=(.8, .95, 1.05)[k % 3], top_p=1.0, repetition_penalty=1.05)
                for i, x in zip(b, w):
                    sf.write(f'/root/bray/vq/{i}_{k}.wav', x, sr)
                print(k, b, [round(len(x) / sr, 1) for x in w], round(time.time() - t), 's', round(time.time() - T0), 'total', flush=True)
    if sys.argv[1] in ('sundar', 'diane'):
        import re
        import numpy as np
        from kokoro_onnx import Kokoro
        E = Kokoro('/root/zach_work/kokoro/kokoro-v1.0.onnx', '/root/zach_work/kokoro/voices-v1.0.bin')
    if sys.argv[1] == 'diane':
        for i in [i for i in L if L[i][0] == 'DIANE' and i != 'n02']:
            for k, s in enumerate((1.0, 1.06)):
                x, sr = E.create(L[i][1], voice='af_bella', speed=s, lang='en-us')
                sf.write(f'/root/bray/vq/{i}_{k}.wav', x, sr)
    if sys.argv[1] == 'sundar':
        from kokoro_onnx.tokenizer import Tokenizer
        from sundar import clean, indian
        tk = Tokenizer()
        for k, sp in ((0, 1.04), (1, 1.10)):
            for i in (sys.argv[2].split(',') if len(sys.argv) > 2 else [i for i in L if L[i][0] == 'SUNDAR']):
                out = []
                for q in re.split(r'(?<=[.?!]) ', L[i][1]):
                    p = indian(tk.phonemize(q, 'en-us'))
                    x, sr = E.create(p, voice='hm_omega', speed=sp, is_phonemes=True)
                    on = np.where(np.abs(x) > .015 * np.abs(x).max())[0]
                    x = np.array(x[max(0, on[0] - 240):on[-1] + 700], float)
                    x[:120] *= np.linspace(0, 1, 120)
                    x[-600:] *= np.linspace(1, 0, 600)
                    out += [x, np.zeros(int(.09 * sr))]
                sf.write(f'/root/bray/vq/{i}_{k}.wav', clean(np.concatenate(out[:-1]), sr), sr)
                print(i, k, p if k == 0 else '')
