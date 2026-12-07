"""Sound design for Episode 3 sequences from their EDLs (scene-time events -> film time), mixed at 48 kHz.

Samples: Oculus Audio Pack (CC BY 4.0, credited in the closing titles) in $W/ext3/sound; the explosions are
synthesised (filtered noise burst + sub thump), since the pack has none.

    import sfx3; track = sfx3.raid(edl_raid, sr); track = sfx3.opening(edl_opening, sr)
"""
import os
import random

import numpy as np
import soundfile as sf

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
SND = os.path.join(W, 'ext3', 'sound')
_cache = {}


def load(name, sr):
    key = (name, sr)
    if key not in _cache:
        a, r = sf.read(os.path.join(SND, name + '.ogg'), dtype='float32', always_2d=True)
        a = a.mean(axis=1)
        if r != sr:
            x = np.linspace(0, len(a) - 1, int(len(a) * sr / r))
            a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
        _cache[key] = a
    return _cache[key]


def film_time(E, t):
    """Film seconds of the first film frame that shows scene time t (None if no shot shows it)."""
    for k, (si, u, ts) in enumerate(E['frames']):
        if ts >= t - 1e-4:
            return k / float(E.get('fps', 24))
    return None


def put(track, a, t, sr, gain=1.0):
    if t is None or t < 0:
        return
    s0 = int(t * sr)
    if s0 >= len(track):
        return
    n = min(len(a), len(track) - s0)
    track[s0:s0 + n] += a[:n] * gain


def explosion(sr, dur=2.2, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    t = np.arange(n) / sr
    noise = rng.standard_normal(n).astype(np.float32)
    # low-pass by cumulative smoothing (brown-ish), then a fast attack and long decay
    brown = np.cumsum(noise)
    brown -= np.convolve(brown, np.ones(400) / 400, mode='same')
    brown /= np.abs(brown).max() + 1e-9
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 2.2)
    thump = np.sin(2 * np.pi * (55 - 25 * t) * t) * np.exp(-t * 5.0)
    crackle = (rng.random(n) < 0.002) * rng.standard_normal(n) * np.exp(-t * 3.0)
    return (0.75 * brown * env + 0.6 * thump + 0.25 * crackle).astype(np.float32)


def klaxon(sr, dur, period=0.9):
    """A two-tone sweeping alarm, under everything for `dur` seconds."""
    t = np.arange(int(dur * sr)) / sr
    ph = (t % period) / period
    f = 520 + 260 * np.sin(np.pi * ph)
    sig = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / sr) * 0.5
    env = 0.6 + 0.4 * np.sin(2 * np.pi * t / period)
    return (sig * env * 0.18).astype(np.float32)


def raid(E, sr=48000):
    dur = len(E['frames']) / float(E.get('fps', 24)) + 1.0
    tr = np.zeros(int(dur * sr), np.float32)
    H = E['hits']
    rng = random.Random(3)
    # ambience: machine-room tone, the alarm from frame 0, the alert sting
    tone = load('AMBInd_RoomToneMachineRoom_LOOP_01', sr)
    for k in range(int(dur / (len(tone) / sr)) + 1):
        put(tr, tone, k * len(tone) / sr, sr, 0.25)
    put(tr, klaxon(sr, dur), 0.0, sr, 0.5)
    put(tr, load('UIAlert_ScifiHightechError_OS_01', sr), 0.0, sr, 0.8)
    # the shutter: bulge creaks, the burst, the slats clattering down
    tb = 1.0
    put(tr, load('DSGNImpt_ImpactCreepyReverb_OS_01', sr), film_time(E, tb - 0.35), sr, 0.8)
    put(tr, load('METLImpt_MetalHitSurface_OS_01', sr), film_time(E, tb), sr, 1.0)
    put(tr, load('METLImpt_MetalHitSurface_OS_03', sr), film_time(E, tb + 0.05), sr, 0.9)
    for k in range(6):
        put(tr, load('METLImpt_MetalObjDrop_OS_0%d' % (1 + k % 2), sr), film_time(E, tb + 0.5 + 0.18 * k), sr, 0.5)
    # blows: a swoosh into each, the impact, the bot shattering (glass)
    blows = [('bear1', 'FGHTImpt_PunchHardest_OS_01'), ('bird1', 'FGHTImpt_Kick_OS_02'), ('bear2', 'FGHTImpt_PunchHarder_OS_02'),
             ('bird2', 'FGHTImpt_Kick_OS_04'), ('shark', 'FGHTImpt_Kick_OS_05')]
    for nm, hit in blows:
        if nm not in H:
            continue
        put(tr, load('SWSH_Swoosh_OS_0%d' % rng.randint(1, 6), sr), film_time(E, H[nm] - 0.18), sr, 0.7)
        put(tr, load(hit, sr), film_time(E, H[nm]), sr, 1.0)
        put(tr, load('GLASBrk_GlassBottleBreak_OS_01', sr), film_time(E, H[nm] + 0.02), sr, 0.8)
        put(tr, load('GLASBrk_WindowPaneSmallBreak_OS_01', sr), film_time(E, H[nm] + 0.06), sr, 0.5)
    if 'cartkick' in H:                                   # kick, the cart rattling away, the crash into the bear
        put(tr, load('FGHTImpt_Kick_OS_01', sr), film_time(E, H['cartkick']), sr, 1.0)
        put(tr, load('METLImpt_MetalObjDrop_OS_01', sr), film_time(E, H['cartkick'] + 0.05), sr, 0.6)
        put(tr, load('METLImpt_MetalHitSurface_OS_02', sr), film_time(E, H['bear3']), sr, 1.0)
        put(tr, load('GLASBrk_GlassBottleBreak_OS_01', sr), film_time(E, H['bear3'] + 0.03), sr, 0.8)
    if 'crane' in H:                                      # the pendant, the drop, the crash
        put(tr, load('MECHLvr_LeverPull_OS_01', sr), film_time(E, H['crane'] - 1.0), sr, 0.8)
        put(tr, load('METLImpt_MetalObjDrop_OS_02', sr), film_time(E, H['crane']), sr, 1.0)
        put(tr, load('METLImpt_MetalHitSurface_OS_01', sr), film_time(E, H['crane'] + 0.02), sr, 1.0)
        put(tr, explosion(sr, 1.2, 7) * 0.6, film_time(E, H['crane']), sr, 1.0)
        for k in range(3):
            put(tr, load('GLASBrk_GlassBottleBreak_OS_01', sr), film_time(E, H['crane'] + 0.05 * k), sr, 0.6)
    if 'blast' in H:                                      # the rack chain, every 5 frames
        for k in range(8):
            put(tr, explosion(sr, 2.2, k), film_time(E, H['blast'] + k * 5 / 30.0), sr, 0.9)
    if 'hatch' in H:
        put(tr, load('MECHLock_DoorUnlockKey_OS_01', sr), film_time(E, H['blast'] + 0.6), sr, 0.7)
    return np.tanh(tr * 0.9).astype(np.float32)          # soft-clip the peaks


