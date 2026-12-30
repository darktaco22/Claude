"""The memes' vocal range: every character also gets a yelling, a panicking, an excited and a quiet reference recording, spoken by the same invented voice.
/root/qtts/bin/python mood.py refs [N] [WHO_MOOD,..] : N takes of each -> /root/rej/ref/<WHO>-<MOOD>_<k>.wav (voice from the same description, other mood).
/root/qtts/bin/python mood.py choose : the take that is still the same person (speaker embedding against the calm one) and has the strongest mood -> /root/rej/ref/range.json
/root/qtts/bin/python mood.py say TAKES [ids] : the lines of MOODS -> /root/bray/vq/<id>_<take>.wav. The clone gets the SOUND of the mood recording and the IDENTITY of the calm one.
MOODS also says how loud a line may be against normal talk (dB), and how far the treatment pushes it (voice.py make)."""
import json
import os
import sys
import time
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'rejected')]
from lines import EVERY as L
R0 = '/root/rej/ref/'
WHO = dict(PEPE='Grumpy American guy in his thirties, nasal, hoarse, congested voice.', BONK='Blue collar guy in his forties from New Jersey, gruff, nasal voice.', APU='Grown man doing a dumb, goofy, high pitched kid voice with a slight lisp, nasal.',
           DAD='Big suburban Midwestern father in his forties, deep voice.', MOM='Suburban Midwestern mother in her late thirties, nasal voice.', TERNUS='Corporate manager, man, fifty, polished pleasant voice.', TOLY='Man in his mid forties, deep low chest voice, bearded engineer.',
           MAN='Man in his thirties, high strung super fan.', WOMAN='Woman in her thirties, loud nasal voice.', DOCTOR='Man in his fifties, physician, medium low voice.')
HOW = dict(YELL=' He is absolutely furious and SCREAMING at the top of his lungs, voice cracking and breaking with rage, distorted, out of breath, as loud as a human can possibly yell.',
           PANIC=' He is in total panic, shrieking, voice high and breaking, terrified, talking way too fast, gasping between words.',
           HYPE=' He is wildly excited, shouting with joy, almost laughing, huge rising and falling melody, bursting with energy.',
           LOW=' He is speaking very quietly, almost a whisper, close to the microphone, breathy, choked up and emotional, slow.')
TEXT = dict(YELL="No! No! Shut up! Shut your mouth! Are you kidding me?! Get out! Get out of my house! I hate this! I hate all of you! What is wrong with you people?!",
            PANIC="Oh my God! Oh my God! Oh no, no, no! It's on fire! The whole thing's on fire! Run! Get out of the way! Don't touch it! What do we do?! What do we do?!",
            HYPE="Yes! Yes! Oh my God, we did it! We won! Look at that! Woo! This is the greatest day of my life! I love it! I love everybody here!",
            LOW="Hey. Come here. Don't tell anybody I said this, okay? It's so beautiful. I think I'm gonna cry. I never had anything like that. Not in my whole life.")
