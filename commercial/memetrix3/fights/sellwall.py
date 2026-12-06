"""Sequence 6b, the battle at the Sell Wall (SCRIPT.md 6, 2:30-2:42). Choreography for review.py; the set, Moodeng (a
four-legged game rig, staged through its own NLA clips), the cut brick, the falling section and the shockwaves are
added by scene3_sellwall_b.py.

The Sell Wall's face is at y = FRONT_Y; JeanWhale has dropped from the top and stands in front of it, facing the
door (-y). The crew charges up the nave:
  * Swordcat peels off left to the wall and cuts a brick out in one stroke (the first blade peak of sword_b);
  * Giga peels off right; a section of the wall tips and he catches it with both arms up (block_high, held);
  * Anon goes straight at JeanWhale: a hook that lands and barely turns his head, then the
    Whale's haymaker. Anon is thrown back and slides across the floor (the slow motion is the edit's), down, then
    starts to get up while JeanWhale says j61.
build() -> dict(fighters, t1, solve, beats)
"""
import math

import bpy
from mathutils import Vector

import choreo

FRONT_Y = 9.0 - 0.45 / 2                                    # exchange3.WALL_CENTRE.y - BRICK.y / 2
JW_AT = (0.0, FRONT_Y - 1.35)
FACE_DOOR = choreo.dir_yaw(Vector((0, -1, 0)))
FACE_WALL = choreo.dir_yaw(Vector((0, 1, 0)))
SWORD_AT = (-3.15, FRONT_Y - 0.5)                          # blade reach ~1 m: the tip meets the wall face
GIGA_AT = (3.3, FRONT_Y - 0.55)
ANON_AT = (0.0, JW_AT[1] - 1.15)
T_RUN = 0.0
BEATS = {}
EXTRA = []                                                  # cast kept in the file but not fighting (scene: moodeng_rig)


def _keep(names):
    bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
    sc = bpy.context.scene
    keep = [bpy.data.objects[n] for n in names]
    extra = [bpy.data.objects[n] for n in EXTRA]
    for ob in list(sc.objects):
        if ob in extra or ob.parent in extra:
            continue
        if ob not in keep and ob.parent not in keep:
            bpy.data.objects.remove(ob)
    for a in keep:
        a.animation_data_clear()
    return keep


def run_to(F, t0, start, goal, move='run', speed=1.0, settle='guard', face_end=None):
    """Run (or walk) from start to goal in whole clips, re-measured so it ends on the mark. Returns the end time."""
    probe = choreo.Fighter(F.arm, 'probe')
    s = probe.play(0.0, move, at=(0.0, 0.0), face=0.0, speed=speed)
    k = max(0.3, (probe.where(s.t1 - 1e-3)[1] - probe.where(0.0)[1]).xy.length)
    v = Vector((goal[0] - start[0], goal[1] - start[1], 0))
    n = max(1, int(round(v.length / k)))
    face = choreo.dir_yaw(v)
    segs = [F.play(t0, move, at=start, face=face, speed=speed, blend=0.3, travel=v.length / (n * k))]
    for _ in range(n - 1):
        segs.append(F.then(move, face=face, speed=speed, blend=0.2, travel=v.length / (n * k)))
    for _ in range(5):
        p0, p1 = F.where(segs[0].t)[1], F.where(segs[-1].t1 - 1e-3)[1]
        got, want = (p1 - p0).xy.length, (Vector((goal[0], goal[1], 0)) - p0).xy.length
        if abs(got - want) < 0.03:
            break
        for sg in segs:
            sg.travel *= want / max(0.3, got)
    t_end = segs[-1].t1
    F.play(t_end - 0.3, settle, at=goal, face=face if face_end is None else face_end, blend=0.4)
    return t_end


def build():
    anon, sword, giga, jean = _keep(('zcat_rig', 'swordcat_rig', 'giga_rig', 'jeanphil_rig'))
    A = choreo.Fighter(anon, 'anon')
    S = choreo.Fighter(sword, 'swordcat')
    G = choreo.Fighter(giga, 'giga')
    J = choreo.Fighter(jean, 'jeanwhale')
    BEATS.clear()
    # the Whale: a guard in front of his wall, facing the charge
    J.play(0.0, 'guard', at=JW_AT, face=FACE_DOOR)
    # the charge: three runners abreast up the nave
    t_a = run_to(A, T_RUN, (0.0, ANON_AT[1] - 6.0), ANON_AT, face_end=FACE_WALL)
    t_s = run_to(S, T_RUN + 0.1, (-1.6, SWORD_AT[1] - 6.2), SWORD_AT, face_end=FACE_WALL)
    t_g = run_to(G, T_RUN + 0.2, (1.6, GIGA_AT[1] - 6.4), GIGA_AT, face_end=FACE_WALL)
    BEATS.update(arrive=dict(anon=t_a, swordcat=t_s, giga=t_g))
    # every beat is timed from the arrivals (the runs end where they end)
    t_sword = t_s + 0.05
    t_giga = t_g + 0.1
    t_hook = t_a + 0.45
    t_bite = t_hook - 0.35                                    # (the scene's Moodeng: just before the hook)
    t_hay = t_hook + 1.1
    t_getup = t_hay + 3.05
    # Swordcat: one stroke (sword_b's first peak), then back to guard
    s = S.play(t_sword, 'sword_b', face=FACE_WALL, blend=0.3)
    BEATS['sword_seg'] = (s.t, s.speed)
    S.play(s.t + 80 / 30.0 / s.speed, 'guard', face=FACE_WALL, blend=0.35)
    # Giga: arms up under the section, held to the end
    G.block(t_giga, hold=8.0)
    # Anon vs JeanWhale
    A.opponent, J.opponent = J, A
    A.attack(t_hook, 'hook', J, bone='Head', aim=(0, 0, -0.15), reach=-0.12, power=0.35)   # the jaw; he hardly moves
    J.attack(t_hay, 'haymaker', A, bone='Spine2', aim=(0, 0, 0.1), power=2.2)   # high on the chest
    A.react(t_hay + 0.02, 'fall_back', from_fighter=J)
    A.then('lie_back', blend=0.4)
    A.play(t_getup, 'getup_back', blend=0.4)
    A.then('guard', blend=0.4)
    J.then('guard', blend=0.4)
    J.then('guard')
    BEATS.update(hook=t_hook, bite=t_bite, hay=t_hay, getup=t_getup, giga=t_giga)
    return dict(fighters=[A, S, G, J], t1=t_getup + 2.6,
                solve=dict(radius={'anon': 0.27, 'swordcat': 0.28, 'giga': 0.3, 'jeanwhale': 0.32},
                           head_r={'anon': 0.22, 'swordcat': 0.22, 'giga': 0.22, 'jeanwhale': 0.2}))