def opening(E, sr=48000):
    dur = len(E['frames']) / float(E.get('fps', 24)) + 1.0
    tr = np.zeros(int(dur * sr), np.float32)
    tone = load('AMBInd_RoomToneMachineRoom_LOOP_01', sr)
    for k in range(int(dur / (len(tone) / sr)) + 1):
        put(tr, tone, k * len(tone) / sr, sr, 0.35)
    put(tr, load('DSGNDron_DroneCreepy_OS_01', sr), max(0.0, dur - 7.0), sr, 0.35)   # unease before the alarm
    return tr


def _bed(E, sr, wind_gain=0.5):
    """Sequence 2 bed: the city under the train, the gale (filtered noise with gusts), the maglev's pass-by hum."""
    dur = len(E['frames']) / float(E.get('fps', 24)) + 1.0
    n = int(dur * sr)
    tr = np.zeros(n, np.float32)
    city = load('AMBUrbn_CityAmerican_LOOP_01', sr)
    for k in range(int(dur / (len(city) / sr)) + 1):
        put(tr, city, k * len(city) / sr, sr, 0.25)
    rng = np.random.default_rng(5)
    w = np.cumsum(rng.standard_normal(n)).astype(np.float32)
    w -= np.convolve(w, np.ones(2000) / 2000, mode='same')
    w /= np.abs(w).max() + 1e-9
    t = np.arange(n) / sr
    gust = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * t) * np.sin(2 * np.pi * 0.07 * t + 1.0)
    tr += wind_gain * w * gust
    put(tr, load('TRNElec_TrainPassby_OS_01', sr), 0.0, sr, 0.6)
    return tr


def roof(E, sr=48000):
    tr = _bed(E, sr)
    rng = random.Random(7)
    for nm, t in E['hits'].items():                       # swoosh, the blow on armour, the bear shattering
        put(tr, load('SWSH_Swoosh_OS_0%d' % rng.randint(1, 6), sr), film_time(E, t - 0.18), sr, 0.7)
        put(tr, load('FGHTImpt_Kick_OS_0%d' % rng.randint(1, 5), sr), film_time(E, t), sr, 1.0)
        put(tr, load('METLImpt_MetalHitSurface_OS_0%d' % rng.randint(1, 3), sr), film_time(E, t + 0.01), sr, 0.7)
        put(tr, load('GLASBrk_GlassBottleBreak_OS_01', sr), film_time(E, t + 0.03), sr, 0.6)
    return np.tanh(tr * 0.9).astype(np.float32)


def sword(E, sr=48000):
    tr = _bed(E, sr, wind_gain=0.35)
    rng = random.Random(9)
    for nm, t in E.get('hits', {}).items():               # the blade's whistle, the armour sheared, the halves landing
        put(tr, load('SWSH_Swoosh_OS_0%d' % rng.randint(1, 6), sr), film_time(E, t - 0.25), sr, 0.9)
        put(tr, load('METLImpt_MetalHitSurface_OS_03', sr), film_time(E, t), sr, 0.9)
        put(tr, load('DSGNImpt_ImpactCreepyReverb_OS_0%d' % rng.randint(1, 3), sr), film_time(E, t + 0.02), sr, 0.5)
        put(tr, load('METLImpt_MetalObjDrop_OS_0%d' % rng.randint(1, 2), sr), film_time(E, t + 0.7), sr, 0.5)
    return np.tanh(tr * 0.9).astype(np.float32)


def ursa(E, sr=48000):
    """Ursazilla and the candle flight: the train's bed under a rising drone, the paw slamming the guideway (a sub
    boom + metal), Anon's jump and the candle igniting (a rising whoosh), the visor bursting into glass, then the giant's
    slow fall (a long rumble) as the train blasts through."""
    tr = _bed(E, sr, wind_gain=0.45)
    H = E['hits']
    put(tr, load('DSGNDron_DroneCreepy_OS_02', sr), 0.0, sr, 0.5)
    t = film_time(E, H['slam'])
    put(tr, explosion(sr, 1.6, 21) * 0.8, t, sr, 1.0)
    put(tr, load('METLImpt_MetalHitSurface_OS_01', sr), t, sr, 1.0)
    put(tr, load('METLImpt_MetalHitSurface_OS_02', sr), t + 0.04 if t is not None else None, sr, 0.8)
    t = film_time(E, H['jump'])
    put(tr, load('SWSH_Swoosh_OS_03', sr), t, sr, 0.9)
    for k in range(4):                                     # the candle catching and roaring up
        put(tr, load('SWSH_Swoosh_OS_0%d' % (4 + k % 3), sr), film_time(E, H['jump'] + 0.3 + 0.18 * k), sr, 0.6)
    t = film_time(E, H['hit'])
    put(tr, load('GLASBrk_WindowPaneSmallBreak_OS_01', sr), t, sr, 1.0)
    put(tr, load('GLASBrk_GlassBottleBreak_OS_01', sr), t, sr, 1.0)
    put(tr, explosion(sr, 2.0, 22) * 0.7, t, sr, 1.0)
    put(tr, load('DSGNImpt_ImpactCreepyReverb_OS_01', sr), t, sr, 0.8)
    fall = explosion(sr, 4.5, 23)                          # the collapse: a long low rumble
    put(tr, fall * 0.9, film_time(E, H['hit'] + 1.2), sr, 1.0)
    return np.tanh(tr * 0.9).astype(np.float32)