WANT = ['PEPE-YELL', 'PEPE-PANIC', 'PEPE-HYPE', 'PEPE-LOW', 'BONK-YELL', 'BONK-HYPE', 'BONK-LOW', 'BONK-PANIC', 'APU-HYPE', 'APU-PANIC', 'APU-LOW', 'DAD-YELL', 'DAD-HYPE', 'MOM-YELL', 'MOM-PANIC', 'TERNUS-HYPE', 'TOLY-YELL', 'MAN-HYPE', 'WOMAN-HYPE', 'DOCTOR-PANIC']
WANT2 = ['TERNUS-LOW', 'GUY-HYPE', 'GRANDMA-HYPE']
WHO.update(GUY='Twenty five year old office guy, loud, happy, a bit stupid.', GRANDMA='Very old woman, eighty eight years old, thin creaky voice.')
# line: (mood recording, dB against normal talk, how hard the treatment pushes it 0-1, what the voice model is told to read if it isn't the plain line). Whoever isn't here talks as before:
# Chill Guy, Cook, the nurse, Brayden, the doctor, Sundar stay flat, that is what the screaming plays against
Y, N_, H_, Q_ = 'YELL', 'PANIC', 'HYPE', 'LOW'
MOODS = dict(w29=(Y, 6, .6, ("NOBODY CUT ANYTHING OFF!!!", "Nobody cut anything OFF!!!", "NOBODY! CUT! ANYTHING OFF!!")),
    a03=(H_, 1, .1), a06=(Q_, -4, 0), a08=(H_, 4, .5), a09=(Q_, -3, 0), n01=(Q_, -1, 0), n03=(N_, 3, .3), a11=(N_, 1, .2), a17=(Y, 4, .5), a18=(Y, 5, .7), a19=(Y, 3, .3), a21=(Y, 8, 1, ("NO, IT'S NOT!!!", "NOOO! IT'S NOT!!", "NO! IT'S NOT! IT'S NOT!!")),
    b09=(Q_, -2, 0), b14=(Q_, -4, 0), b17=(Y, 4, .5), b18=(N_, 2, .2), b19=(Y, 5, .7), b20=(Q_, -4, 0),
    c01=(H_, 3, .3), c05=(H_, 2, .1), c06=(Q_, -2, 0), c07=(H_, 4, .5), c08=(Y, 5, .6), c09=(H_, 4, .5), c10=(H_, 4, .4), c11=(H_, 2, .2), c12=(H_, 4, .4), c21=(Y, 3, .4), c22=(Y, 2, .2), c23=(Y, 6, .8), c27=(Y, 7, .9),
    d02=(Y, 5, .6), d04=(N_, 1, .1),
    e02=(Q_, -3, 0), e07=(H_, 2, .1), e10=(Y, 4, .5), e12=(Q_, -2, 0), e15=(N_, 4, .5), e17=(N_, 3, .4), e18=(H_, 4, .4), e22=(N_, 2, .2), e24=(Y, 6, .8), e27=(Q_, -3, 0), e28=(Y, 4, .5),
    f01=(Q_, -2, 0), f05=(Y, 4, .5), f07=(Y, 7, .9),
    g13=(N_, 4, .4), g15=(Y, 3, .3), g16=(N_, 4, .5), g22=(Y, 7, .9, ("NOBODY LOOK AT HIM!!!", "Nobody look at him!!!", "NOBODY LOOK AT HIM!!")), g23=(Y, 4, .4),
    h02=(N_, 4, .4), h03=(N_, 4, .5), h04=(Y, 5, .6), h08=(Y, 7, .9), h08b=(Y, 5, .7), h08c=(N_, 5, .6), h08d=(N_, 5, .6), h08e=(N_, 4, .5), h09=(Q_, -3, 0), h11=(Q_, -3, 0), h13=(Y, 6, .8), h13b=(Y, 5, .7), h13c=(N_, 5, .6),
    h14=(Q_, -5, 0), h15=(Y, 7, .9), h16=(N_, 4, .5), h18=(H_, 5, .6), h18b=(H_, 4, .5), h18c=(H_, 4, .5), h18d=(N_, 4, .5), h18e=(N_, 3, .4), h19=(H_, 4, .4), h21=(H_, 3, .3),
    i02=(H_, 1, .1))
