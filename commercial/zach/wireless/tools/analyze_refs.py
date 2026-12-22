"""Deep analysis of reference tracks from demucs stems. Writes JSON per song; prints a summary.
No lyrics are written to the output: words are only used for timing, loudness and part-of-speech-ish class."""
import json, sys, re, numpy as np, librosa, torch
from faster_whisper import WhisperModel
from transformers import AutoFeatureExtractor, ASTForAudioClassification

ST = 'stems/htdemucs'
SONGS = {
    'so_far_ahead':  dict(sections=[('intro', 0, 27), ('verse', 27, 88), ('hook', 88, 116)]),
    'empire':        dict(sections=[('verse 1', 0, 52), ('sung bridge', 52, 80.5), ('verse 2', 80.5, 117), ('outro', 117, 128)]),
    'fukumean':      dict(sections=[('intro', 0, 9.5), ('vocal 1', 9.5, 31), ('vocal 2', 31, 72)]),
    'him_all_along': dict(sections=[('intro', 0, 9.5), ('verse', 9.5, 78.4)]),
    'bread_butter':  dict(sections=[('news intro', 0, 24), ('hook', 24, 46.5), ('verse', 46.5, 103), ('hook 2', 103, 125), ('verse 2', 125, 149.4)]),
}
INSTR = ['Piano', 'Electric piano', 'Keyboard (musical)', 'Organ', 'Synthesizer', 'Choir', 'Chant', 'Vocal music',
         'Strings', 'String section', 'Violin, fiddle', 'Cello', 'Orchestra', 'Guitar', 'Acoustic guitar', 'Electric guitar',
         'Plucked string instrument', 'Harp', 'Bell', 'Chime', 'Glockenspiel', 'Flute', 'Wind instrument, woodwind instrument',
         'Brass instrument', 'Trumpet', 'Saxophone', 'Harpsichord', 'Music box', 'Mallet percussion', 'Marimba, xylophone',
         'Vibraphone', 'Steelpan', 'Sitar', 'Ambient music', 'Theremin', 'Sampler', 'Bass guitar', 'Humming', 'Whistling',
         'Singing', 'Male singing', 'Female singing', 'Opera', 'Gospel music', 'Angelic music' ]
STOP = set('a an the and or but so to of in on at for with my your i me im i\'m you he she it we they them is are was be been '
           'that this got get just like all if when what who how cause \'cause ain\'t aint dont don\'t do did yeah'.split())
NOTES = 'C C# D D# E F F# G G# A A# B'.split()
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def load(song, stem, sr=22050, mono=True):
    y, _ = librosa.load(f'{ST}/{song}/{stem}.wav', sr=sr, mono=mono)
    return y


def syl(w):
    w = w.lower().replace("'", '')
    if re.fullmatch(r'[a-z]\.?', w):
        return 1
    n = len(re.findall(r'[aeiouy]+', w))
    if w.endswith('e') and n > 1 and not w.endswith('le'):
        n -= 1
    return max(1, n)


BPM = {'so_far_ahead': 164, 'bread_butter': 169.5, 'empire': 166.8}
CUR = {}