def _rain_bed(E, sr, rain_gain=0.55, seed=11):
    """Sequence 3 bed: the rain (filtered noise + random droplet ticks), the far city, the neon buzz (mains hum and
    its harmonics, flickering), a low drone."""
    dur = len(E['frames']) / float(E.get('fps', 24)) + 1.0
    n = int(dur * sr)
    tr = np.zeros(n, np.float32)
    rng = np.random.default_rng(seed)
    hiss = rng.standard_normal(n).astype(np.float32)
    hiss -= np.convolve(hiss, np.ones(9) / 9, mode='same')           # high-passed: a wash, not a roar
    hiss /= np.abs(hiss).max() + 1e-9
    tr += rain_gain * 0.5 * hiss
    drops = np.zeros(n, np.float32)
    for s in rng.integers(0, n - 400, int(dur * 90)):                # droplets on stone and neon tubes
        k = np.exp(-np.arange(300) / 40.0).astype(np.float32) * np.sin(np.arange(300) * rng.uniform(0.6, 1.4))
        drops[s:s + 300] += k * rng.uniform(0.1, 0.5)
    tr += rain_gain * 0.35 * drops
    city = load('AMBUrbn_CityAmerican_LOOP_01', sr)
    for k in range(int(dur / (len(city) / sr)) + 1):
        put(tr, city, k * len(city) / sr, sr, 0.15)
    t = np.arange(n) / sr
    hum = sum(np.sin(2 * np.pi * 60 * h * t) / h for h in (1, 2, 3, 5)).astype(np.float32)
    flick = (rng.random(int(dur * 30) + 2) > 0.06).astype(np.float32)[(t * 30).astype(int)]
    tr += 0.035 * hum * flick
    put(tr, load('DSGNDron_DroneCreepy_OS_01', sr), 0.0, sr, 0.25)
    return tr


def shrine(E, sr=48000):
    """The legend: rain and neon, Giga rising (a deep effort), the city turning red (a creeping drone and a far
    alarm), then the held beat before 'Never... alone.'"""
    tr = _rain_bed(E, sr)
    H = E.get('hits', {})
    if 'stand' in H:
        put(tr, load('CREAHmn_GiantEffort_OS_01', sr), film_time(E, H['stand'] + 0.2), sr, 0.45)
    if 'red' in H:
        put(tr, load('DSGNDron_DroneCreepy_OS_02', sr), film_time(E, H['red']), sr, 0.7)
        put(tr, load('UIAlert_ScifiHightechError_OS_01', sr), film_time(E, H['red'] + 0.8), sr, 0.12)
    return np.tanh(tr * 0.9).astype(np.float32)


def _growl(sr, dur=1.6, seed=0):
    """Moodeng's angry little growl: low-passed noise, amplitude-shaken at ~25 Hz."""
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    a = rng.standard_normal(n).astype(np.float32)
    a = np.convolve(a, np.ones(60) / 60, mode='same')
    t = np.arange(n) / sr
    a *= (0.6 + 0.4 * np.sin(2 * np.pi * 25 * t)) * np.minimum(1, t / 0.05) * np.exp(-t / dur * 1.5)
    return (a / (np.abs(a).max() + 1e-9)).astype(np.float32)


def stairfight(E, sr=48000):
    """The stair fight: rain bed; every blow (swoosh, punch, armour, the bear shattering); the haymaker's bear
    thudding down forty steps; Moodeng's growl and the bite; the hologram glitching out and JeanWhale's broadcast
    switching on."""
    tr = _rain_bed(E, sr, rain_gain=0.45, seed=12)
    H = E.get('hits', {})
    rng = random.Random(13)
    for nm, t in H.items():
        if nm.startswith(('holo', 'bite')):
            continue
        hay = 'haymaker' in nm and 'giga' in nm
        put(tr, load('SWSH_Swoosh_OS_0%d' % rng.randint(1, 6), sr), film_time(E, t - 0.2), sr, 0.8)
        put(tr, load('FGHTImpt_PunchHardest_OS_01' if 'giga' in nm else 'FGHTImpt_PunchHarder_OS_0%d' % rng.randint(1, 4),
                     sr), film_time(E, t), sr, 1.1 if 'giga' in nm else 0.9)
        put(tr, load('METLImpt_MetalHitSurface_OS_0%d' % rng.randint(1, 3), sr), film_time(E, t + 0.01), sr, 0.6)
        if hay:                                                    # down the stair: thuds on the steps, fading
            for k in range(7):
                tk = t + 0.4 + k * 0.32
                put(tr, load('FGHTImpt_Kick_OS_0%d' % (1 + k % 5), sr), film_time(E, tk), sr, 0.8 * (0.85 ** k))
                put(tr, load('METLImpt_MetalObjDrop_OS_0%d' % (1 + k % 2), sr), film_time(E, tk + 0.02), sr,
                    0.4 * (0.85 ** k))
        else:
            put(tr, load('GLASBrk_GlassBottleBreak_OS_01', sr), film_time(E, t + 0.03), sr, 0.55)
    if 'bite' in H:
        put(tr, _growl(sr, 1.2, 1), film_time(E, H['bite'] - 0.6), sr, 0.35)
        put(tr, load('FGHTImpt_PunchRegular_OS_0%d' % rng.randint(1, 6), sr), film_time(E, H['bite']), sr, 0.7)
        put(tr, _growl(sr, 2.4, 2), film_time(E, H['bite'] + 0.1), sr, 0.4)
    if 'holo_off' in H:
        put(tr, load('UIAlert_ScifiHightechError_OS_01', sr), film_time(E, H['holo_off']), sr, 0.5)
    if 'holo_on' in H:
        put(tr, load('UIMisc_Powerup_OS_01', sr), film_time(E, H['holo_on']), sr, 0.5)
        put(tr, load('DSGNDron_DroneCreepy_OS_02', sr), film_time(E, H['holo_on']), sr, 0.6)
    return np.tanh(tr * 0.9).astype(np.float32)


def _steps(sr, n, rate, seed=0, gain=1.0, heavy=False):
    """n footsteps at `rate` per second on pavement: short low-passed noise thumps with a gritty scuff."""
    rng = np.random.default_rng(seed)
    L = int(sr / rate * n) + sr
    a = np.zeros(L, np.float32)
    for k in range(n):
        s = max(0, int(k * sr / rate + rng.uniform(-0.02, 0.02) * sr))
        m = int(0.09 * sr)
        x = rng.standard_normal(m).astype(np.float32)
        x = np.convolve(x, np.ones(30 if heavy else 14) / (30 if heavy else 14), mode='same')
        x *= np.exp(-np.arange(m) / (0.018 * sr)).astype(np.float32)
        a[s:s + m] += x * rng.uniform(0.7, 1.0)
    return gain * a / (np.abs(a).max() + 1e-9)