AS = dict(BONKTV='BONK')
CALM = dict(APU=1, BONK=1)
key = lambda i: f"{AS.get(L[i][0], L[i][0])}-{MOODS[i][0]}"
MIX = float(os.environ.get('MIX', 1))                              # 1 = the calm voice's identity, 0 = the mood recording's own
she = lambda w, s: s.replace(' He is', ' She is').replace(' his ', ' her ') if w in ('MOM', 'WOMAN') else s
if __name__ == '__main__':
    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(int(os.environ.get("THR", 4)))
    if sys.argv[1] == 'refs':
        m = Qwen3TTSModel.from_pretrained('/root/qtts/vd', device_map='cpu', dtype=torch.bfloat16)
        ids = sys.argv[3].split(',') if len(sys.argv) > 3 else WANT + WANT2
        for k in range(int(sys.argv[2])):
            todo = [i for i in ids if not os.path.exists(f'{R0}{i}_{k}.wav')]
            for q in range(0, len(todo), 4):
                b, t = todo[q:q + 4], time.time()
                torch.manual_seed(500 + k * 31 + q)
                w, sr = m.generate_voice_design(text=[TEXT[i.split('-')[1]] for i in b], language=['English'] * len(b), instruct=[WHO[i.split('-')[0]] + she(i.split('-')[0], HOW[i.split('-')[1]]) for i in b],
                                                max_new_tokens=190, do_sample=True, temperature=.95, top_p=1.0, repetition_penalty=1.05)
                for i, x in zip(b, w):
                    sf.write(f'{R0}{i}_{k}.wav', x, sr)
                print(k, b, [round(len(x) / sr, 1) for x in w], round(time.time() - t), 's', flush=True)
    if sys.argv[1] == 'choose':
        import librosa
        from pick import feat, pitch
        m = Qwen3TTSModel.from_pretrained('/root/qtts/base', device_map='cpu', dtype=torch.bfloat16)

        def emb(p):
            x, sr = librosa.load(p, sr=m.model.speaker_encoder_sample_rate)
            e = m.model.extract_speaker_embedding(audio=x, sr=sr).float().flatten().numpy()
            return e / np.linalg.norm(e)
        out = {}
        for i in WANT + WANT2:
            w, mood = i.split('-')
            c = f'{R0}{w}_{CALM.get(w, 0)}.wav'
            if not os.path.exists(f'{R0}{i}_0.wav'):
                continue
            E0, (x0, sr) = emb(c), sf.read(c)
            f0, _ = pitch(x0, sr)
            rows = []
            for k in range(9):
                p = f'{R0}{i}_{k}.wav'
                if os.path.exists(p):
                    x, sr = sf.read(p)
                    f, mv = pitch(x, sr)
                    rows.append((float(emb(p) @ E0), k, round(12 * float(np.log2(max(f, 1) / f0)), 1), mv, round(len(x) / sr, 1), round(float(feat(x, sr)[19:26].mean() - feat(x0, sr)[19:26].mean()), 2)))
            rows.sort(reverse=True)
            print(i, 'calm f0', f0, '| alike, take, semitones up, melody, seconds, bite:', *[(round(r[0], 2), *r[1:]) for r in rows], flush=True)
            out[i] = rows[0][1]
        json.dump(out, open(R0 + 'range.json', 'w'))
    if sys.argv[1] == 'say':
        import copy
        import refs
        import voices
        CR = {**refs.REF, **voices.REF}
        BEST = json.load(open(R0 + 'range.json'))
        m = Qwen3TTSModel.from_pretrained('/root/qtts/base', device_map='cpu', dtype=torch.bfloat16)
        ids = sys.argv[3].split(',') if len(sys.argv) > 3 else list(MOODS)
        P, T0 = {}, time.time()

        def voice(i):
            q = key(i)
            if q not in P:
                w, mood = q.split('-')
                a = m.create_voice_clone_prompt(ref_audio=f'{R0}{q}_{BEST[q]}.wav', ref_text=TEXT[mood].replace(' Not in my whole life.', '') if q == 'TERNUS-LOW' else TEXT[mood])[0]          # his recording stops before the last sentence: the clone would say it
                b = m.create_voice_clone_prompt(ref_audio=f'{R0}{w}_{CALM.get(w, 0)}.wav', ref_text=CR[w])[0]
                a.ref_spk_embedding = MIX * b.ref_spk_embedding + (1 - MIX) * a.ref_spk_embedding
                P[q] = a
            return P[q]
        said = lambda i: L[i][1] if len(MOODS[i]) < 4 else MOODS[i][3] if isinstance(MOODS[i][3], str) else MOODS[i][3][k % len(MOODS[i][3])]
        for k in map(int, sys.argv[2].split(',')):
            todo = sorted((i for i in ids if not os.path.exists(f'/root/bray/vq/{i}_{k}.wav')), key=lambda i: len(said(i)))
            for q in range(0, len(todo), 3):
                if time.time() - T0 > 6500:
                    print('RELAUNCH')
                    sys.exit(3)
                b, t = todo[q:q + 3], time.time()
                torch.manual_seed(300 + 17 * k + sum(map(ord, ''.join(b))))
                w, sr = m.generate_voice_clone(text=[said(i) for i in b], language=['English'] * len(b), voice_clone_prompt=[voice(i) for i in b], max_new_tokens=int(36 + 1.35 * max(len(said(i)) for i in b)),
                                               do_sample=True, temperature=(.9, 1.0, 1.1)[k % 3], top_p=1.0, repetition_penalty=1.05)
                for i, x in zip(b, w):
                    sf.write(f'/root/bray/vq/{i}_{k}.wav', x, sr)
                print(k, b, [round(len(x) / sr, 1) for x in w], round(time.time() - t), 's', round(time.time() - T0), 'total', flush=True)