def beat_grid(drums, sr):
    src = CUR.get('src', drums)
    oenv = librosa.onset.onset_strength(y=src, sr=sr)
    tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, start_bpm=CUR.get('bpm', 130), bpm=CUR.get('fix'), tightness=400)
    bt = librosa.frames_to_time(beats, sr=sr)
    tempo = float(np.atleast_1d(tempo)[0])
    # bar phase: kick strongest on beat 1
    lo = librosa.feature.rms(y=librosa.effects.preemphasis(drums, coef=-0.97) if False else drums, frame_length=1024, hop_length=256)[0]
    S = np.abs(librosa.stft(drums, n_fft=2048, hop_length=256))
    f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    kick = S[f < 120].sum(0); snare = S[(f > 1500) & (f < 5000)].sum(0)
    tt = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=256)
    def at(env, t):
        i = np.searchsorted(tt, t); return env[max(0, i - 2):i + 3].max() if i < len(env) else 0
    score = []
    for ph in range(4):
        k = np.mean([at(kick, t) for t in bt[ph::4]]); s = np.mean([at(snare, t) for t in bt[(ph + 2) % 4::4]])
        score.append(k / kick.mean() + s / snare.mean())
    ph = int(np.argmax(score))
    # anchor the grid on the snare/clap (half-time trap: snare on beat 3 of every bar)
    Sx = np.abs(librosa.stft(drums, n_fft=2048, hop_length=128)); fx = librosa.fft_frequencies(sr=sr, n_fft=2048)
    e = Sx[(fx > 1500) & (fx < 5000)].sum(0); e = np.maximum(0, np.diff(e, prepend=e[0]))
    if e.max() > 1e-3 and CUR.get('src') is None:
        on = librosa.onset.onset_detect(onset_envelope=e, sr=sr, hop_length=128, units='time')
        b = to_beats(on, bt); b = b[~np.isnan(b)]
        # strongest snare hits only
        amp = np.interp(on, librosa.frames_to_time(np.arange(len(e)), sr=sr, hop_length=128), e)[:len(b)]
        b = b[amp >= np.percentile(amp, 50)]
        z = np.exp(2j * np.pi * (b % 1)).mean(); shift = np.angle(z) / (2 * np.pi)
        beat = np.median(np.diff(bt)); bt = bt + shift * beat
        b2 = np.round(b - shift).astype(int) % 4
        sn_idx = int(np.bincount(b2, minlength=4).argmax()); ph = (sn_idx - 2) % 4
        CUR['shift'] = round(float(shift), 3); CUR['snare_conc'] = round(float(abs(z)), 2)
    return tempo, bt, ph


def to_beats(t, bt):
    """continuous beat index for time t (interpolated on the tracked beats)"""
    return np.interp(t, bt, np.arange(len(bt)), left=np.nan, right=np.nan)


def drum_pattern(drums, sr, bt, ph):
    S = np.abs(librosa.stft(drums, n_fft=2048, hop_length=128))
    f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    out = {}
    bands = {'kick': (30, 120), 'snare/clap': (1500, 5000), 'hats': (7000, 11000)}
    for name, (a, b) in bands.items():
        env = S[(f >= a) & (f < b)].sum(0)
        env = np.maximum(0, np.diff(env, prepend=env[0]))
        on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=128, units='time', backtrack=False,
                                        delta=0.07 * env.max() / (env.mean() + 1e-9) * 0.0 + 0.2)
        bpos = to_beats(on, bt); bpos = bpos[~np.isnan(bpos)] - ph
        bars = np.floor(bpos / 4); nb = max(1, len(np.unique(bars)))
        pos16 = np.round((bpos % 4) * 4).astype(int) % 16
        grid = np.bincount(pos16, minlength=16) / nb
        # triplet check for hats: fraction of onsets closer to 1/6-beat grid than 1/4
        fr = bpos % 1
        d16 = np.abs(fr * 4 - np.round(fr * 4)) / 4; d12 = np.abs(fr * 6 - np.round(fr * 6)) / 6
        trip = float(np.mean(d12 + 0.01 < d16))
        dens = len(bpos) / max(1, (bpos.max() - bpos.min())) if len(bpos) > 1 else 0
        out[name] = dict(grid=[round(float(x), 2) for x in grid], per_beat=round(float(dens), 2), triplet_share=round(trip, 2))
    return out


def chords_and_key(other, bass, sr, bt, ph):
    y = other + 0.5 * bass
    ch = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=512)
    tt = librosa.frames_to_time(np.arange(ch.shape[1]), sr=sr, hop_length=512)
    m = ch.mean(1)
    sc = [(np.corrcoef(np.roll(MAJ, i), m)[0, 1], NOTES[i] + ' major') for i in range(12)] + \
         [(np.corrcoef(np.roll(MIN, i), m)[0, 1], NOTES[i] + ' minor') for i in range(12)]
    key = max(sc)[1]
    temps = []
    for r in range(12):
        for q, iv in (('', (0, 4, 7)), ('m', (0, 3, 7))):
            v = np.zeros(12); v[[(r + i) % 12 for i in iv]] = 1; temps.append((NOTES[r] + q, v / np.linalg.norm(v)))
    seq = []
    starts = bt[ph::4]
    for a, b in zip(starts, starts[1:]):
        for h in (0, 1):  # half bars
            s0 = a + (b - a) * h / 2; s1 = a + (b - a) * (h + 1) / 2
            c = ch[:, (tt >= s0) & (tt < s1)].mean(1)
            if not np.isfinite(c).all() or c.sum() == 0:
                continue
            c = c / np.linalg.norm(c)
            seq.append(max(temps, key=lambda t: t[1] @ c)[0])
    # most common 4-bar (8 half-bar) loop
    loops = {}
    for i in range(0, len(seq) - 7, 2):
        k = ' '.join(seq[i:i + 8]); loops[k] = loops.get(k, 0) + 1
    top = sorted(loops.items(), key=lambda x: -x[1])[:2]
    return key, seq, top