def capitulation(E, sr=48000):
    """Capitulation Street at dawn: a cold wind and the far city, the steam hissing out of the manhole; Anon's
    running steps and the bench; JeanWhale's slow heavy steps; the grey frost (a creepy drone); SELL (a UI confirm
    and a low impact); doors and a crowd of shuffling feet; Toshi's key (a power-up shimmer)."""
    dur = len(E['frames']) / float(E.get('fps', 24)) + 1.0
    n = int(dur * sr)
    tr = np.zeros(n, np.float32)
    rng = np.random.default_rng(21)
    city = load('AMBUrbn_CityAmerican_LOOP_01', sr)
    for k in range(int(dur / (len(city) / sr)) + 1):
        put(tr, city, k * len(city) / sr, sr, 0.12)
    w = np.cumsum(rng.standard_normal(n)).astype(np.float32)
    w -= np.convolve(w, np.ones(3000) / 3000, mode='same')
    w /= np.abs(w).max() + 1e-9
    t = np.arange(n) / sr
    tr += 0.22 * w * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t))
    hiss = rng.standard_normal(n).astype(np.float32)
    hiss -= np.convolve(hiss, np.ones(5) / 5, mode='same')
    hiss /= np.abs(hiss).max() + 1e-9
    tr += 0.05 * hiss * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * t))       # the steam
    H = E.get('hits', {})
    if 'sit' in H:
        put(tr, _steps(sr, 6, 5.0, seed=1, gain=0.5), film_time(E, H['sit'] - 1.3), sr)
        put(tr, load('METLImpt_MetalObjDrop_OS_01', sr), film_time(E, H['sit']), sr, 0.25)
    if 'hand' in H:
        put(tr, _steps(sr, 5, 1.6, seed=2, gain=0.45, heavy=True), film_time(E, H['hand'] - 3.4), sr)
        put(tr, load('DSGNDron_DroneCreepy_OS_02', sr), film_time(E, H['hand']), sr, 0.6)
        put(tr, load('DSGNImpt_ImpactCreepyReverb_OS_01', sr), film_time(E, H['hand']), sr, 0.35)
    if 'sell' in H:
        put(tr, load('UIClick_ScifiHightechConfirm_OS_01', sr), film_time(E, H['sell']), sr, 0.55)
        put(tr, load('DSGNImpt_ImpactCreepyReverb_OS_03', sr), film_time(E, H['sell'] + 0.05), sr, 0.5)
    if 'doors' in H:
        for k in range(6):
            put(tr, load('MECHLock_DoorUnlockKey_OS_01', sr), film_time(E, H['doors'] + k * 0.45 + rng.uniform(0, 0.3)),
                sr, 0.12 / (1 + k * 0.3))
        for k in range(8):                                               # the crowd's shuffling feet
            put(tr, _steps(sr, 14, 1.8, seed=10 + k, gain=0.18), film_time(E, H['doors'] + 0.6 + k * 0.35), sr)
    if 'key' in H:
        put(tr, load('UIMisc_Powerup_OS_01', sr), film_time(E, H['key'] + 0.1), sr, 0.5)
    return np.tanh(tr * 0.9).astype(np.float32)


def _pitch(a, k):
    """Resample a clip k times higher (k < 1: lower and longer)."""
    x = np.arange(0, len(a) - 1, k)
    return np.interp(x, np.arange(len(a)), a).astype(np.float32)


def _chirp(sr, rng):
    d = rng.uniform(0.03, 0.08)
    t = np.arange(int(d * sr)) / sr
    f0, f1 = rng.uniform(1800, 3200), rng.uniform(2600, 4600)
    ph = 2 * np.pi * (f0 * t + (f1 - f0) * t * t / (2 * d))
    return (np.sin(ph) * np.sin(np.pi * t / d) ** 2).astype(np.float32)


