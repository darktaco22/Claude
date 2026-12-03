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