def bass808(bass, sr, bt, ph):
    y = librosa.resample(bass, orig_sr=sr, target_sr=11025)
    f0, v, _ = librosa.pyin(y, fmin=28, fmax=200, sr=11025, frame_length=2048, hop_length=128)
    tt = librosa.times_like(f0, sr=11025, hop_length=128)
    m = librosa.hz_to_midi(f0)
    # notes: voiced runs
    notes = []; i = 0
    while i < len(m):
        if v[i]:
            j = i
            while j < len(m) and v[j]: j += 1
            seg = m[i:j]
            if j - i > 6:
                notes.append(dict(t0=float(tt[i]), dur=float(tt[j - 1] - tt[i]), pitch=float(np.median(seg)),
                                  glide=float(np.nanmax(seg) - np.nanmin(seg))))
            i = j
        else:
            i += 1
    if not notes:
        return {}
    durs = np.array([n['dur'] for n in notes]); gl = np.array([n['glide'] for n in notes])
    beat = 60 / np.median(np.diff(bt))
    pcs = np.bincount(np.round([n['pitch'] for n in notes]).astype(int) % 12, minlength=12)
    return dict(notes=len(notes), median_len_beats=round(float(np.median(durs) * beat / 60), 2),
                long_share=round(float(np.mean(durs * beat / 60 > 1.5)), 2), glide_share=round(float(np.mean(gl > 2.5)), 2),
                top_pitches=[NOTES[i] for i in np.argsort(pcs)[::-1][:4]],
                range=[librosa.midi_to_note(float(np.percentile([n['pitch'] for n in notes], 10))),
                       librosa.midi_to_note(float(np.percentile([n['pitch'] for n in notes], 90)))])


def instruments(other, song, sections, fe, model):
    y = librosa.resample(other, orig_sr=22050, target_sr=16000)
    labels = model.config.id2label; idx = {v: k for k, v in labels.items()}
    res = {}
    for name, a, b in sections:
        probs = []
        for s in np.arange(a, max(a + 0.1, b - 2), 5.0):
            seg = y[int(s * 16000):int(min(b, s + 5) * 16000)]
            if len(seg) < 16000: continue
            x = fe(seg, sampling_rate=16000, return_tensors='pt')
            with torch.no_grad():
                p = torch.sigmoid(model(**x).logits)[0].numpy()
            probs.append(p)
        if not probs: continue
        P = np.mean(probs, 0)
        ins = sorted([(float(P[idx[l]]), l) for l in INSTR if l in idx], reverse=True)[:7]
        allt = [labels[i] for i in np.argsort(P)[::-1][:6]]
        res[name] = dict(instruments=[(l, round(p, 2)) for p, l in ins], top_any=allt)
    return res