def dogfight(E, sr=48000):
    """The Sky Docks: high wind; the key's shimmer, the ring powering up, the engines catching and droning (prop
    beat rising with speed), the wind rushing as the ship gathers way; the swarm's chittering; laser bolts (every
    shot in the EDL), glassy bursts for the kills; swooshes as birds strafe the deck; the roll (a long swoosh and a
    swell of wind); a low drone as the Exchange comes into view."""
    fps = float(E.get('fps', 24))
    dur = len(E['frames']) / fps + 1.0
    n = int(dur * sr)
    tr = np.zeros(n, np.float32)
    rng = np.random.default_rng(55)
    H = E.get('hits', {})
    # scene time under every film sample (cuts keep scene time running forward)
    st = np.array([f[2] for f in E['frames']] + [E['frames'][-1][2] + 1.0 / fps], np.float64)
    ts = np.interp(np.arange(n) / sr * fps, np.arange(len(st)), st)
    go, eng, roll = H.get('go', 3.0), H.get('engines', 2.5), H.get('roll', 16.0)
    speed = np.where(ts > go, 1.0 - np.exp(-(ts - go) / 2.2), 0.0)
    # wind: brown noise, louder and brighter with speed, a swell through the roll
    w = np.cumsum(rng.standard_normal(n)).astype(np.float32)
    w -= np.convolve(w, np.ones(2400) / 2400, mode='same')
    w /= np.abs(w).max() + 1e-9
    hi = rng.standard_normal(n).astype(np.float32)
    hi -= np.convolve(hi, np.ones(9) / 9, mode='same')
    hi /= np.abs(hi).max() + 1e-9
    swell = np.exp(-((ts - roll - 1.2) / 1.1) ** 2)
    tr += (0.12 + 0.25 * speed + 0.2 * swell) * w + (0.02 + 0.08 * speed ** 2 + 0.06 * swell) * hi
    # engines: a low saw-ish drone, the props' blade beat rising with speed
    on = np.clip((ts - eng) / 0.4, 0, 1)
    rps = np.where(ts > eng, 1.2 + 13.0 * np.clip((ts - eng) / 1.0, 0, 1), 0.0)
    ph_b = 2 * np.pi * np.cumsum(3 * rps) / sr
    f_e = 42.0 + 18.0 * speed
    ph_e = 2 * np.pi * np.cumsum(f_e) / sr
    drone = sum(np.sin(k * ph_e) / k for k in range(1, 7)).astype(np.float32)
    tr += 0.22 * on * drone * (0.65 + 0.35 * np.sin(ph_b) ** 2)
    if 'engines' in H:
        put(tr, explosion(sr, 1.4, seed=5), film_time(E, eng), sr, 0.35)
    if 'turn' in H:
        put(tr, load('MECHLock_DoorUnlockKey_OS_01', sr), film_time(E, H['turn']), sr, 0.35)
        put(tr, load('UIMisc_Powerup_OS_01', sr), film_time(E, H['turn'] + 0.1), sr, 0.45)
    if 'ring' in H:
        put(tr, _pitch(load('UIMisc_Powerup_OS_01', sr), 0.5), film_time(E, H['ring']), sr, 0.5)
        put(tr, load('DSGNImpt_ImpactCreepyReverb_OS_02', sr), film_time(E, H['ring']), sr, 0.25)
    # the swarm: chirps, thick from the swarm to the roll, thinning as they fall behind
    sw = H.get('swarm', 4.3)
    for k in range(900):
        t = rng.uniform(sw, roll + 3.0)
        dens = min(1.0, (t - sw) / 1.5) * (1.0 if t < roll else max(0.0, 1 - (t - roll) / 3.0))
        if rng.random() < dens:
            put(tr, _chirp(sr, rng), film_time(E, t), sr, rng.uniform(0.02, 0.07))
    # the gun and the kills
    for i, t in enumerate(E.get('shots_fired', [])):
        put(tr, load('LASRGun_LaserShootUI_OS_0%d' % (1 + i % 2), sr), film_time(E, t), sr, 0.3)
    for t in E.get('kills', []):
        tk = t + 2.0 / 30
        put(tr, load('GLASBrk_WindowPaneSmallBreak_OS_01', sr), film_time(E, tk), sr, 0.3)
        put(tr, load('FGHTImpt_PunchRegular_OS_0%d' % rng.integers(1, 7), sr), film_time(E, tk), sr, 0.2)
    if 'strafe' in H:
        for k in range(7):
            put(tr, load('SWSH_Swoosh_OS_0%d' % (1 + k % 6), sr), film_time(E, H['strafe'] - 0.1 + k * 0.17), sr,
                0.3)
    put(tr, _pitch(load('SWSH_Swoosh_OS_03', sr), 0.45), film_time(E, roll + 0.2), sr, 0.55)
    if 'clear' in H:
        put(tr, load('DSGNDron_DroneCreepy_OS_01', sr), film_time(E, H['clear'] + 0.3), sr, 0.4)
    return np.tanh(tr * 0.9).astype(np.float32)


# ------------------------------------------------------------------------------------- sequence 6: the Exchange
def _tone(sr, freqs, dur, attack=0.05, decay=1.5, seed=0):
    """A soft synth chord (sines with a little detune and a slow tremolo): the green, the bids."""
    t = np.arange(int(dur * sr)) / sr
    rng = np.random.default_rng(seed)
    a = np.zeros(len(t), np.float32)
    for f in freqs:
        for d in (-0.6, 0.0, 0.6):
            a += np.sin(2 * np.pi * (f + d) * t + rng.uniform(0, 6.28)).astype(np.float32)
    env = np.minimum(1.0, t / attack) * np.exp(-t / decay)
    return (a / (3 * len(freqs)) * env * (0.85 + 0.15 * np.sin(2 * np.pi * 4.5 * t))).astype(np.float32)


def _exchange_bed(E, sr, hum=0.35, seed=60):
    """The Exchange: the machine-room tone of the hall, a low red hum under it (the Sell Wall)."""
    fps = float(E.get('fps', 24))
    n = int((len(E['frames']) / fps + 1.0) * sr)
    tr = np.zeros(n, np.float32)
    room = load('AMBInd_RoomToneMachineRoom_LOOP_01', sr)
    for s0 in range(0, n, len(room)):
        k = min(len(room), n - s0)
        tr[s0:s0 + k] += room[:k] * 0.45
    t = np.arange(n) / sr
    tr += (hum * 0.12 * (np.sin(2 * np.pi * 49 * t) + 0.5 * np.sin(2 * np.pi * 98 * t))
           * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t))).astype(np.float32)
    return tr


def _clunk(sr, rng):
    """A brick of light sliding home: a hollow low knock with a metallic ring."""
    a = load('METLImpt_MetalObjDrop_OS_0%d' % rng.randint(1, 2), sr)
    b = load('FGHTImpt_Kick_OS_0%d' % rng.randint(1, 5), sr)
    a = _pitch(a, 0.7)
    out = np.zeros(max(len(a), len(b)), np.float32)
    out[:len(a)] += 0.6 * a
    out[:len(b)] += b
    return out


def sellwall(E, sr=48000):
    """6a: the hall; each grey Wojak's brick sliding home with a hollow clunk (the wall growing)."""
    tr = _exchange_bed(E, sr)
    rng = random.Random(61)
    for t in E.get('hits', {}).get('bricks', []):
        put(tr, _clunk(sr, rng), film_time(E, t), sr, 0.55)
        put(tr, load('DSGNImpt_ImpactCreepyReverb_OS_0%d' % rng.randint(1, 3), sr), film_time(E, t), sr, 0.12)
    return np.tanh(tr * 0.9).astype(np.float32)


def sellwall_b(E, sr=48000):
    """6b: the charge (running feet), Giga's catch (grinding stone, his effort), Moodeng's bite, the hook, the blade
    through a brick (glass), the Whale's haymaker: a bass shockwave that rings the whole wall."""
    tr = _exchange_bed(E, sr)
    H = E.get('hits', {})
    rng = random.Random(62)
    put(tr, _steps(sr, 14, 6.5, seed=3, gain=0.5), film_time(E, 0.2), sr)
    if 'tip' in H:
        put(tr, _pitch(load('DSGNImpt_ImpactCreepyReverb_OS_01', sr), 0.6), film_time(E, H['tip']), sr, 0.4)
    if 'hold' in H:
        put(tr, load('CREAHmn_GiantEffort_OS_01', sr), film_time(E, H['hold'] - 0.1), sr, 0.5)
        put(tr, load('METLImpt_MetalHitSurface_OS_01', sr), film_time(E, H['hold']), sr, 0.4)
    if 'bite' in H:
        put(tr, _growl(sr, 1.0, 3), film_time(E, H['bite'] - 0.4), sr, 0.35)
        put(tr, load('FGHTImpt_PunchRegular_OS_02', sr), film_time(E, H['bite']), sr, 0.6)
    if 'hook' in H:
        put(tr, load('SWSH_Swoosh_OS_02', sr), film_time(E, H['hook'] - 0.2), sr, 0.7)
        put(tr, load('FGHTImpt_PunchHarder_OS_02', sr), film_time(E, H['hook']), sr, 0.9)
    if 'cut' in H:
        put(tr, load('SWSH_Swoosh_OS_05', sr), film_time(E, H['cut'] - 0.15), sr, 0.8)
        put(tr, load('GLASBrk_GlassBottleBreak_OS_01', sr), film_time(E, H['cut']), sr, 0.6)
        put(tr, load('METLImpt_MetalObjDrop_OS_01', sr), film_time(E, H['cut'] + 0.5), sr, 0.4)
    if 'hay' in H:
        put(tr, load('SWSH_Swoosh_OS_03', sr), film_time(E, H['hay'] - 0.25), sr, 0.8)
        put(tr, load('FGHTImpt_PunchHardest_OS_01', sr), film_time(E, H['hay']), sr, 1.2)
        put(tr, explosion(sr, 2.6, seed=6), film_time(E, H['hay']), sr, 0.7)   # the bass shockwave
        for k in range(8):                                                      # the wall rings, brick by brick
            put(tr, _clunk(sr, rng), film_time(E, H['hay'] + 0.12 + k * 0.07), sr, 0.25 * (0.85 ** k))
        put(tr, _steps(sr, 3, 4.0, seed=4, gain=0.35, heavy=True), film_time(E, H['hay'] + 0.5), sr)  # the slide
    return np.tanh(tr * 0.9).astype(np.float32)


def sellwall_c(E, sr=48000):
    """6c: the speech over the hall's hum; the phone (a click, the swipe, BUY: a green chord), every brick of bids
    forming with a soft rising chime, the chord swelling as the wave goes through the crowd; the push: the red wall
    groaning."""
    tr = _exchange_bed(E, sr, hum=0.25)
    H = E.get('hits', {})
    rng = random.Random(63)
    if 'phone' in H:
        put(tr, load('UIClick_ScifiHightechConfirm_OS_01', sr), film_time(E, H['phone'] + 0.2), sr, 0.25)
    if 'swipe' in H:
        put(tr, _pitch(load('SWSH_Swoosh_OS_01', sr), 1.8), film_time(E, H['swipe']), sr, 0.35)
    if 'buy' in H:
        put(tr, load('UIMisc_Powerup_OS_01', sr), film_time(E, H['buy']), sr, 0.4)
        put(tr, _tone(sr, (261.6, 329.6, 392.0), 3.5, decay=2.0, seed=1), film_time(E, H['buy']), sr, 0.35)
    notes = (392.0, 440.0, 523.3, 587.3, 659.3, 784.0)
    for k, t in enumerate(E.get('bids', [])):
        put(tr, _tone(sr, (notes[k % len(notes)],), 0.9, attack=0.02, decay=0.35, seed=k), film_time(E, t), sr,
            0.22)
        put(tr, _clunk(sr, rng), film_time(E, t + 0.05), sr, 0.18)
    if 'wave' in H:                                   # the swell under the wave, to the shout
        dur = H.get('e60', H['wave'] + 4) - H['wave'] + 2.0
        put(tr, _tone(sr, (196.0, 261.6, 329.6, 392.0), dur, attack=dur * 0.7, decay=dur * 3, seed=2),
            film_time(E, H['wave']), sr, 0.4)
    if 'push' in H:
        put(tr, _pitch(load('DSGNDron_DroneCreepy_OS_01', sr), 0.7), film_time(E, H['push']), sr, 0.45)
        put(tr, explosion(sr, 3.0, seed=7), film_time(E, H['push'] + 0.4), sr, 0.25)
    return np.tanh(tr * 0.9).astype(np.float32)


def sellwall_d(E, sr=48000):
    """6d: Giga's shove; the Sell Wall goes over (a long rumble, hundreds of bricks landing, glass and stone), the
    embers crackling; the whale tearing out (a deep reversed boom, then its song, a low pitched-down giant voice);
    the dome bursting (glass); then the hall goes quiet for p60 / a61, one green chord under "Just you"."""
    fps = float(E.get('fps', 24))
    tr = _exchange_bed(E, sr, hum=0.3)
    n = len(tr)
    H = E.get('hits', {})
    rng = random.Random(64)
    nrng = np.random.default_rng(64)
    # the red hum dies with the wall: fade the bed after the collapse
    tc = film_time(E, H.get('collapse', 1.0)) or 1.0
    t = np.arange(n) / sr
    tr *= np.clip(1.0 - (t - tc - 1.0) / 4.0, 0.25, 1.0).astype(np.float32)
    if 'shove' in H:
        put(tr, load('CREAHmn_GiantEffort_OS_01', sr), film_time(E, H['shove'] - 0.2), sr, 0.55)
    if 'collapse' in H:
        tc = H['collapse']
        put(tr, explosion(sr, 4.5, seed=8), film_time(E, tc), sr, 0.8)
        for k in range(60):                               # bricks landing, thick then thinning
            tk = tc + 0.4 + nrng.exponential(1.1)
            put(tr, load(('FGHTImpt_Kick_OS_0%d' % rng.randint(1, 5)) if rng.random() < 0.6 else
                         ('METLImpt_MetalObjDrop_OS_0%d' % rng.randint(1, 2)), sr), film_time(E, tk), sr,
                rng.uniform(0.08, 0.25))
        for k in range(10):
            put(tr, load('GLASBrk_WindowPaneSmallBreak_OS_01', sr), film_time(E, tc + 0.5 + k * 0.33), sr, 0.12)
        cr = (nrng.random(int(5.0 * sr)) < 0.0015) * nrng.standard_normal(int(5.0 * sr))   # embers crackling
        put(tr, cr.astype(np.float32) * np.exp(-np.arange(len(cr)) / sr / 3.0).astype(np.float32),
            film_time(E, tc + 1.2), sr, 0.25)
    if 'tear' in H:
        boom = explosion(sr, 2.0, seed=9)[::-1].copy()
        put(tr, boom, film_time(E, H['tear'] - 1.9), sr, 0.4)
        put(tr, _pitch(load('CREAHmn_GiantLaugh_OS_02', sr), 0.55), film_time(E, H['tear'] + 0.2), sr, 0.35)
        song = _pitch(load('DSGNDron_DroneCreepy_OS_02', sr), 0.6)
        put(tr, song, film_time(E, H['tear'] + 1.5), sr, 0.4)
    if 'dome' in H:
        put(tr, load('GLASBrk_WindowPaneSmallBreak_OS_01', sr), film_time(E, H['dome']), sr, 0.8)
        put(tr, load('GLASBrk_GlassBottleBreak_OS_01', sr), film_time(E, H['dome'] + 0.08), sr, 0.6)
        put(tr, explosion(sr, 2.5, seed=10), film_time(E, H['dome']), sr, 0.45)
        for k in range(12):
            put(tr, load('GLASBrk_WindowPaneSmallBreak_OS_01', sr), film_time(E, H['dome'] + 1.2 + k * 0.15), sr,
                0.08)
    if 'a61' in H:
        put(tr, _tone(sr, (261.6, 329.6, 392.0, 523.3), 4.0, attack=0.8, decay=3.0, seed=3),
            film_time(E, H['a61'] - 0.2), sr, 0.25)
    return np.tanh(tr * 0.9).astype(np.float32)