def vocal_analysis(voc, sr, bt, ph, wm, sections):
    y16 = librosa.resample(voc, orig_sr=sr, target_sr=16000)
    segs, _ = wm.transcribe(y16, word_timestamps=True, beam_size=1, vad_filter=False)
    W = [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]
    rms = librosa.feature.rms(y=voc, frame_length=1024, hop_length=128)[0]
    db = librosa.amplitude_to_db(rms + 1e-6)
    tt = librosa.times_like(rms, sr=sr, hop_length=128)
    f0, vv, _ = librosa.pyin(librosa.resample(voc, orig_sr=sr, target_sr=11025), fmin=70, fmax=600, sr=11025,
                             frame_length=1024, hop_length=128)
    ft = librosa.times_like(f0, sr=11025, hop_length=128)
    mid = librosa.hz_to_midi(f0)
    words = []
    for s, e, w in W:
        if e <= s: e = s + 0.08
        i0, i1 = np.searchsorted(tt, s), np.searchsorted(tt, min(e, s + 0.25))
        peak = float(db[i0:max(i0 + 1, i1)].max())
        j0, j1 = np.searchsorted(ft, s), np.searchsorted(ft, e)
        pm = mid[j0:j1][vv[j0:j1]] if j1 > j0 else np.array([])
        bpos = float(to_beats(s, bt)) - ph
        clean = re.sub(r"[^a-z']", '', w.lower())
        words.append(dict(t=s, e=e, peak=peak, pitch=float(np.median(pm)) if len(pm) else None, beat=bpos,
                          syl=syl(w), content=clean not in STOP and len(clean) > 1, end=w.endswith((',', '.', '?', '!'))))
    # emphasis: peak loudness vs local median (+-2 s)
    pk = np.array([w['peak'] for w in words]); T = np.array([w['t'] for w in words])
    for k, w in enumerate(words):
        loc = pk[(T > w['t'] - 2) & (T < w['t'] + 2)]
        w['emph'] = float(w['peak'] - np.median(loc))
        p = [x['pitch'] for x in words if x['pitch'] is not None and abs(x['t'] - w['t']) < 2]
        w['pitch_rel'] = (w['pitch'] - np.median(p)) if (w['pitch'] is not None and p) else None
    # line-final flag: next word starts > .25 s later or punctuation
    for k, w in enumerate(words):
        nxt = words[k + 1]['t'] if k + 1 < len(words) else 1e9
        w['final'] = w['end'] or (nxt - w['e'] > 0.25)
    # syllable onsets from the vocal stem, gridded
    on = librosa.onset.onset_detect(y=voc, sr=sr, hop_length=256, units='time', backtrack=False)
    out = {}
    for name, a, b in sections:
        ws = [w for w in words if a <= w['t'] < b and not np.isnan(w['beat'])]
        if len(ws) < 8:
            out[name] = dict(words=len(ws)); continue
        E = np.array([w['emph'] for w in ws]); top = E >= np.percentile(E, 80)
        pos = np.array([(w['beat'] % 4) for w in ws])
        onbeat = np.abs(pos - np.round(pos)) < 0.12
        fin = np.array([w['final'] for w in ws]); cont = np.array([w['content'] for w in ws])
        sy = np.array([w['syl'] for w in ws])
        pr = np.array([w['pitch_rel'] if w['pitch_rel'] is not None else np.nan for w in ws])
        o = on[(on >= a) & (on < b)]; ob = to_beats(o, bt); ob = ob[~np.isnan(ob)] - ph
        fr = ob % 1
        d16 = np.abs(fr * 4 - np.round(fr * 4)) / 4; d12 = np.abs(fr * 6 - np.round(fr * 6)) / 6
        # signed offset vs nearest 16th, in ms (behind = positive)
        beat_s = np.median(np.diff(bt))
        off = (fr * 4 - np.round(fr * 4)) / 4 * beat_s * 1000
        # where in the bar the words with emphasis land (16th index)
        p16 = np.round(pos * 4).astype(int) % 16
        emph16 = np.bincount(p16[top], minlength=16); all16 = np.bincount(p16, minlength=16)
        # phrase starts (first word after a gap) position in bar
        starts = [w for k, w in enumerate(ws) if k == 0 or w['t'] - ws[k - 1]['e'] > 0.25]
        st16 = np.bincount(np.round(np.array([s['beat'] % 4 for s in starts]) * 4).astype(int) % 16, minlength=16)
        # bar rhythm templates from onsets on 16th grid
        bars = {}
        for x in ob:
            bars.setdefault(int(x // 4), set()).add(int(round((x % 4) * 4)) % 16)
        tmpl = {}
        for k, s in bars.items():
            pat = ''.join('x' if i in s else '.' for i in range(16)); tmpl[pat] = tmpl.get(pat, 0) + 1
        # pitch: hardness of tuning (share of voiced frames within 20 cents of a semitone), range
        j0, j1 = np.searchsorted(ft, a), np.searchsorted(ft, b)
        pm = mid[j0:j1][vv[j0:j1]]
        tuned = float(np.mean(np.abs(pm - np.round(pm)) < 0.2)) if len(pm) else None
        # how long the voice holds one pitch (sustain) - runs of frames within 0.3 semitone
        runs = []; r = 0
        for d in np.abs(np.diff(pm)):
            if d < 0.3: r += 1
            else:
                if r: runs.append(r)
                r = 0
        sustain = float(np.mean(np.array(runs) * 128 / 11025 > 0.25)) if runs else None
        # stereo width of vocal stem (doubles / stacks)
        out[name] = dict(
            words=len(ws), syl_per_s=round(float(sy.sum() / (b - a)), 2),
            onset_triplet_share=round(float(np.mean(d12 + 0.008 < d16)), 2),
            median_offset_ms=round(float(np.median(off)), 1),
            emph_final_share=round(float(fin[top].mean()), 2), final_share_all=round(float(fin.mean()), 2),
            emph_onbeat_share=round(float(onbeat[top].mean()), 2), onbeat_share_all=round(float(onbeat.mean()), 2),
            emph_content_share=round(float(cont[top].mean()), 2), content_share_all=round(float(cont.mean()), 2),
            emph_multisyl_share=round(float((sy[top] > 1).mean()), 2), multisyl_all=round(float((sy > 1).mean()), 2),
            emph_pitch_rel=round(float(np.nanmean(pr[top])), 2) if np.isfinite(pr[top]).any() else None,
            final_pitch_rel=round(float(np.nanmean(pr[fin])), 2) if np.isfinite(pr[fin]).any() else None,
            emph_by16=emph16.tolist(), words_by16=all16.tolist(), phrase_start16=st16.tolist(),
            top_bar_rhythms=sorted(tmpl.items(), key=lambda x: -x[1])[:4],
            pitch_range=[librosa.midi_to_note(float(np.percentile(pm, 10))), librosa.midi_to_note(float(np.percentile(pm, 90)))] if len(pm) else None,
            tuned_share=round(tuned, 2) if tuned is not None else None,
            sustain_share=round(sustain, 2) if sustain is not None else None)
    return out


def stereo_width(song, sections):
    y, sr = librosa.load(f'{ST}/{song}/vocals.wav', sr=22050, mono=False)
    res = {}
    for name, a, b in sections:
        s = y[:, int(a * sr):int(b * sr)]
        M = (s[0] + s[1]) / 2; S = (s[0] - s[1]) / 2
        res[name] = round(float(np.sqrt((S ** 2).mean() / ((M ** 2).mean() + 1e-12))), 3)
    return res


def mix_levels(song, sections):
    st = {k: load(song, k) for k in ('vocals', 'drums', 'bass', 'other')}
    res = {}
    for name, a, b in sections:
        sl = slice(int(a * 22050), int(b * 22050))
        res[name] = {k: round(float(10 * np.log10((v[sl] ** 2).mean() + 1e-12)), 1) for k, v in st.items()}
    return res


if __name__ == '__main__':
    names = sys.argv[1:] or list(SONGS)
    wm = WhisperModel('small.en', device='cpu', compute_type='int8')
    mname = 'MIT/ast-finetuned-audioset-10-10-0.4593'
    fe = AutoFeatureExtractor.from_pretrained(mname); model = ASTForAudioClassification.from_pretrained(mname).eval()
    for song in names:
        secs = SONGS[song]['sections']; sr = 22050
        drums, bass, other, voc = (load(song, k) for k in ('drums', 'bass', 'other', 'vocals'))
        CUR.clear(); CUR['bpm'] = BPM.get(song, 130); CUR['fix'] = BPM.get(song)
        if song == 'empire': CUR['src'] = other + voc
        tempo, bt, ph = beat_grid(drums, sr)
        R = dict(song=song, tempo=round(tempo, 1), sections=secs, grid_shift=CUR.get('shift'), snare_conc=CUR.get('snare_conc'))
        R['drums'] = drum_pattern(drums, sr, bt, ph)
        R['key'], R['chords_halfbar'], R['top_loops'] = chords_and_key(other, bass, sr, bt, ph)
        R['bass808'] = bass808(bass, sr, bt, ph)
        R['instruments'] = instruments(other, song, secs, fe, model)
        R['vocals'] = vocal_analysis(voc, sr, bt, ph, wm, secs)
        R['vocal_width'] = stereo_width(song, secs)
        R['stem_levels_db'] = mix_levels(song, secs)
        json.dump(R, open(f'out_{song}.json', 'w'), indent=1, default=float)
        print('done', song, R['tempo'], R['key'], flush=True)