# --------------------------------------------------------------------------------- sequence 7: the Crystal Desert
def _wind(sr, dur, seed=70, gain=0.25):
    """Desert wind: brown noise through a slowly wandering low-pass, gusting."""
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    x = np.cumsum(rng.standard_normal(n)).astype(np.float32)
    x -= np.convolve(x, np.ones(4801, np.float32) / 4801, mode='same')      # remove the drift
    x /= (np.abs(x).max() + 1e-6)
    t = np.arange(n) / sr
    gust = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + 1.3) * np.sin(2 * np.pi * 0.047 * t)
    return (x * gust * gain).astype(np.float32)


def desert(E, sr=48000):
    """7: wind over the dunes; the comet's roar coming down (a reversed boom + a long swoosh) and the impact (a deep
    explosion, sand pattering back down); the Whale building up (a low shimmer); Anon's landing (a thud); the crowd's
    footsteps in the sand over the ridge; the Whale's giant laugh; the green dust (a glittering rising chord) and the
    crystals' glow; the last lines over the wind and a warm chord."""
    fps = float(E.get('fps', 24))
    n = int((len(E['frames']) / fps + 1.0) * sr)
    tr = _wind(sr, n / sr)
    H = E.get('hits', {})
    rng = random.Random(70)
    if 'land' in H:
        tl = H['land']
        boom = explosion(sr, 2.0, seed=11)[::-1].copy()
        put(tr, boom, film_time(E, tl - 1.95), sr, 0.35)
        put(tr, _pitch(load('SWSH_Swoosh_OS_04', sr), 0.35), film_time(E, tl - 1.2), sr, 0.6)
        put(tr, explosion(sr, 4.0, seed=12), film_time(E, tl), sr, 1.1)
        put(tr, _pitch(load('DSGNImpt_ImpactCreepyReverb_OS_02', sr), 0.6), film_time(E, tl), sr, 0.5)
        nrng = np.random.default_rng(71)
        for k in range(40):                                           # sand falling back
            put(tr, load('FGHTImpt_Kick_OS_0%d' % rng.randint(1, 5), sr)[:int(0.15 * sr)],
                film_time(E, tl + 0.8 + nrng.exponential(0.7)), sr, rng.uniform(0.02, 0.07))
    if 'solid' in H:
        put(tr, _pitch(load('UIMisc_Powerup_OS_01', sr), 0.4), film_time(E, H['solid']), sr, 0.4)
        put(tr, _tone(sr, (55.0, 82.4), 3.0, attack=1.5, decay=2.0, seed=7), film_time(E, H['solid']), sr, 0.5)
    if 'aland' in H:
        put(tr, load('FGHTImpt_PunchHarder_OS_03', sr), film_time(E, H['aland']), sr, 0.8)
        put(tr, explosion(sr, 1.2, seed=13), film_time(E, H['aland']), sr, 0.25)
    if 'crowd' in H:                                                   # many feet in the sand, coming over
        for k in range(6):
            put(tr, _steps(sr, 10, 2.2 + 0.3 * k, seed=20 + k, gain=0.16), film_time(E, H['crowd'] + 0.3 * k), sr)
    if 'laugh' in H:
        put(tr, _pitch(load('CREAHmn_GiantLaugh_OS_01', sr), 0.7), film_time(E, H['laugh'] + 0.1), sr, 0.8)
    if 'dust' in H:
        notes = (523.3, 659.3, 784.0, 1046.5, 1318.5)
        for k in range(24):
            put(tr, _tone(sr, (notes[k % 5] * (1 + rng.uniform(-0.01, 0.01)),), 0.6, attack=0.01, decay=0.25, seed=k),
                film_time(E, H['dust'] + k * 0.09), sr, 0.07)
        put(tr, _pitch(load('SWSH_Swoosh_OS_06', sr), 0.6), film_time(E, H['dust'] + 0.4), sr, 0.4)
    if 'glow' in H:
        put(tr, _tone(sr, (261.6, 329.6, 392.0, 523.3), 9.0, attack=2.5, decay=6.0, seed=8), film_time(E, H['glow']),
            sr, 0.3)
    if 'run' in H:
        put(tr, _steps(sr, 12, 5.5, seed=30, gain=0.25), film_time(E, H['run']), sr)
    return np.tanh(tr * 0.9).astype(np.float32)


# --------------------------------------------------------------------------------------- 0: the cold open
def _frost(sr, dur, seed=80):
    """Ice growing over glass: a rising fizz of tiny glassy ticks with a high whine under it."""
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    a = np.zeros(n, np.float32)
    t = np.arange(n) / sr
    for s in np.sort(rng.integers(0, n - 600, int(dur * 260))):
        dens = (s / n) ** 0.6
        if rng.random() > dens:
            continue
        m = 500
        f = rng.uniform(4000, 9000)
        k = np.sin(2 * np.pi * f * np.arange(m) / sr) * np.exp(-np.arange(m) / rng.uniform(40, 120))
        a[s:s + m] += k.astype(np.float32) * rng.uniform(0.1, 0.45)
    whine = np.sin(2 * np.pi * (2400 + 900 * t / dur) * t) * (t / dur) ** 2 * 0.05
    return (a + whine).astype(np.float32)


def _lamp_off(sr, rng):
    """A street lamp dying: a relay clack and the sodium buzz cut short."""
    clack = _pitch(load('METLImpt_MetalHitSurface_OS_0%d' % rng.randint(1, 3), sr), rng.uniform(1.3, 1.7))[:int(0.25 * sr)]
    t = np.arange(int(0.07 * sr)) / sr
    buzz = (np.sign(np.sin(2 * np.pi * 120 * t)) * 0.15).astype(np.float32)
    out = np.zeros(len(clack) + len(buzz), np.float32)
    out[:len(buzz)] += buzz
    out[len(buzz):len(buzz) + len(clack)] += clack * 0.7
    return out


def coldopen(E, sr=48000):
    """0: rain on the street at night, the far city, his footsteps up to the lamp; the frost crawling over the
    glass; a deep creepy swell as the Whale's eye opens; the lamps clacking off one by one, closer and louder."""
    fps = float(E.get('fps', 24))
    n = int((len(E['frames']) / fps + 1.0) * sr)
    tr = _rain_bed(E, sr, rain_gain=0.5, seed=81)[:n]
    tr = np.concatenate([tr, np.zeros(max(0, n - len(tr)), np.float32)])
    H = E['hits']
    rng = random.Random(81)
    ts = film_time(E, 0.0)
    nst = max(1, int(H['stop'] * 1.8))
    put(tr, _steps(sr, nst, 1.8, seed=82, gain=0.35), ts, sr)
    tf = film_time(E, H['frost'])
    put(tr, _frost(sr, 1.6), tf, sr, 0.5)
    put(tr, load('DSGNImpt_ImpactCreepyReverb_OS_02', sr), film_time(E, H['eye']), sr, 0.55)
    put(tr, _pitch(load('DSGNDron_DroneCreepy_OS_02', sr), 0.8), film_time(E, H['eye']) - 0.3, sr, 0.35)
    for k in range(H['out_n']):
        t = film_time(E, H['out'] + k * H['out_dt'])
        put(tr, _lamp_off(sr, rng), t, sr, 0.18 + 0.5 * k / max(1, H['out_n'] - 1))
    return tr


def title(E, sr=48000):
    """0, the 2D titles: a low drone; the chart ticking as it draws; a falling whoosh as it sinks; the title's
    chrome shimmer; a low boom for each letter of CAPITULATION (the last one biggest)."""
    fps = float(E.get('fps', 24))
    n = int((len(E['frames']) / fps + 1.0) * sr)
    tr = np.zeros(n, np.float32)
    H = E['hits']
    put(tr, _pitch(load('DSGNDron_DroneCreepy_OS_01', sr), 0.7), 0.0, sr, 0.3)
    for t in np.arange(H['draw0'], H['draw1'], 0.09):                # ticker clicks while it draws
        c = _chirp(sr, random.Random(int(t * 100)))
        put(tr, c, float(t), sr, 0.05 + (0.04 if t > H['peak'] else 0.0))
    put(tr, _pitch(load('SWSH_Swoosh_OS_04', sr), 0.45), H['sink0'], sr, 0.6)
    put(tr, _tone(sr, (98, 147, 196, 294), 3.0, attack=0.4, decay=1.4, seed=91), H['title'], sr, 0.35)
    put(tr, _frost(sr, 0.8, seed=92), H['title'] + 0.4, sr, 0.15)
    for i, t in enumerate(H['lands']):
        last = i == len(H['lands']) - 1
        b = explosion(sr, dur=2.0 if last else 0.9, seed=93 + i)
        b = np.convolve(b, np.ones(60) / 60, mode='same').astype(np.float32)   # deep, no crackle
        put(tr, b, t, sr, 0.55 if last else 0.32)
    t = np.arange(n) / sr
    tr *= np.clip((H['end'] + 0.2 - t) / 0.5, 0, 1).astype(np.float32)
    return tr


def closing(E, sr=48000):
    """Closing: a warm slow chord bed, a soft swell on each new card, a lift on the tagline; out with the fade."""
    fps = float(E.get('fps', 24))
    n = int((len(E['frames']) / fps + 1.0) * sr)
    tr = np.zeros(n, np.float32)
    H = E['hits']
    for k, ch in enumerate([(110, 165, 220, 277), (98, 147, 196, 247), (123, 185, 247, 311)]):
        put(tr, _tone(sr, ch, 5.0, attack=1.0, decay=3.0, seed=95 + k), k * H['new'][0] * 0.9, sr, 0.5)
    for t in H['new']:
        put(tr, _pitch(load('SWSH_Swoosh_OS_02', sr), 0.6), t - 0.1, sr, 0.18)
    put(tr, _tone(sr, (131, 196, 262, 330, 392), 6.0, attack=0.3, decay=2.6, seed=99), H['tag'], sr, 0.7)
    put(tr, _tone(sr, (110, 165, 220, 277), 6.0, attack=1.2, decay=3.0, seed=100), H['cred'], sr, 0.5)
    t = np.arange(n) / sr
    tr *= np.clip((H['end'] - t) / 1.0, 0, 1).astype(np.float32)
    return tr


def postcredits(E, sr=48000):
    """Post-credits: a dark room. A fridge hum and a clock; Mom yells from upstairs (the cue, filtered far away)."""
    fps = float(E.get('fps', 24))
    n = int((len(E['frames']) / fps + 0.5) * sr)
    t = np.arange(n) / sr
    tr = (0.012 * (np.sin(2 * np.pi * 60 * t) + 0.4 * np.sin(2 * np.pi * 120 * t))).astype(np.float32)
    for k in np.arange(0.3, n / sr, 1.0):                             # a wall clock
        put(tr, _chirp(sr, random.Random(int(k))) * 0.3, float(k), sr, 0.08)
    return tr


def far_voice(v, sr):
    """A voice from upstairs: muffled through the floor (low-passed), a short room echo, quieter."""
    k = int(sr / 1600)
    m = np.convolve(v, np.ones(k) / k, mode='same').astype(np.float32)
    out = np.concatenate([m, np.zeros(int(0.25 * sr), np.float32)])
    d = int(0.06 * sr)
    out[d:d + len(m)] += 0.35 * m
    return 0.75 * out
