"""Fight choreography for THE MEMETRIX III (runs inside Blender).

Builds each fighter's animation from retargeted mocap moves (mocap.py), instead of the game's three looping attack clips:
  - moves are cut from CMU clips (MOVES: clip, frame range, strike frame, striking limb), chained with crossfades;
  - every move after the first continues from where the last one ended (position and facing), so fighters travel;
  - attack(): places the attacker so the striking fist or foot lands exactly on the target bone at the strike frame;
  - hits on the defender are procedural and directional (spine, neck and head whip away from the blow, the body is
    driven back, the knees dip, then a damped spring settles), so no two hits look the same, or a mocap fall or
    stumble is played instead;
  - FIGHT events are logged (time, who, kind, contact point) for sound, sparks and camera shake.

    f = choreo.Fighter(arm_obj, fps=30)
    f.play(t, 'guard', at=(x, y), face=yaw)
    f.then('jab_cross')
    f.attack(t, 'roundhouse', target=other, bone='Head')     # placed so the foot connects
    other.hit(t_strike, from_fighter=f, power=1.0)            # or other.react(t_strike, 'fall_back')
    f.bake(t0, t1)
"""
import math
import mocap
from mathutils import Matrix, Quaternion, Vector

MOCAP_DIR = '/root/mx_work/ext3/mocap/'
PRE = 'mixamorig:'

# name: (clip, first frame, last frame, strike frame or None, striking bone)      frames are 30 fps frames of the clip
MOVES = {
    # stances and footwork
    'guard': ('13_17', 20, 50, None, None),
    'advance': ('17_10', 132, 152, None, None),       # boxer's shuffle forward, ~0.55 m, no turn
    'advance_long': ('17_10', 129, 158, None, None),
    'retreat': ('17_10', 438, 458, None, None),       # shuffle back, ~0.55 m
    'bounce': ('14_01', 0, 40, None, None),
    'feint': ('76_02', 120, 200, None, None),
    'circle': ('76_03', 60, 140, None, None),
    # hands
    'jab': ('143_23', 6, 26, 16, 'LeftHand'),
    'cross': ('143_23', 24, 46, 35, 'RightHand'),
    'jab_cross': ('143_23', 6, 46, 35, 'RightHand'),
    'one_two_three': ('143_23', 52, 90, 79, 'RightHand'),
    'hook': ('13_17', 45, 75, 60, 'RightHand'),
    'haymaker': ('13_18', 295, 330, 318, 'RightHand'),
    'uppercut': ('14_01', 30, 58, 43, 'RightHand'),
    'body_shot': ('15_13', 125, 155, 139, 'RightHand'),
    'flurry': ('13_18', 355, 400, 388, 'RightHand'),
    # legs
    'front_kick': ('135_04', 78, 112, 94, 'RightFoot'),
    'front_kick_l': ('135_04', 130, 165, 146, 'LeftFoot'),
    'roundhouse': ('144_05', 185, 222, 201, 'RightFoot'),
    'high_kick': ('144_05', 128, 165, 145, 'RightFoot'),
    'snap_kick': ('74_04', 25, 60, 37, 'RightFoot'),
    'knee': ('86_06', 800, 830, 813, 'RightFoot'),
    'kick_combo': ('141_14', 82, 120, 106, 'RightFoot'),
    # aerial
    'jump_kick': ('90_06', 92, 140, 112, 'LeftFoot'),
    'flying_kick': ('75_16', 40, 86, 63, 'RightFoot'),
    'spin_kick': ('88_06', 0, 50, 21, 'LeftFoot'),
    'jump_spin_kick': ('87_01', 44, 100, 68, 'LeftFoot'),
    'kickflip': ('85_07', 128, 180, 157, 'RightFoot'),
    'side_flip': ('90_08', 30, 85, None, None),
    'backflip': ('87_03', 0, 62, None, None),
    'cartwheel_flip': ('88_05', 0, 38, None, None),
    'dive_roll': ('128_10', 0, 107, None, None),
    # defence
    'block_high': ('13_18', 186, 210, None, None),     # tight high guard: forearms in front of the face
    'block_tight': ('15_13', 336, 352, None, None),
    'duck': ('77_09', 80, 140, None, None),
    'duck_under': ('134_01', 10, 70, None, None),
    # reactions
    'stumble': ('22_12', 0, 77, None, None),
    'fall_face': ('90_16', 60, 182, None, None),
    'fall_back': ('90_18', 0, 99, None, None),
    'flip_fall': ('90_12', 40, 207, None, None),
    'twist_fall': ('85_15', 220, 332, None, None),
    'getup_back': ('139_18', 0, 214, None, None),
    'getup_face': ('140_01', 0, 208, None, None),
    # everyday (the crew's opening in the farm, the run for the hatch)
    'sit_chin': ('14_30', 390, 600, None, None),     # seated on a low stool, chin in hand (dozing in a chair)
    'sit_fidget': ('13_04', 375, 540, None, None),   # seated, hands at the chin, fidgeting (at the monitors)
    'yawn_stretch': ('56_07', 0, 270, None, None),   # standing yawn and stretch (waking up)
    'run': ('09_01', 0, 34, None, None),             # one run cycle (~2 strides), repeat with then()
    'wake_sit_up': ('139_18', 30, 108, None, None),  # lying on the back, then sits up (the start of getup_back)
    'lie_back': ('139_18', 0, 40, None, None),       # lying still on the back (Slerf in the hammock)
    'stand_idle': ('56_07', 0, 90, None, None),
    'walk': ('07_01', 0, 76, None, None),          # a plain straight walk (~3.4 m for a 1.8 m actor), repeat with then()      # standing calmly, small weight shifts (watching the screens)
    # weapons (Swordcat)
    'sword_a': ('02_07', 0, 180, None, 'RightHand'),
    'sword_b': ('02_08', 0, 180, None, 'RightHand'),
    'sword_c': ('02_09', 0, 180, None, 'RightHand'),
}

# moves whose mocap root wanders (the actor drifted around the capture stage): keep most of them in place
TRAVEL = {'knee': 0.4, 'cartwheel_flip': 0.5, 'jump_kick': 0.45, 'flying_kick': 0.5, 'spin_kick': 0.5, 'jump_spin_kick': 0.5, 'kickflip': 0.55,
          'fall_back': 0.55, 'fall_face': 0.6, 'flip_fall': 0.6, 'block_high': 0.05, 'block_tight': 0.05, 'guard': 0.15, 'bounce': 0.2, 'feint': 0.4, 'circle': 0.5, 'duck': 0.2, 'duck_under': 0.25, 'flurry': 0.5}

# how each strike lands (mocap velocity at contact is noisy): sideways whip and lift, by move
STYLE = {
    'hook': {'lat': 0.95}, 'haymaker': {'lat': 1.0}, 'roundhouse': {'lat': 0.9}, 'high_kick': {'lat': 0.7},
    'spin_kick': {'lat': 0.8}, 'jump_spin_kick': {'lat': 0.8}, 'kickflip': {'up': 0.6},
    'uppercut': {'up': 0.85, 'lat': 0.0}, 'knee': {'up': 0.5}, 'front_kick': {'lat': 0.0}, 'front_kick_l': {'lat': 0.0},
    'jab': {'lat': 0.1}, 'cross': {'lat': 0.15}, 'jab_cross': {'lat': 0.15}, 'body_shot': {'lat': 0.2},
}

TRACK = ('advance', 'advance_long', 'retreat', 'guard', 'bounce', 'feint', 'circle', 'duck', 'duck_under', 'block_high', 'block_tight')

# knobs the automatic review (review.py) turns between passes
TUNE = {
    'smooth': {},          # (move, bone short name or '*') -> extra de-jitter sigma (frames)
    'blend_min': {},       # move -> minimum blend-in time (s)
    'travel': {},          # move -> root travel scale override
    'step_at': 0.16,       # planted foot lag before a catch-up step (m)
    'ground_margin': 0.0,  # extra lift of the soles above the floor (m)
    'contact_margin': 0.008,
    'mesh_margin': 0.015,
    'mesh_iters': 3,
    'radius_scale': 1.0,   # body capsule radii scale
}

FIGHT = []          # (time s, attacker, defender, move, kind, contact xyz)
_CACHE = {}


HIPS_REST = {}


def facing(arm, hr):
    """Horizontal facing vector of a hips pose rotation (armature space). Characters face -Y at rest, and hr includes
    the hips bone's rest orientation (its Y axis points up), so the rest rotation is divided out first."""
    if arm.name not in HIPS_REST:
        HIPS_REST[arm.name] = arm.data.bones[PRE + 'Hips'].matrix_local.to_3x3().inverted()
    f = hr @ HIPS_REST[arm.name] @ Vector((0, -1, 0))
    f = Vector((f.x, f.y, 0))
    return f.normalized() if f.length > 1e-4 else Vector((0, -1, 0))


def yaw_of(arm, hr):
    f = facing(arm, hr)
    return math.atan2(f.x, -f.y)                 # 0 = facing -Y; +90 deg = facing +X (matches rotz)


def rotz(a):
    return Matrix.Rotation(a, 3, 'Z')


class Clip:
    """Per-frame retargeted data of one move on one rig: hips world rotation and position, local quats of the rest."""

    def __init__(self, arm, move):
        clip, f0, f1, strike, limb = MOVES[move]
        self.move, self.strike, self.limb = move, (None if strike is None else strike - f0), limb
        data = mocap.sample(arm, MOCAP_DIR + clip + '.bvh', f0 * 4, f1 * 4 + 1)
        self.hrot, self.hpos, self.local = data['hips_rot'], data['hips_pos'], data['local']
        self.n = len(self.hrot)
        # normalise: start at the origin, turned so the hips' average facing over the move is -Y (yaw 0)
        sx = sy = 0.0
        for i in range(len(self.hrot)):
            v = chest_dir(arm, self.hrot[i], self.hpos[i], self.local[i])
            sx += v.x; sy += v.y
        y0 = dir_yaw(Vector((sx, sy, 0))) if abs(sx) + abs(sy) > 1e-3 else yaw_of(arm, self.hrot[0])
        p0 = self.hpos[0].copy(); p0.z = 0
        r = rotz(-y0)
        self.hrot = [r @ m for m in self.hrot]
        self.hpos = [r @ (p - p0) + Vector((0, 0, 0)) for p in self.hpos]
        for p, q in zip(self.hpos, data['hips_pos']):
            p.z = q.z
        # carries a large constant offset (30-45 deg: hunched shoulders, a craned neck). Centre them on the clip's
        # average so the character keeps its own shoulders and neck, and only the movement around it transfers.
        for bn in (PRE + 'LeftShoulder', PRE + 'RightShoulder', PRE + 'Neck', PRE + 'Head'):
            qs = [l[bn] for l in self.local if bn in l]
            if not qs:
                continue
            acc = Quaternion((0, 0, 0, 0))
            for q in qs:
                acc = acc + (q if q.dot(qs[0]) >= 0 else -q)
            mean = acc.normalized()
            inv = mean.inverted()
            for l in self.local:
                if bn in l:
                    l[bn] = inv @ l[bn]
        # repair capture glitches: some CMU takes flip a collarbone or the neck by ~180 deg for a few frames, and
        # single frames can spike. Axial bones far (>100 deg) from their robust average, and any one-frame spike
        # (>45 deg from both neighbours that agree with each other), are rebuilt from the nearest good frames.
        self.repaired = 0
        names = set()
        for l in self.local:
            names |= set(l.keys())
        for bn in names:
            seq = [l.get(bn) for l in self.local]
            if any(q is None for q in seq):
                continue
            bad = [False] * self.n
            if bn[len(PRE):].replace('Left', '').replace('Right', '') in ('Shoulder', 'Neck', 'Head', 'Spine', 'Spine1', 'Spine2'):
                ref = Quaternion()                     # axial bones live near their rest pose
                for _ in range(3):
                    acc = Quaternion((0, 0, 0, 0)); cnt = 0
                    for q in seq:
                        qq = q if q.dot(ref) >= 0 else -q
                        if math.degrees(ref.rotation_difference(qq).angle) < 90:
                            acc = acc + qq; cnt += 1
                    if cnt:
                        ref = acc.normalized()
                lim_ = 60 if 'Shoulder' in bn else 75 if bn.endswith('Head') else 100   # beyond: capture error
                for i, q in enumerate(seq):
                    d = math.degrees(ref.rotation_difference(q if q.dot(ref) >= 0 else -q).angle)
                    if min(d, 360 - d) > lim_:
                        bad[i] = True
            for i in range(1, self.n - 1):
                a_, b_, c_ = seq[i - 1], seq[i], seq[i + 1]
                da = math.degrees(a_.rotation_difference(b_).angle); dc = math.degrees(c_.rotation_difference(b_).angle)
                dac = math.degrees(a_.rotation_difference(c_).angle)
                da, dc, dac = min(da, 360 - da), min(dc, 360 - dc), min(dac, 360 - dac)
                if da > 45 and dc > 45 and dac < 30:
                    bad[i] = True
            for i in range(1, self.n - 2):               # two-frame spikes
                a_, d_ = seq[i - 1], seq[i + 2]
                dad = math.degrees(a_.rotation_difference(d_).angle); dad = min(dad, 360 - dad)
                for j in (i, i + 1):
                    dj = math.degrees(a_.rotation_difference(seq[j]).angle); dj = min(dj, 360 - dj)
                    if dad < 30 and dj > 50:
                        bad[j] = True
            if not any(bad):
                continue
            good = [i for i in range(self.n) if not bad[i]]
            if not good:
                continue
            for i in range(self.n):
                if not bad[i]:
                    continue
                lo = max([g for g in good if g < i], default=None)
                hi = min([g for g in good if g > i], default=None)
                if lo is None:
                    q = seq[hi]
                elif hi is None:
                    q = seq[lo]
                else:
                    q2 = seq[hi] if seq[hi].dot(seq[lo]) >= 0 else -seq[hi]
                    q = seq[lo].slerp(q2, (i - lo) / (hi - lo))
                self.local[i][bn] = q.copy()
                self.repaired += 1
        # collarbones and neck: the cgspeed T-pose frame holds them in a calibration pose, so their mocap rotation
        # collarbones: keep a third of their motion (they follow the arm; the capture's clavicle markers are the
        # least reliable on the body, and full mocap clavicles hunch stylised shoulders)
        for l in self.local:
            for bn in (PRE + 'LeftShoulder', PRE + 'RightShoulder'):
                if bn in l:
                    q = l[bn] if l[bn].w >= 0 else -l[bn]
                    l[bn] = Quaternion().slerp(q, 0.35)
        # a neck carrying a big twist with the head counter-twisting (a capture artefact: the world head is fine)
        # is folded into the head, so neither joint holds an impossible rotation for the limits to break
        nb, hb_ = arm.data.bones.get(PRE + 'Neck'), arm.data.bones.get(PRE + 'Head')
        if nb is not None and hb_ is not None:
            Rh = (nb.matrix_local.to_3x3().inverted() @ hb_.matrix_local.to_3x3()).to_quaternion()
            for l in self.local:
                qn, qh = l.get(nb.name), l.get(hb_.name)
                if qn is None or qh is None:
                    continue
                qn_ = qn if qn.w >= 0 else -qn
                if qn_.angle > math.radians(60):
                    l[hb_.name] = (Rh.inverted() @ qn_ @ Rh) @ qh
                    l[nb.name] = Quaternion()
        # de-jitter: CMU hand and head markers wobble; a light gaussian over frames (hands stronger) keeps the
        # motion and removes single-frame flips
        for bn in list(self.local[0].keys()) if self.local else []:
            sig = 2.0 if bn.endswith('Hand') else 0.8
            short = bn[len(PRE):]
            sig += TUNE['smooth'].get((move, short), 0.0) + TUNE['smooth'].get((move, '*'), 0.0)
            R_ = max(3, int(math.ceil(2.5 * sig)))
            ks = [math.exp(-0.5 * (j / sig) ** 2) for j in range(-R_, R_ + 1)]
            src = [l.get(bn) for l in self.local]
            if any(q is None for q in src):
                continue
            for i in range(self.n):
                acc = Quaternion((0, 0, 0, 0)); ws = 0.0
                for j, w in zip(range(-R_, R_ + 1), ks):
                    q = src[max(0, min(self.n - 1, i + j))]
                    acc = acc + (q if q.dot(src[i]) >= 0 else -q) * w
                    ws += w
                self.local[i][bn] = acc.normalized()
        # neck and head, last: follow the capture's frame-to-frame motion (continuous by construction), while
        # being eased back inside a natural range (neck 40 deg, head 60 deg from rest). Large capture errors on
        # these joints then show up as a calm head, never as a snap.
        # Toes and ankles too (the capture flips them: side_flip's right ankle spins 325 deg in 5 frames), with
        # speed caps of 10 / 20 deg per frame (kicks stay well under).
        for bn, lim, vmax in ((PRE + 'Neck', 40.0, None), (PRE + 'Head', 60.0, None), (PRE + 'LeftShoulder', 25.0, None),
                              (PRE + 'RightShoulder', 25.0, None), (PRE + 'LeftToeBase', 35.0, 10.0),
                              (PRE + 'RightToeBase', 35.0, 10.0), (PRE + 'LeftFoot', 50.0, 20.0),
                              (PRE + 'RightFoot', 50.0, 20.0)):
            raw = [l.get(bn) for l in self.local]
            if any(q is None for q in raw):
                continue
            out = []
            for i, q in enumerate(raw):
                tgt = _clamp_angle(q if q.w >= 0 else -q, lim)
                if i == 0:
                    cur = tgt
                else:
                    a_ = raw[i - 1]
                    b_ = q if q.dot(a_) >= 0 else -q
                    d = a_.inverted() @ b_
                    if vmax is not None and d.angle > math.radians(vmax):
                        d = Quaternion().slerp(d, math.radians(vmax) / d.angle)
                    cur = out[-1] @ d
                    if cur.dot(tgt) < 0:
                        tgt = -tgt
                    cur = cur.slerp(tgt, 0.2)
                    cur = _clamp_angle(cur if cur.w >= 0 else -cur, lim * 1.15)
                out.append(cur.normalized())
            for i in range(self.n):
                self.local[i][bn] = out[i]
        # grounding: whenever the performer stood on the floor, put this rig's lowest foot point exactly at its
        # rest height (proportions differ, so scaled hips alone leave feet 3-5 cm in or above the floor); in the
        # air, clear the floor by as much as the performer did (x0.8). Smoothed so it never pops.
        footb = [b for b in arm.data.bones if b.name[len(PRE):] in ('LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase')]
        sole = sole_samples(arm)
        rest_low = min(p.z for p in (arm.data.bones[bn].matrix_local @ q for bn, q in sole)) if sole else \
            (min(min(b.head_local.z, b.tail_local.z) for b in footb) if footb else 0.0)
        rest_low = max(0.0, rest_low) + TUNE['ground_margin']
        corr = []
        for i in range(self.n):
            pts = fk(arm, self.hrot[i], self.hpos[i], self.local[i])
            ls = lowest_sole(arm, fk.mats)
            low_feet = ls if ls is not None else (min(min(pts[b.name][0].z, pts[b.name][1].z) for b in footb) if footb else 0.0)
            low_all = min(min(h.z, tl.z) for h, tl in pts.values())
            sl = data['src_low'][i]
            if sl < 0.06:                                 # standing, crouching, lying: feet (or body) on the floor
                c_ = rest_low - low_feet
                c_ = max(c_, -low_all)                    # but never push any part through the floor
            else:
                c_ = max(rest_low + 0.8 * sl - low_feet, -low_all)
            corr.append(c_)
        k = 2
        for i in range(self.n):
            win = corr[max(0, i - k):i + k + 1]
            self.hpos[i].z += sum(win) / len(win)
        self.rest_low = rest_low

        # final orientation: the clean-up passes above (repair, shoulder centring, de-jitter) move the shoulders and
        # with them the chest's facing, so square the move to its average chest facing once more, at the very end
        def _chest_yaws():
            out_ = []
            for i in range(self.n):
                v = chest_dir(arm, self.hrot[i], self.hpos[i], self.local[i])
                a_ = dir_yaw(v)
                out_.append((a_ + math.pi) % (2 * math.pi) - math.pi)
            return out_
        cy = _chest_yaws()
        mx = sum(math.cos(a_) for a_ in cy); my = sum(math.sin(a_) for a_ in cy)
        mean = math.atan2(my, mx)
        if abs(mean) > 0.01:
            r2 = rotz(-mean)
            p0 = self.hpos[0].copy()
            self.hrot = [r2 @ m for m in self.hrot]
            self.hpos = [Vector(((r2 @ (p - p0)).x, (r2 @ (p - p0)).y, p.z)) for p in self.hpos]
            cy = _chest_yaws()
        self.cyaw = cy
        # strike frame: the moment of full extension (largest horizontal reach from the hips) near the marked frame
        if self.strike is not None:
            best, bi = -1.0, self.strike
            for i in range(max(2, self.strike - 6), min(self.n - 1, self.strike + 7)):
                pts = fk(arm, self.hrot[i], self.hpos[i], self.local[i])
                tip = limb_tip(arm, pts, self.limb)
                rch = Vector((tip.x - self.hpos[i].x, tip.y - self.hpos[i].y)).length
                if rch > best:
                    best, bi = rch, i
            self.strike, self.reach = bi, best

    def at(self, i):
        i = max(0, min(self.n - 1, i))
        return self.hrot[i], self.hpos[i], self.local[i]


def clip(arm, move):
    key = (arm.name, move)
    if key not in _CACHE:
        _CACHE[key] = Clip(arm, move)
    return _CACHE[key]


def fk(arm, hrot, hpos, local):
    """Armature-space head/tail positions of every bone for one pose."""
    bones = arm.data.bones
    mats = {}
    out = {}
    for b in bones:
        rest = b.matrix_local
        if b.parent is None:
            m = Matrix.Translation(hpos) @ hrot.to_4x4()
            m = m @ Matrix.Translation(Vector((0, 0, 0)))
            # hpos is the hips head position; hrot is its world rotation
        else:
            q = local.get(b.name, Quaternion())
            m = mats[b.parent.name] @ (b.parent.matrix_local.inverted() @ rest) @ q.to_matrix().to_4x4()
        mats[b.name] = m
        out[b.name] = (m.translation.copy(), (m @ Vector((0, b.length, 0))))
    fk.mats = mats
    return out


SOLE = {}


def sole_samples(arm, per_foot=60):
    """Vertices of the shoes / paws (skinned mostly to Foot or ToeBase), stored in their bone's rest space, so the
    real lowest point of the feet can be found for any pose (the mesh reaches below the foot bones)."""
    if arm.name in SOLE:
        return SOLE[arm.name]
    inv = arm.matrix_world.inverted()
    out = []
    for ob in arm.children_recursive:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        names = {g.index: g.name for g in ob.vertex_groups}
        mw = inv @ ob.matrix_world
        buckets = {}
        for v in ob.data.vertices:
            if not v.groups:
                continue
            g = max(v.groups, key=lambda g_: g_.weight)
            bn = names.get(g.group, '')
            if bn[len(PRE):] in ('LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase') and g.weight > 0.4:
                buckets.setdefault(bn, []).append(mw @ v.co)
        for bn, pts in buckets.items():
            pts.sort(key=lambda p: p.z)
            pick = pts[:max(8, len(pts) // 4)]          # the lower quarter: soles, toe tips, heels
            step = max(1, len(pick) // per_foot)
            b = arm.data.bones[bn]
            mi = b.matrix_local.inverted()
            out.extend((bn, mi @ p) for p in pick[::step])
    SOLE[arm.name] = out
    return out


def lowest_sole(arm, mats):
    s = sole_samples(arm)
    if not s:
        return None
    return min((mats[bn] @ p).z for bn, p in s if bn in mats)


def look_dir(arm, hr, hp, loc):
    """Horizontal direction the character is looking (head forward): where a fighter's opponent is."""
    fk(arm, hr, hp, loc)
    b = arm.data.bones.get(PRE + 'Head')
    if b is None:
        return facing(arm, hr)
    f = fk.mats[b.name].to_3x3() @ b.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
    f = Vector((f.x, f.y, 0))
    return f.normalized() if f.length > 1e-4 else facing(arm, hr)


def chest_dir(arm, hr, hp, loc):
    """Horizontal forward of the chest (perpendicular to the shoulder line): boxers' hips stand bladed, but the
    chest and the eyes stay on the opponent."""
    pts = fk(arm, hr, hp, loc)
    l, r = pts.get(PRE + 'LeftArm'), pts.get(PRE + 'RightArm')
    if l is None or r is None:
        return facing(arm, hr)
    f = Vector((0, 0, 1)).cross(r[0] - l[0])
    f = Vector((f.x, f.y, 0))
    return f.normalized() if f.length > 1e-5 else facing(arm, hr)


def dir_yaw(v):
    """rotz angle that turns -Y onto v."""
    return math.atan2(v.x, -v.y)


def limb_tip(arm, pts, limb):
    """End point of the striking limb; rigs without hand bones (zcat) use the forearm's tail."""
    for name in (limb, limb.replace('Hand', 'ForeArm'), limb.replace('Foot', 'ToeBase')):
        if PRE + name in pts:
            return pts[PRE + name][1]
    raise KeyError(limb)


def leg_ik(arm, hr, loc, mats, targets, ends=None, keep_foot=True):
    """Two-bone IK: put each ankle (Foot head) on its target, keeping the knee in its original bending plane and
    the foot's world orientation. mats: armature-space pose matrices for the current pose (fk.mats)."""
    loc = dict(loc)
    B = arm.data.bones
    for sd, F in targets.items():
        nu, nl, nf = PRE + sd + 'UpLeg', PRE + sd + 'Leg', PRE + sd + 'Foot'
        Mu, Ml, Mf = mats[nu], mats[nl], mats[nf]
        H, K, A = Mu.translation, Ml.translation, Mf.translation
        if ends and sd in ends:
            A = ends[sd].copy()                        # a point carried rigidly by the shin (the toes of a kick)
        if (F - A).length < 1e-4:
            continue
        a, b = (K - H).length, (A - K).length
        d = max(abs(a - b) + 1e-3, min(a + b - 1e-3, (F - H).length))
        u = (F - H).normalized()
        # the knee keeps pointing where it pointed (forward, as fallback when the leg is straight): no flips
        kv = (K - H) - u * (K - H).dot(u)
        fwd = (hr @ arm.data.bones[PRE + 'Hips'].matrix_local.to_3x3().inverted()) @ Vector((0, -1, 0))
        fv = fwd - u * fwd.dot(u)
        if kv.length < 0.03 * a or (fv.length > 1e-6 and kv.dot(fv) < 0):
            v = fv
        else:
            w = min(1.0, kv.length / (0.15 * a))
            v = kv.normalized() * w + (fv.normalized() if fv.length > 1e-6 else kv.normalized()) * (1 - w)
        if v.length < 1e-6:
            continue
        v = v.normalized()
        ca = (a * a + d * d - b * b) / (2 * a * d)
        ca = max(-1.0, min(1.0, ca))
        Kn = H + u * a * ca + v * a * math.sqrt(max(0.0, 1 - ca * ca))
        Fn = H + u * d
        R1 = (K - H).normalized().rotation_difference((Kn - H).normalized()).to_matrix()
        up3 = R1 @ Mu.to_3x3()
        leg_old = R1 @ Ml.to_3x3()
        shin_old = R1 @ (A - K)
        R2 = shin_old.normalized().rotation_difference((Fn - Kn).normalized()).to_matrix()
        leg3 = R2 @ leg_old
        foot3 = Mf.to_3x3()
        bu, bl, bf = B[nu], B[nl], B[nf]
        par3 = mats[bu.parent.name].to_3x3()
        rel = lambda bb: (bb.parent.matrix_local.to_3x3().inverted() @ bb.matrix_local.to_3x3())
        loc[nu] = ((par3 @ rel(bu)).inverted() @ up3).to_quaternion()
        loc[nl] = ((up3 @ rel(bl)).inverted() @ leg3).to_quaternion()
        if keep_foot:
            loc[nf] = ((leg3 @ rel(bf)).inverted() @ foot3).to_quaternion()
    return loc


# ---------------------------------------------------------------- anatomy: joint limits
HINGE = {}            # arm name -> {bone: hinge axis (bone-local, positive = the natural bend)}
LIMITS = {            # bone suffix -> (max twist about the bone, max swing), degrees
    'Arm': (55, 150), 'UpLeg': (40, 125), 'Shoulder': (20, 35), 'Hand': (40, 70), 'Foot': (25, 55),
    'ToeBase': (10, 40), 'Neck': (35, 45), 'Head': (45, 50), 'Spine': (25, 40), 'Spine1': (25, 40), 'Spine2': (25, 40),
}
HINGE_RANGE = {'ForeArm': (-6, 150, 70, 28), 'Leg': (-4, 150, 15, 12)}   # min, max bend, max twist, max off-axis


def learn_hinges(arm):
    """Find each elbow's and knee's hinge axis on this rig from retargeted mocap (where they bend a lot)."""
    if arm.name in HINGE:
        return HINGE[arm.name]
    acc = {}
    for mv in ('guard', 'jab_cross', 'hook', 'front_kick', 'roundhouse', 'duck', 'getup_back'):
        try:
            c = clip(arm, mv)
        except Exception:
            continue
        for loc in c.local:
            for bn, q in loc.items():
                key = bn[len(PRE):]
                if key not in ('LeftForeArm', 'RightForeArm', 'LeftLeg', 'RightLeg'):
                    continue
                qq = q if q.w >= 0 else -q
                ang = qq.angle
                if ang < math.radians(20):
                    continue
                ax = qq.axis
                # remove the twist part (about the bone's own Y axis) before averaging
                ax = Vector((ax.x, 0.0, ax.z))
                if ax.length < 1e-3:
                    continue
                a0 = acc.get(bn)
                v = ax.normalized() * ang
                if a0 is not None and a0.dot(v) < 0 and a0.length > 0.5:
                    v = -v
                acc[bn] = (a0 or Vector()) + v
    HINGE[arm.name] = {bn: v.normalized() for bn, v in acc.items() if v.length > 1e-3}
    return HINGE[arm.name]


def _swing_twist(q):
    """q = swing @ twist, twist about the bone's Y axis."""
    tw = Quaternion((q.w, 0.0, q.y, 0.0))
    if tw.magnitude < 1e-6:
        tw = Quaternion()
    tw.normalize()
    return q @ tw.inverted(), tw


def _soft(x, lim):
    """Smooth saturation: ~x for small x, approaches lim without a kink (no snapping at the limit)."""
    if lim <= 0:
        return 0.0
    k = 0.75 * lim                               # linear below 75 % of the limit
    if abs(x) <= k:
        return x
    s = 1 if x > 0 else -1
    return s * (k + (lim - k) * math.tanh((abs(x) - k) / (lim - k)))


def _clamp_angle(q, maxdeg):
    if q.w < 0:
        q = -q
    a = q.angle
    if a < 1e-6:
        return q
    return Quaternion(q.axis, _soft(a, math.radians(maxdeg)))


def limit_pose(arm, loc):
    """Keep every joint inside a natural range: elbows and knees only bend one way, in their own plane, and no
    limb twists far enough to candy-wrap the skin."""
    hinges = learn_hinges(arm)
    out = dict(loc)
    for bn, q in loc.items():
        key = bn[len(PRE):]
        base = key.replace('Left', '').replace('Right', '')
        if q.w < 0:
            q = -q
        if base in HINGE_RANGE and bn in hinges:
            lo, hi, tmax, omax = HINGE_RANGE[base]
            h = hinges[bn]
            sw, tw = _swing_twist(q)
            rv = sw.axis * sw.angle if sw.angle > 1e-6 else Vector()
            a = rv.dot(h)
            off = rv - h * a
            mid = math.radians((lo + hi) / 2.0)
            half = math.radians((hi - lo) / 2.0)
            a = mid + _soft(a - mid, half)
            if off.length > 1e-6:
                off = off.normalized() * _soft(off.length, math.radians(omax))
            nv = h * a + off
            sw2 = Quaternion(nv.normalized(), nv.length) if nv.length > 1e-6 else Quaternion()
            out[bn] = sw2 @ _clamp_angle(tw, tmax)
        elif base in LIMITS or key in LIMITS:
            tmax, smax = LIMITS.get(base, LIMITS.get(key))
            sw, tw = _swing_twist(q)
            out[bn] = _clamp_angle(sw, smax) @ _clamp_angle(tw, tmax)
    return out


def arm_ik(arm, loc, mats, side, target, pole, end=None):
    """Two-bone IK for an arm: the end point (the wrist, or a given point carried rigidly by the forearm, e.g. the
    knuckles) goes to target, the elbow toward pole."""
    nu, nl = PRE + side + 'Arm', PRE + side + 'ForeArm'
    if nu not in mats or nl not in mats:
        return loc
    B = arm.data.bones
    Mu, Ml = mats[nu], mats[nl]
    H, K = Mu.translation, Ml.translation
    E = end.copy() if end is not None else Ml @ Vector((0, B[nl].length, 0))
    a, b = (K - H).length, (E - K).length
    d = max(abs(a - b) + 1e-3, min(a + b - 1e-3, (target - H).length))
    u = (target - H).normalized()
    pv = pole - H
    v = (pv - u * pv.dot(u))
    if v.length < 1e-5:
        return loc
    v.normalize()
    ca = max(-1.0, min(1.0, (a * a + d * d - b * b) / (2 * a * d)))
    Kn = H + u * a * ca + v * a * math.sqrt(max(0.0, 1 - ca * ca))
    En = H + u * d
    R1 = (K - H).normalized().rotation_difference((Kn - H).normalized()).to_matrix()
    up3 = R1 @ Mu.to_3x3()
    lo_old = R1 @ Ml.to_3x3()
    R2 = (R1 @ (E - K)).normalized().rotation_difference((En - Kn).normalized()).to_matrix()
    lo3 = R2 @ lo_old
    bu, bl = B[nu], B[nl]
    rel = lambda bb: (bb.parent.matrix_local.to_3x3().inverted() @ bb.matrix_local.to_3x3())
    loc = dict(loc)
    loc[nu] = ((mats[bu.parent.name].to_3x3() @ rel(bu)).inverted() @ up3).to_quaternion()
    loc[nl] = ((up3 @ rel(bl)).inverted() @ lo3).to_quaternion()
    return loc


def _fit_advance(F, adv):
    """Aim and scale an inserted advance so it starts where the fighter is and ends where its attack begins."""
    nxt = adv.auto_advance
    live = [s_ for s_ in F.segs if s_.t < adv.t and s_ is not adv]
    if not live:
        return
    prev = max(live, key=lambda s_: s_.t)
    a = prev.pose(adv.t, F._warp, True)[1]
    b = nxt.pose(nxt.t, F._warp, True)[1]
    v = Vector((b.x - a.x, b.y - a.y, 0))
    # moving away from the opponent: back-pedal (retreat) instead of walking off with your back turned
    tgt = getattr(nxt, 'target', None)
    if tgt is not None:
        op = tgt.where_static(adv.t)
        toward = Vector((op.x - a.x, op.y - a.y, 0))
        going_in = not (toward.length > 1e-3 and v.dot(toward) < 0)
        # pick the clip whose own travel (in its normalised space, chest facing -Y) goes the right way
        best = None
        for mv in ('advance', 'retreat'):
            cc = clip(F.arm, mv)
            fwd = -(cc.hpos[-1].y - cc.hpos[0].y)          # > 0: travels the way the chest faces
            if (fwd > 0) == going_in:
                best = cc
        if best is not None and best is not adv.c:
            adv.c = best
            adv.speed = (best.n - 1) / 30.0 / max(0.2, adv.t1 - adv.t)
    c = adv.c
    L = Vector((c.hpos[-1].x - c.hpos[0].x, c.hpos[-1].y - c.hpos[0].y)).length
    if v.length < 1e-3 or L < 1e-3:
        return
    trav = Vector((c.hpos[-1].x - c.hpos[0].x, c.hpos[-1].y - c.hpos[0].y))
    adv.yaw = math.atan2(v.y, v.x) - math.atan2(trav.y, trav.x)
    adv.track = None
    if v.length / L > 1.35:                       # a stride stretched further skates: cover the rest by blending
        pass
    adv.travel = min(1.35, v.length / L)
    adv.off = Vector((a.x, a.y, 0))


class Seg:
    def __init__(self, t, c, yaw, off, speed=1.0, blend=0.15, travel=1.0, i0=0):
        travel = TUNE['travel'].get(c.move, travel)
        blend = max(blend, TUNE['blend_min'].get(c.move, 0.0))
        self.t, self.c, self.yaw, self.off, self.speed, self.blend, self.travel, self.i0 = t, c, yaw, off, speed, blend, travel, i0
        self.t1 = t + (c.n - 1 - i0) / 30.0 / speed
        self.anchored = False
        self.is_attack = False
        self.track = None             # a Fighter: keep facing its opponent while this move plays
        self.target = None            # attacks: who, and when the blow lands (to re-square after it)
        self.auto_advance = None      # footwork inserted to close distance: the attack segment it leads into
        self.t_strike = None
        self._rs_angle = None

    def pose(self, t, warp=None, static=False):
        if self.track is not None and not static:
            yaw = self.track._track_yaw(t, self)
            saved, self.yaw = self.yaw, yaw
            try:
                hr, hp, loc = self.pose(t, warp, static=True)
            finally:
                self.yaw = saved
            # keep the chest on the opponent: take out most of the clip's own turning away from its average
            i = self.i0 + int(round(((warp(t) - warp(self.t)) if warp else (t - self.t)) * 30 * self.speed))
            dy = self.c.cyaw[max(0, min(self.c.n - 1, i))]
            return rotz(-0.65 * dy) @ hr, hp, loc
        if warp is not None:
            i = self.i0 + int(round((warp(t) - warp(self.t)) * 30 * self.speed))
        else:
            i = self.i0 + int(round((t - self.t) * 30 * self.speed))
        hr, hp, loc = self.c.at(i)
        if self.auto_advance is not None:          # footwork: keep the chest on the line of travel/opponent
            hr = rotz(-0.7 * self.c.cyaw[max(0, min(self.c.n - 1, i))]) @ hr
        if self.travel != 1.0:
            hp = Vector((hp.x * self.travel, hp.y * self.travel, hp.z))
        r = rotz(self.yaw)
        return r @ hr, r @ hp + self.off, loc


class Fighter:
    def __init__(self, arm, name=None, fps=30):
        self.arm, self.name, self.fps = arm, name or arm.name, fps
        self.segs = []
        self.hits = []                 # dicts, see hit()
        self.stops = []                # hit-stop times (this fighter's blow connected)
        self.plant = True              # planted-foot IK and catch-up steps
        lb = arm.data.bones.get(PRE + 'LeftLeg')
        if lb is not None and lb.length < 0.1:
            self.plant = False         # stubby legs (the cat): IK on a 5 cm shin flips; feet are paws anyway
        self.strikes = []              # connecting blows, for close_gaps()
        self.guards = []               # (t0, t1) high-guard windows (arm IK)
        # which way local X bends the knee back / lifts the thigh forward on this rig (rest pose, facing -Y)
        self.knee_sign = [1, 1]
        for i, (bn, want_back) in enumerate((('LeftUpLeg', False), ('LeftLeg', True))):
            b = arm.data.bones.get(PRE + bn)
            if b is None:
                continue
            r = b.matrix_local.to_3x3()
            yp = (r @ Quaternion((1, 0, 0), 0.4).to_matrix() @ Vector((0, 1, 0))).y
            ym = (r @ Quaternion((1, 0, 0), -0.4).to_matrix() @ Vector((0, 1, 0))).y
            self.knee_sign[i] = (1 if yp > ym else -1) * (1 if want_back else -1)
        for b in arm.pose.bones:
            b.rotation_mode = 'QUATERNION'

    # ---------------------------------------------------------------- building the timeline
    def play(self, t, move, at=None, face=None, speed=1.0, blend=0.15, travel=None):
        c = clip(self.arm, move)
        if face is None and getattr(self, 'opponent', None) is not None and self.opponent.segs:
            me = self.where(t)[1] if self.segs else Vector((at[0], at[1], 0))
            op = self.opponent.where(t)[1]
            v = Vector((op.x - me.x, op.y - me.y, 0))
            if v.length > 0.05:
                face = dir_yaw(v)
        if at is None or face is None:
            yaw, off = self._continue(t, c)
            if face is not None:
                yaw = face
            if at is not None:
                off = Vector((at[0], at[1], 0))
        else:
            yaw, off = face, Vector((at[0], at[1], 0))
        if travel is None:
            travel = TRAVEL.get(move, 1.0)
        s = Seg(t, c, yaw, off, speed, blend, travel)
        s.anchored = at is None                      # continues from the previous move: moves with it
        if move in TRACK and getattr(self, 'opponent', None) is not None:
            s.track = self                           # stance, footwork, ducks, guards: keep squared up
        self.segs.append(s)
        self.segs.sort(key=lambda s_: s_.t)
        return s

    def then(self, move, speed=1.0, gap=0.0, blend=0.15, travel=None, face=None):
        t = (self.segs[-1].t1 - blend + gap) if self.segs else 0.0
        return self.play(t, move, speed=speed, blend=blend, travel=travel, face=face)

    def _continue(self, t, c):
        """Yaw/offset so the new clip starts where this fighter is at time t."""
        if not self.segs:
            return 0.0, Vector()
        hr, hp, _ = self.pose_at(t)
        yaw = yaw_of(self.arm, hr)
        off = Vector((hp.x, hp.y, 0))
        return yaw, off

    def attack(self, t_strike, move, target, bone='Head', aim=(0, 0, 0), reach=0.0, speed=1.0, blend=0.15,
               power=None, zone=None, blocked=False):
        """Start `move` so that its strike frame lands at t_strike with the striking limb on target's bone."""
        c = clip(self.arm, move)
        t0 = t_strike - c.strike / 30.0 / speed
        i0 = 0
        before = [s_ for s_ in self.segs if s_.t < t_strike]
        if before:                                   # never cut the previous move shorter than 0.3 s: trim the wind-up
            earliest = before[-1].t + 0.3
            if t0 < earliest:
                i0 = min(c.strike - 4, int(math.ceil((earliest - t0) * 30 * speed)))
                t0 += i0 / 30.0 / speed
        thr, thp, tloc = target.where(t_strike)
        tpts = fk(target.arm, *target.final_pose(t_strike)) if blocked else fk(target.arm, thr, thp, tloc)
        if blocked:          # the blow lands on the defender's nearer forearm, at mid-length
            me0 = self.where(t0)[1] if self.segs else thp
            best = None
            for sd in ('Left', 'Right'):
                h_, t_ = tpts[PRE + sd + 'ForeArm']
                mid = (h_ + t_) / 2
                dd = (Vector((mid.x, mid.y)) - Vector((me0.x, me0.y))).length
                if best is None or dd < best[0]:
                    best = (dd, mid, PRE + sd + 'ForeArm')
            tgt = best[1] + Vector(aim)
            best_bone = best[2]
            zone = 'block'
        else:
            tgt = tpts[PRE + bone][0] + Vector(aim)
        # aim at the body's surface, not its bone: back the point off toward the attacker by the target part's
        # capsule radius plus the fist's (or foot's)
        tcaps, mcaps = fit_capsules(target.arm), fit_capsules(self.arm)
        tb = (best_bone if blocked else PRE + bone)
        lb = PRE + c.limb if PRE + c.limb in mcaps else PRE + c.limb.replace('Hand', 'ForeArm').replace('Foot', 'ToeBase')
        rr = tcaps.get(tb, (0.08,))[0] + mcaps.get(lb, (0.06,))[0] * 0.8
        me1 = self.where(t0)[1] if self.segs else thp
        tow = Vector((me1.x - tgt.x, me1.y - tgt.y, 0))
        if tow.length > 1e-4:
            tgt = tgt + tow.normalized() * rr
        # where the limb is, relative to the clip's own root, at the strike frame
        hr, hp, loc = c.at(c.strike)
        tip = limb_tip(self.arm, fk(self.arm, hr, hp, loc), c.limb)
        # facing: turn so the limb's direction from the start point points at the target
        me = self.where(t0)[1] if before else None
        lim = Vector((tip.x - hp.x, tip.y - hp.y))      # fist/foot direction from the hips at the strike frame
        start = Vector((me.x, me.y)) if me is not None else Vector((tgt.x, tgt.y)) - lim
        # the line of attack runs from the attacker to the defender's body (hips), not to the exact target point
        want = Vector((thp.x - start.x, thp.y - start.y))
        if want.length < 0.3 and me is not None:     # on top of each other: keep the attacker's current facing
            fv = facing(self.arm, self.where(t0)[0])
            want = Vector((fv.x, fv.y))
        # aim the strike: turn so the line hips -> fist (or foot) points at the target (boxers stand bladed, so
        # the hips themselves face sideways), then slide so the fist lands on it
        aimv = lim if lim.length > 0.08 else Vector((facing(self.arm, hr).x, facing(self.arm, hr).y))
        yaw = math.atan2(want.y, want.x) - math.atan2(aimv.y, aimv.x)
        r = rotz(yaw)
        tipw = r @ tip
        off = Vector((tgt.x - tipw.x, tgt.y - tipw.y, 0))
        if reach:
            off -= Vector((want.x, want.y, 0)).normalized() * reach
        if me is not None and getattr(self, 'auto_footwork', True):
            st0 = r @ c.hpos[max(0, i0)]
            need = (Vector((off.x + st0.x, off.y + st0.y)) - Vector((me.x, me.y))).length
            pv = before[-1]
            earliest = pv.t + 0.3
            if pv.t_strike is not None:
                earliest = max(earliest, pv.t_strike + 0.2)       # let the previous blow land and recoil first
            for h in self.hits:                                  # and never step in while being hit
                if h['t'] < t0:
                    earliest = max(earliest, h['t'] + 0.4)
            room = t0 - earliest
            if need > 0.22 and room > 0.28:
                ac = clip(self.arm, 'advance')
                dur = min(room, max(0.3, need / 1.4))
                adv = Seg(t0 - dur, ac, 0.0, Vector((me.x, me.y, 0)), (ac.n - 1) / 30.0 / dur, 0.15, 1.0)
                adv.auto_advance = s_next = None
                adv.anchored = True
                self.segs.append(adv)
                self._pending_adv = adv
        if me is not None:                      # stepping in: blend over a time that fits the distance covered
            st = r @ c.hpos[i0]
            step = (Vector((off.x + st.x, off.y + st.y)) - Vector((me.x, me.y))).length
            blend = max(blend, min(0.55, step / 1.8, (c.strike - i0) / 30.0 / speed * 0.85))
            if step > 0.6:
                print('CHOREO WARN %s %s at %.2f: lunges %.2f m in %.2f s (stage them closer)' % (self.name, move, t_strike, step, blend))
        s = Seg(t0, c, yaw, off, speed, blend, TRAVEL.get(move, 1.0), i0)
        s.is_attack = True
        s.target, s.t_strike = target, t_strike
        adv = getattr(self, '_pending_adv', None)
        if adv is not None:
            adv.auto_advance = s
            s.blend = 0.12
            self._pending_adv = None
            _fit_advance(self, adv)
        self.segs.append(s)
        self.segs.sort(key=lambda s_: s_.t)
        FIGHT.append((t_strike, self.name, target.name, move, 'kick' if 'Foot' in c.limb else 'punch', tuple(tgt)))
        # reachability: at the strike frame, does any other part of the attacker sink into the target?
        try:
            sh = r @ hr
            sp = r @ hp + off
            ca, cb = fit_capsules(self.arm), fit_capsules(target.arm)
            pa_, pb_ = fk(self.arm, sh, sp, loc), fk(target.arm, thr, thp, tloc)
            chain = _limb_chain(c.limb)
            deep = (0.0, '')
            for na_, (ra_, a0_, a1_) in ca.items():
                if na_ in chain:
                    continue
                h1, t1_ = pa_[na_]
                for nb_, (rb_, b0_, b1_) in cb.items():
                    h2, t2_ = pb_[nb_]
                    x_, y_ = _seg_seg(h1.lerp(t1_, a0_), h1.lerp(t1_, a1_), h2.lerp(t2_, b0_), h2.lerp(t2_, b1_))
                    pen = ra_ + rb_ - (x_ - y_).length
                    if pen > deep[0]:
                        deep = (pen, '%s into %s' % (na_[len(PRE):], nb_[len(PRE):]))
            if deep[0] > 0.08:
                msg = '%s %s on %s (%s) at %.2f s: unreachable without body contact (%.0f cm: %s) - choose a ' \
                      'longer-reaching move or another target' % (self.name, move, target.name, bone, t_strike,
                                                                  deep[0] * 100, deep[1])
                print('CHOREO ERROR', msg)
                self.design_errors = getattr(self, 'design_errors', []) + [msg]
        except Exception as e_:                    # a check must never break the build
            print('CHOREO reach check skipped:', e_)
        # the blow's travel: the striking limb's velocity just before contact
        hr2, hp2, loc2 = c.at(c.strike - 4)
        tip2 = limb_tip(self.arm, fk(self.arm, hr2, hp2, loc2), c.limb)
        hr3, hp3, loc3 = c.at(c.strike - 1)
        tip3 = limb_tip(self.arm, fk(self.arm, hr3, hp3, loc3), c.limb)
        vel = r @ (tip3 - tip2)                      # the limb's travel over the last frames before contact
        if Vector((vel.x, vel.y)).length < 1e-3:
            vel = Vector((want.x, want.y, 0))
        if power is not None:                       # it connects: the target reacts, this fighter gets a hit-stop
            if zone is None:
                zone = {'Head': 'head', 'Neck': 'head', 'Spine2': 'chest', 'Spine1': 'chest', 'Spine': 'gut',
                        'Hips': 'gut'}.get(bone, 'legs')
            # mostly the limb's direction, but always away from the attacker
            away = Vector((want.x, want.y, 0)).normalized()
            vh = Vector((vel.x, vel.y, 0))
            wv = 0.5 * min(1.0, vh.length / max(1e-6, vel.length))      # kicks travel up: trust the line of attack
            dirv = vh.normalized() * wv + away * (1 - wv) if vh.length > 1e-4 else away
            if dirv.dot(away) < 0.2:                                     # never push the defender toward the attacker
                dirv = away
            dirv = dirv.normalized()
            dirv.z = vel.normalized().z
            # the real line of the blow: from the fist (or foot) at the wind-up to the point it lands on. A short
            # fighter punching a tall one's head drives upward, a tall one striking down drives downward.
            pts_w = fk(self.arm, r @ hr, r @ hp + off, loc)
            base_w, _ = self._limb_base(pts_w, c.limb)
            line = (tgt - base_w)
            if line.length > 1e-4:
                line.normalize()
                lh = Vector((line.x, line.y, 0))
                if lh.length < 0.2 or lh.normalized().dot(away) < 0.2:
                    lh = away.copy() * max(0.2, lh.length)
                dirv = Vector((lh.x, lh.y, 0)).normalized() * math.sqrt(max(0.0, 1 - line.z ** 2))
                dirv.z = max(-0.85, min(0.85, line.z))
            # sideways component of the blow relative to the line of attack: hooks and roundhouses twist the
            # defender, straight punches don't
            lat = away.cross(vh.normalized()).z * min(1.0, vh.length / max(1e-6, vel.length)) if vh.length > 1e-4 else 0
            st = STYLE.get(move, {})
            if 'lat' in st:                             # keep the measured side, use the move's strength
                sgn = (1 if lat >= 0 else -1) if abs(lat) > 0.05 else (1 if 'Right' in c.limb else -1)
                lat = sgn * st['lat']
            if 'up' in st:
                dirv.z = max(dirv.z, st['up'])
            target.hit(t_strike, self, direction=dirv, power=power, zone=zone, contact=tgt, lat=lat)
            self.stops.append(t_strike)
            self.strikes.append({'t': t_strike, 'seg': s, 'target': target, 'limb': c.limb, 'dir': away.copy(),
                                 'bone': best_bone if blocked else PRE + bone, 'aim': Vector(aim), 'depth': 0.0,
                                 'blocked': blocked})
        return s, tgt, vel.normalized()

    def block(self, t, hold=0.55, move='block_high'):
        """Raise a tight guard at t and hold it: the mocap guard for the body, plus arm IK that puts both forearms
        up in front of the face (wrists at brow height, elbows down and in), blending in over 0.12 s."""
        c = clip(self.arm, move)
        speed = max(0.25, min(1.0, (c.n - 1) / 30.0 / hold))
        self.guards.append((t - 0.12, t + hold))
        return self.play(t - 0.15, move, speed=speed, blend=0.15)

    def _guard_w(self, t):
        w = 0.0
        for a, b in self.guards:
            if a - 0.12 < t < b + 0.2:
                wi = min(1.0, (t - (a - 0.12)) / 0.12) if t < a else 1.0
                wo = min(1.0, ((b + 0.2) - t) / 0.2) if t > b else 1.0
                x = max(0.0, min(wi, wo))
                w = max(w, x * x * (3 - 2 * x))
        return w

    def _apply_guard(self, t, hr, hp, loc):
        w = self._guard_w(t)
        if w <= 0.0:
            return loc
        pts = fk(self.arm, hr, hp, loc)
        mats = dict(fk.mats)
        hb = self.arm.data.bones.get(PRE + 'Head')
        if hb is None:
            return loc
        head = pts[PRE + 'Head'][0]
        f = look_dir(self.arm, hr, hp, loc)
        up = Vector((0, 0, 1))
        r = f.cross(up).normalized()
        hl = hb.length
        out = dict(loc)
        for sd, sg in (('Left', -1), ('Right', 1)):
            tgt = head + f * (0.12 + 0.6 * hl) + r * sg * 0.06 + up * (0.25 * hl)
            pole = head + f * 0.25 - up * 0.6 + r * sg * 0.25
            ik = arm_ik(self.arm, out, mats, sd, tgt, pole)
            for bn in (PRE + sd + 'Arm', PRE + sd + 'ForeArm'):
                if bn in ik and bn in out:
                    q0 = out[bn]
                    q1 = ik[bn] if ik[bn].dot(q0) >= 0 else -ik[bn]
                    out[bn] = q0.slerp(q1, w)
            # the IK needs the shoulder's world matrix after the upper arm: recompute for the next side
        return out

    def hit(self, t, from_fighter=None, direction=None, power=1.0, zone='head', contact=None, lat=None):
        """Full-body procedural hit reaction, added on top of whatever the fighter is doing.

        direction: travel of the blow (3D; from the attacker's limb velocity when called from attack()).
        zone: 'head' (snap), 'chest' (rock back), 'gut' (fold over the fist), 'legs' (buckle).
        The underlying motion is interrupted (slowed) for a moment, arms lag and flail, hips twist, knees give."""
        if direction is None and from_fighter is not None:
            a = from_fighter.where(t)[1]
            b = self.where(t)[1]
            direction = Vector((b.x - a.x, b.y - a.y, 0))
        d = Vector(direction)
        dh = Vector((d.x, d.y, 0))
        dh = dh.normalized() if dh.length > 1e-4 else Vector((1, 0, 0))
        up = max(-0.6, min(0.9, d.normalized().z if d.length > 1e-4 else 0.0))
        hr, hp, loc = self.where(t)
        f = facing(self.arm, hr)
        lateral = f.cross(dh).z if lat is None else -lat * 1.0   # sign: + twists the fighter to their left
        self.hits.append({'t': t, 'd': dh, 'up': up, 'p': power, 'zone': zone, 'lat': lateral, 'face': f})
        FIGHT.append((t, from_fighter.name if from_fighter else '?', self.name, 'hit', zone,
                      tuple(contact) if contact is not None else tuple(hp)))

    def react(self, t, move, direction=None, from_fighter=None, speed=1.0):
        """Play a mocap reaction (fall, stumble) turned so the body goes along `direction`."""
        if direction is None and from_fighter is not None:
            a = from_fighter.where(t)[1]
            b = self.where(t)[1]
            direction = Vector((b.x - a.x, b.y - a.y, 0)).normalized()
        c = clip(self.arm, move)
        hr, hp, _ = self.pose_at(t)          # not where(): the hits' push is added on top of every segment
        # the clip's own travel direction (start -> end) is aligned with the blow
        travel = c.hpos[-1] - c.hpos[0]
        if direction is not None and Vector((travel.x, travel.y)).length > 0.05:
            yaw = math.atan2(direction.y, direction.x) - math.atan2(travel.y, travel.x)
        else:
            yaw = yaw_of(self.arm, hr)
        s = Seg(t, c, yaw, Vector((hp.x, hp.y, 0)), speed, 0.18, TRAVEL.get(move, 1.0))
        s.anchored = True
        self.segs.append(s)
        self.segs.sort(key=lambda s_: s_.t)
        FIGHT.append((t, from_fighter.name if from_fighter else '?', self.name, move, 'fall', tuple(hp)))
        return s

    # ---------------------------------------------------------------- evaluation
    def _track_yaw(self, t, seg):
        """Yaw that keeps this move squared up to the opponent (averaged over +-0.1 s so it turns smoothly)."""
        op = self.opponent
        acc = Vector()
        for dt in (-0.1, 0.0, 0.1):
            tt = max(seg.t, t + dt)
            me = seg.pose(tt, None, static=True)[1] + self._hit_offsets(tt)[0] + self._sep(tt)
            ohp = op.where_static(tt)
            v = Vector((ohp.x - me.x, ohp.y - me.y, 0))
            if v.length > 1e-4:
                acc += v.normalized()
        if acc.length < 1e-4:
            return seg.yaw
        return dir_yaw(acc)

    def pose_at(self, t, static=False):
        """Blended pose (hips world rot, hips pos, local quats) at time t, without hit reactions."""
        live = [s for s in self.segs if s.t <= t]
        if not live:
            s = self.segs[0]
            return s.pose(s.t, self._warp, static)
        cur = live[-1]
        hr, hp, loc = cur.pose(t, self._warp, static)
        if not static:
            hr = self._resquare(cur, t, hr, hp, loc)
        if len(live) > 1 and t - cur.t < cur.blend:
            prev = live[-2]
            w = (t - cur.t) / cur.blend
            w = w * w * (3 - 2 * w)
            phr, php, ploc = prev.pose(t, self._warp, static)          # (the clip holds its last frame itself)
            if not static:
                phr = self._resquare(prev, t, phr, php, ploc)
            qa_, qb_ = phr.to_quaternion(), hr.to_quaternion()
            if qa_.dot(qb_) < 0:
                qb_.negate()
            hr = qa_.slerp(qb_, w).to_matrix()
            hp = php.lerp(hp, w)
            nl = {}
            for k, q in loc.items():
                q0 = ploc.get(k, Quaternion())
                nl[k] = q0.slerp(q if q0.dot(q) >= 0 else -q, w)
            loc = nl
        return hr, hp, loc

    def _resquare(self, seg, t, hr, hp, loc):
        """After a blow lands, turn the body back square to the target (in place, about the hips) over 0.35 s.
        The angle is measured once, on the move's landing pose (mid-air chest directions flip), then eased in."""
        if seg is None or seg.target is None or seg.t_strike is None or t < seg.t_strike + 0.1:
            return hr
        w = min(1.0, (t - seg.t_strike - 0.1) / 0.35)
        w = w * w * (3 - 2 * w)
        if getattr(seg, '_rs_angle', None) is None:
            tl = max(seg.t_strike + 0.12, seg.t1 - 0.02)
            lhr, lhp, lloc = seg.pose(tl, self._warp, True)
            ohp = seg.target.where_static(tl)
            me = lhp + self._hit_offsets(tl)[0] + self._sep(tl)
            v = Vector((ohp.x - me.x, ohp.y - me.y, 0))
            c = chest_dir(self.arm, lhr, lhp, lloc)
            if v.length < 0.05:
                seg._rs_angle = 0.0
            else:
                d = math.atan2(v.y, v.x) - math.atan2(c.y, c.x)
                seg._rs_angle = (d + math.pi) % (2 * math.pi) - math.pi
        return rotz(seg._rs_angle * w) @ hr

    def where_static(self, t):
        """Where the body really is (pushes and spacing included), without tracking or re-squaring: safe to call
        from another fighter's facing logic."""
        hr, hp, loc = self.pose_at(t, static=True)
        push, _, _ = self._hit_offsets(t)
        return hp + push + self._sep(t)

    def where(self, t):
        """pose_at plus the push of hits already taken (where the body really is)."""
        hr, hp, loc = self.pose_at(t)
        push, _, _ = self._hit_offsets(t)
        return hr, hp + push, loc

    def _sep(self, t):
        sep = getattr(self, 'sep', None)
        if not sep:
            return Vector()
        f = t * 30.0
        i = int(math.floor(f))
        a = sep.get(i, Vector()); b = sep.get(i + 1, Vector())
        return a.lerp(b, f - i)

    ZONES = {   # spine-chain pitch weights (positive: away from the blow; negative: folds toward it)
        'head': (('Spine', 0.10), ('Spine1', 0.15), ('Spine2', 0.25), ('Neck', 0.55), ('Head', 1.0)),
        'chest': (('Spine', 0.30), ('Spine1', 0.45), ('Spine2', 0.55), ('Neck', 0.30), ('Head', 0.45)),
        'gut': (('Spine', -0.6), ('Spine1', -0.8), ('Spine2', -0.6), ('Neck', -0.3), ('Head', 0.4)),
        'legs': (('Spine', -0.1), ('Spine1', -0.1), ('Spine2', 0.05), ('Neck', 0.1), ('Head', 0.2)),
        'block': (('Spine', 0.08), ('Spine1', 0.12), ('Spine2', 0.18), ('Neck', 0.15), ('Head', 0.2)),
    }

    @staticmethod
    def _snap(dt, k=6.5, w=13.0):
        """Impact envelope: 2-frame rise, overshoot, damped settle."""
        if dt < 0:
            return 0.0
        return (1 - math.exp(-dt * 18)) * math.exp(-dt * k) * math.cos(dt * w)

    @staticmethod
    def _slow(dt, rise=22.0, decay=3.2):
        if dt < 0:
            return 0.0
        return (1 - math.exp(-dt * rise)) * math.exp(-dt * decay)

    def _hit_offsets(self, t):
        """(root push, {bone: extra world rotation}, {bone: extra local rotation}) from all hits so far."""
        push = Vector()
        rots, lrots = {}, {}

        def add(store, bn, q):
            store[bn] = q @ store.get(bn, Quaternion())

        Z = Vector((0, 0, 1))
        for h in self.hits:
            dt = t - h['t']
            p, d, zone = h['p'], h['d'], h['zone']
            kpush = 0.32 * p * (1.15 if zone == 'gut' else 0.9 if zone == 'head' else 0.45 if zone == 'block' else 1.0)
            if dt < 0:
                continue
            if dt > 2.5:
                push += d * kpush
                continue
            # body driven back (more for body shots), with a small hop or drop
            push += d * kpush * (1 - math.exp(-dt * 8))
            push.z += (0.05 * h['up'] * p) * self._slow(dt, 30, 6) - 0.07 * p * self._slow(dt, 18, 5)
            axis = Z.cross(d).normalized()
            env = self._snap(dt)
            pitch = math.radians(34) * p
            for bn, k in self.ZONES[zone]:
                ang = pitch * k * env
                if bn in ('Neck', 'Head') and h['up'] > 0.2:            # rising blow: chin lifts
                    ang += math.radians(28) * p * h['up'] * env
                if h['up'] < -0.2:                                       # blow driving down: head and chest go down
                    ang -= math.radians(30) * p * (-h['up']) * env * (1.0 if bn in ('Neck', 'Head') else 0.5)
                add(rots, bn, Quaternion(axis, ang))
            if h['up'] < -0.2:
                push.z -= 0.06 * p * (-h['up']) * self._slow(dt, 16, 4)
            # hooks and side kicks: twist the chain and the hips with the blow
            tw = math.radians(28) * p * h['lat']
            for bn, k in (('Hips', 0.25), ('Spine1', 0.2), ('Spine2', 0.3), ('Neck', 0.4), ('Head', 0.7)):
                add(rots, bn, Quaternion(Z, tw * k * self._snap(dt, 6.0, 11.0)))
            # arms: inertia (they trail the torso's whip, then catch up) and a flail on big hits
            lag = 0.07
            whip = pitch * (self._snap(dt) - self._snap(dt - lag)) * (1.0 if zone != 'gut' else -0.8)
            flail = 0.0 if zone == 'block' else math.radians(40) * max(0.0, p - 0.55) * self._slow(dt, 18, 3.8)
            right = h['face'].cross(Z).normalized()          # the fighter's right
            for sd, sgn in (('Left', -1), ('Right', 1)):
                outv = right * sgn
                add(rots, sd + 'Arm', Quaternion(axis, -whip * 0.8))
                add(rots, sd + 'ForeArm', Quaternion(axis, -whip * 0.45))
                # flail: the arm swings out and up, the side the blow travels toward swings more
                bias = 1.0 + 0.6 * (sgn * -h['lat'])
                add(rots, sd + 'Arm', Quaternion(outv.cross(Z).normalized(), -flail * bias))
                add(rots, sd + 'Shoulder', Quaternion(outv.cross(Z).normalized(), -flail * 0.25 * bias))
                add(rots, sd + 'ForeArm', Quaternion(outv.cross(Z).normalized(), -flail * 0.35 * bias))
            # legs: knees give, more for body shots and leg kicks
            kb = math.radians(26) * p * (1.4 if zone in ('gut', 'legs') else 1.0) * self._slow(dt, 20, 4.5) * \
                (1.0 + max(0.0, -h['up']))
            for sd in ('Left', 'Right'):
                add(lrots, sd + 'UpLeg', Quaternion((1, 0, 0), self.knee_sign[0] * kb * 0.6))
                add(lrots, sd + 'Leg', Quaternion((1, 0, 0), self.knee_sign[1] * kb))
        return push, rots, lrots

    def _warp(self, t):
        """Local clip time: a hit interrupts the current move (it nearly stops for ~0.25 s), an attacker's
        contact gets a 2-frame hit-stop."""
        w = t
        for h in self.hits:
            dt = t - h['t']
            if dt > 0:
                hold = 0.22 + 0.12 * h['p']
                w -= 0.75 * min(dt, hold)
        for ts in self.stops:
            dt = t - ts
            if dt > 0:
                w -= 0.9 * min(dt, 0.07)
        return w

    def _aim_center(self, st):
        """Centre of the body part a blow is aimed at (head centre, belly, forearm middle), world space."""
        pts = fk(st['target'].arm, *self._target_pose(st))
        h_, t_ = pts[st['bone']]
        return (h_ + t_) / 2 + st['aim']

    def _target_pose(self, st):
        """The target exactly as it will render at the strike frame (facing, re-squaring, hits, spacing)."""
        return st['target'].final_pose(st['t'], strike_ik=False)

    def _target_bone_matrix(self, st):
        fk(st['target'].arm, *self._target_pose(st))
        return fk.mats[st['bone']].copy()

    def _strike_point(self, st):
        if st.get('surface_local') is not None:        # measured on the real skin, carried by the target's bone
            return self._target_bone_matrix(st) @ st['surface_local'] + st.get('line', st['dir']) * st['depth']
        """Where a blow lands, in world space: the target part's surface (bone point backed off toward the attacker
        by its capsule radius), plus the mesh-measured correction 'depth' along the blow's line."""
        T = st['target']
        pts = fk(T.arm, *self._target_pose(st))                           # exactly as it renders
        b = st['bone']
        if st.get('blocked'):
            h_, t_ = pts[b]
            p = (h_ + t_) / 2 + st['aim']
        else:
            p = pts[b][0] + st['aim']
        me = self.where_static(st['t'])
        tow = Vector((me.x - p.x, me.y - p.y, 0))
        r = fit_capsules(T.arm).get(b, (0.08,))[0] / max(1e-6, TUNE['radius_scale'])
        if tow.length > 1e-4:
            p = p + tow.normalized() * r
        return p + st.get('line', st['dir']) * st['depth']

    def _limb_base(self, pts, limb):
        """Shoulder (top of the upper arm) or hip joint of the striking limb, and the limb's full length."""
        side = 'Left' if limb.startswith('Left') else 'Right'
        if 'Hand' in limb:
            chain = [PRE + side + n for n in ('Arm', 'ForeArm', 'Hand')]
        else:
            chain = [PRE + side + n for n in ('UpLeg', 'Leg', 'Foot', 'ToeBase')]
        chain = [c for c in chain if c in pts]
        base = pts[chain[0]][0]
        L = sum((pts[c][1] - pts[c][0]).length for c in chain)
        kn = knuckle(self.arm, limb)
        if kn is not None:      # real reach: from the shoulder / hip joint to the skinned knuckle / toe at rest
            L = min(L, (kn[0][0] - self.arm.data.bones[chain[0]].head_local).length)
        return base, L

    def _blow_line(self, st, spts):
        """The line a blow travels: from the shoulder (or hip) to the target. Rises when the target is higher,
        falls when it is lower, which is what the reaction follows."""
        base, _ = self._limb_base(spts, st['limb'])
        st_ = dict(st); st_['depth'] = 0.0; st_['line'] = st['dir']
        P0 = self._strike_point(st_)
        v = P0 - base
        return v.normalized() if v.length > 1e-4 else st['dir']

    def _tip_and_root(self, pts, limb):
        """(striking tip, chain end the IK moves: wrist or ankle). The tip is the real skinned knuckle / toe point
        when the mesh has one (fk.mats must hold the same pose as pts)."""
        kn = knuckle(self.arm, limb)
        if kn is not None:
            tip = lbs(self.arm, fk.mats, kn[0][0], kn[0][1])
            end = pts[PRE + limb.replace('Hand', 'ForeArm')][1] if 'Hand' in limb else pts[PRE + limb][0]
            return tip, end
        tip = limb_tip(self.arm, pts, limb)
        if 'Hand' in limb:
            end = pts[PRE + limb.replace('Hand', 'ForeArm')][1]
        else:
            end = pts[PRE + limb][0]
        return tip, end

    def _strike_ik(self, t, hr, hp, loc):
        """Bend each blow onto its target: the fist or foot is carried, over the wind-up, from where the mocap
        put it to the exact point it lands on (rising or falling as the heights require), held through impact,
        then released. Arm or leg two-bone IK; the elbow / knee stays in its own plane."""
        for st in self.strikes:
            dt = t - st['t']
            if dt < -0.26 or dt > 0.4:
                continue
            if dt < 0:
                u = (dt + 0.26) / 0.26
            elif dt < 0.1:
                u = 1.0
            else:
                u = max(0.0, 1 - (dt - 0.1) / 0.3)
            w = u * u * (3 - 2 * u)
            if w <= 1e-3:
                continue
            if st.get('_cache_t') != t:          # (no stale caches: spacing and placement move things between bakes)
                shr, shp, sloc = self.final_pose(st['t'], strike_ik=False)
                spts = fk(self.arm, shr, shp, sloc)
                st['_e_s'] = self._tip_and_root(spts, st['limb'])[0]
                st['line'] = self._blow_line(st, spts)
                st['_P'] = self._strike_point(st)
                st['_cache_t'] = t
            pts = fk(self.arm, hr, hp, loc)
            tip0, end0 = self._tip_and_root(pts, st['limb'])          # (fk.mats is this pose)
            want_tip = tip0 + (st['_P'] - st['_e_s']) * w
            limb = st['limb']
            side = 'Left' if limb.startswith('Left') else 'Right'
            kn = knuckle(self.arm, limb)
            if 'Hand' in limb:      # a puncher leans in: spine and collarbone join the reach (within limits)
                names = ('Spine1', 'Spine2', side + 'Shoulder', side + 'Arm', side + 'ForeArm', side + 'Hand')
            else:
                names = (side + 'UpLeg', side + 'Leg', side + 'Foot')
            chain = [PRE + n for n in names if PRE + n in self.arm.data.bones]
            if kn is not None:
                loc = ccd_reach(self.arm, hr, hp, loc, chain, kn[0][0], kn[0][1], want_tip)
            else:
                fk(self.arm, hr, hp, loc)
                mats = dict(fk.mats)
                if 'Hand' in limb:
                    elbow = mats[PRE + side + 'ForeArm'].translation
                    sh = mats[PRE + side + 'Arm'].translation
                    loc = arm_ik(self.arm, loc, mats, side, want_tip, elbow + (elbow - (sh + want_tip) / 2) * 2.0,
                                 end=tip0)
                else:
                    loc = leg_ik(self.arm, hr, loc, mats, {side: want_tip}, ends={side: tip0}, keep_foot=False)
        return loc

    def final_pose(self, t, strike_ik=True):
        """The pose as it will be baked (mocap + hits + spacing), minus foot IK: for contact tests."""
        hr, hp, loc = self.pose_at(t)
        push, extra, lextra = self._hit_offsets(t)
        hp = hp + push + self._sep(t)
        if lextra:
            loc = dict(loc)
            for bn, lq in lextra.items():
                if PRE + bn in loc:
                    loc[PRE + bn] = loc[PRE + bn] @ lq
        extra = dict(extra)
        if 'Hips' in extra:
            hr = extra.pop('Hips').to_matrix() @ hr
        if extra:
            bones = self.arm.data.bones
            poses = {}
            for b in bones:
                if b.parent is None:
                    poses[b.name] = hr
                else:
                    lq = loc.get(b.name, Quaternion())
                    poses[b.name] = poses[b.parent.name] @ (b.parent.matrix_local.to_3x3().inverted() @ b.matrix_local.to_3x3()) @ lq.to_matrix()
            loc = dict(loc)
            for bn, eq in extra.items():
                name = PRE + bn
                if name in poses and name in loc:
                    P = poses[name]
                    loc[name] = loc[name] @ (P.inverted() @ eq.to_matrix() @ P).to_quaternion()
        loc = self._apply_guard(t, hr, hp, loc)
        loc = limit_pose(self.arm, loc)
        if strike_ik and self.strikes:
            loc = self._strike_ik(t, hr, hp, loc)
        return hr, hp, loc

    # ---------------------------------------------------------------- feet
    STEP_AT = 0.16          # m a planted foot may lag the body before it steps
    STEP_T = 0.17           # s per step
    LIFT = 0.06             # m foot lift at mid-step

    def _feet(self, t, hr, hp, loc, o, st, oz=0.0):
        """Foot contact: a foot that is down stays exactly where it landed (two-bone leg IK), whatever the body does
        (moves joining, pushes, spacing, turning to face the opponent). When the body has moved too far from a
        planted foot, it takes a quick step (lift and place). When the mocap lifts a foot, it is released smoothly."""
        arm = self.arm
        fk(arm, hr, hp, loc)
        mats = dict(fk.mats)
        targets = {}
        # acrobatics: with the torso sideways or upside down (flips, cartwheels, rolls, falls) an ankle near the
        # floor is not a planted foot - locking it twists the leg through itself. Plant feet only when upright.
        upright = True
        if PRE + 'Hips' in mats and PRE + 'Spine2' in mats:
            ax = mats[PRE + 'Spine2'].translation - mats[PRE + 'Hips'].translation
            upright = ax.length < 1e-6 or ax.normalized().z > 0.64
        for sd in ('Left', 'Right'):
            fb = PRE + sd + 'Foot'
            if fb not in mats or PRE + sd + 'UpLeg' not in mats or PRE + sd + 'Leg' not in mats:
                return loc
            ank = mats[fb].translation.copy()
            S = st.setdefault(sd, {'lock': None, 'step': None, 'rel': None, 'dn': 0, 'pz': None})
            # hysteresis: plant only after 2 frames low and (nearly) still; release only when clearly lifted. A
            # sweeping kick foot dipping near the floor for one frame used to lock/unlock and snap the leg 60-80 deg
            h0 = arm.data.bones[fb].head_local.z
            vz = 0.0 if S['pz'] is None else abs(ank.z - S['pz']) * self.fps
            S['pz'] = ank.z
            if S['lock'] is not None:
                down = upright and ank.z < h0 + 0.07
            else:
                low = upright and ank.z < h0 + 0.045 and vz < 0.8
                S['dn'] = S['dn'] + 1 if low else 0
                down = S['dn'] >= 2
            other = st.get('Right' if sd == 'Left' else 'Left')
            lift = 0.0
            if down:
                if S['lock'] is None:
                    S['lock'] = ank.copy()
                    S['rel'] = None
                if S['step'] is not None:
                    ts, a_, b_ = S['step']
                    u = (t - ts) / self.STEP_T
                    if u >= 1:
                        S['lock'] = b_.copy(); S['step'] = None
                    else:
                        w = u * u * (3 - 2 * u)
                        S['lock'] = a_.lerp(b_, w)
                        lift = self.LIFT * math.sin(math.pi * u)
                gap = Vector((ank.x - S['lock'].x, ank.y - S['lock'].y, 0))
                if S['step'] is None and gap.length > TUNE['step_at'] and not (other and other.get('step')):
                    dst = Vector((ank.x, ank.y, ank.z)) + gap.normalized() * 0.04
                    S['step'] = (t, S['lock'].copy(), dst)
                tgt = Vector((S['lock'].x, S['lock'].y, ank.z + lift))
            else:
                if S['lock'] is not None:
                    S['rel'] = (t, S['lock'].copy())
                    S['lock'] = None; S['step'] = None
                tgt = None                     # a free leg keeps its animation: IK onto its own ankle sits at the
                if S['rel'] is not None:       # straight-leg singularity and flips the knee (60-80 deg pops in kicks)
                    u = (t - S['rel'][0]) / 0.12
                    if u < 1:
                        w = u * u * (3 - 2 * u)
                        p0 = S['rel'][1]
                        tgt = Vector((p0.x, p0.y, ank.z)).lerp(ank, w)
                    else:
                        S['rel'] = None
            if tgt is not None:
                targets[sd] = tgt
        if not targets:
            return loc
        return leg_ik(arm, hr, loc, mats, targets)

    # ---------------------------------------------------------------- baking
    def bake(self, t0, t1, action_name=None):
        import bpy
        act = bpy.data.actions.new(action_name or (self.name + ':fight'))
        arm = self.arm
        bones = arm.data.bones
        hb = bones[PRE + 'Hips']
        fcs = {}

        def put(path, i, grp, f, v):
            key = (path, i)
            if key not in fcs:
                fcs[key] = act.fcurves.new(path, index=i, action_group=grp)
            fcs[key].keyframe_points.insert(f, v, options={'FAST'})

        prev = {}
        feet_state = {}
        f0, f1 = int(round(t0 * 30)), int(round(t1 * 30))
        for fr in range(f0, f1 + 1):
            t = fr / 30.0
            hr, hp, loc = self.pose_at(t)
            push, extra, lextra = self._hit_offsets(t)
            hp = hp + push + self._sep(t)
            if lextra:
                loc = dict(loc)
                for bn, lq in lextra.items():
                    if PRE + bn in loc:
                        loc[PRE + bn] = loc[PRE + bn] @ lq
            if PRE + 'Hips' in [PRE + k for k in extra] and 'Hips' in extra:
                hr = extra.pop('Hips').to_matrix() @ hr
            # hips: world rotation -> basis
            q = (hb.matrix_local.to_3x3().inverted() @ hr).to_quaternion()
            vals = {hb.name: q}
            # extra world rotations on the spine chain: convert to local by conjugating with the bone's pose frame
            if extra:
                poses = {}
                for b in bones:
                    if b.parent is None:
                        poses[b.name] = hr
                    else:
                        lq = loc.get(b.name, Quaternion())
                        poses[b.name] = poses[b.parent.name] @ (b.parent.matrix_local.to_3x3().inverted() @ b.matrix_local.to_3x3()) @ lq.to_matrix()
                for bn, eq in extra.items():
                    name = PRE + bn
                    if name not in poses or name not in loc:
                        continue
                    P = poses[name]
                    loc = dict(loc)
                    loc[name] = loc[name] @ (P.inverted() @ eq.to_matrix() @ P).to_quaternion()
            # feet: the root was moved by pushes and spacing, the mocap feet were not. Planted feet stay where they
            # are (leg IK) and when the body has drifted too far the fighter takes a quick step to catch up.
            live_ = [s_ for s_ in self.segs if s_.t <= t]
            mv_ = live_[-1].c.move if live_ else ''
            grounded_body = mv_ in ('fall_back', 'fall_face', 'flip_fall', 'twist_fall', 'getup_back', 'getup_face',
                                    'dive_roll', 'backflip', 'side_flip', 'cartwheel_flip')
            low_hips = hp.z < 0.6 * self.arm.data.bones[PRE + 'Hips'].head_local.z
            want_ik = 1.0 if (self.plant and not grounded_body and not low_hips) else 0.0
            ikw = feet_state.get('_w', want_ik)
            step_w = 1.0 / (0.15 * 30)                 # foot contact fades in/out over 0.15 s, never snaps
            ikw = min(want_ik, ikw + step_w) if want_ik > ikw else max(want_ik, ikw - step_w)
            if self.plant and ikw > 1e-3:
                o = push + self._sep(t)
                o = Vector((o.x, o.y, 0))
                st_ = {k_: v_ for k_, v_ in feet_state.items() if k_ != '_w'}
                ik = self._feet(t, hr, hp, loc, o, st_, push.z)
                feet_state.update(st_)
                if ikw < 1.0:
                    loc = {k_: (loc[k_].slerp(q_ if loc[k_].dot(q_) >= 0 else -q_, ikw) if k_ in loc else q_)
                           for k_, q_ in ik.items()}
                else:
                    loc = ik
            elif want_ik == 0.0:
                for k_ in [k_ for k_ in feet_state if k_ != '_w']:
                    del feet_state[k_]                 # re-plant from scratch when they stand up again
            feet_state['_w'] = ikw
            loc = self._apply_guard(t, hr, hp, loc)
            loc = limit_pose(self.arm, loc)
            if self.strikes:
                loc = self._strike_ik(t, hr, hp, loc)
            for k, v in loc.items():
                vals[k] = v
            for k, v in vals.items():
                if k in prev and prev[k].dot(v) < 0:
                    v = -v
                prev[k] = v
                path = 'pose.bones["%s"].rotation_quaternion' % k
                for i in range(4):
                    put(path, i, k, fr + 1, v[i])
            lw = hb.matrix_local.to_3x3().inverted() @ (hp - hb.head_local)
            for i in range(3):
                put('pose.bones["%s"].location' % hb.name, i, hb.name, fr + 1, lw[i])
        for c in act.fcurves:
            c.update()
        arm.animation_data_create()
        return act


def _smooth_corr(raw, f0, f1, k=6):
    """Spacing corrections as smooth curves: a max filter (so the smoothed curve still covers every frame that
    needed it) followed by a triangle blur. Never passes a raw single-frame spike through."""
    dil = {}
    for fr in range(f0 - k, f1 + k + 1):
        best = None
        for j in range(-k // 2, k // 2 + 1):
            v = raw.get(fr + j)
            if v is not None:
                v = Vector((v[0], v[1], 0.0))
            if v is not None and (best is None or v.length > best.length):
                best = v
        if best is not None:
            dil[fr] = best
    out = {}
    for fr in range(f0, f1 + 1):
        acc, ws = Vector(), 0.0
        for j in range(-k, k + 1):
            w = 1 - abs(j) / (k + 1)
            acc += dil.get(fr + j, Vector()) * w
            ws += w
        v = acc / ws
        if v.length > 1e-6:
            out[fr] = Vector((v.x, v.y, 0))
    return out


def separate(fighters, t0, t1, min_d=0.55, radius=None, iters=3, head_r=None):
    """Keep fighters' bodies apart: where two hips come closer than (r_a + r_b), push both apart, then smooth the
    correction over +-0.25 s so it reads as footwork, not a jump. Stores fighter.sep {frame: Vector}."""
    radius = radius or {}
    head_r = head_r or {}
    f0, f1 = int(t0 * 30), int(t1 * 30)
    for F in fighters:
        F.sep = {}
    for _ in range(iters):
        raw = {F: {} for F in fighters}
        side = {}
        for fr in range(f0, f1 + 1):
            t = fr / 30.0
            pos = {}
            for F in fighters:
                hr, hp, loc = F.pose_at(t)
                push, _, _ = F._hit_offsets(t)
                o = push + F._sep(t)
                hh = fk(F.arm, hr, hp, loc)[PRE + 'Head']
                hd = (hh[0] + hh[1]) / 2 + o
                p = hp + o
                pos[F] = (Vector((p.x, p.y)), Vector((hd.x, hd.y)))
            for i, A in enumerate(fighters):
                for B in fighters[i + 1:]:
                    # whichever is closer relative to its limit: hips (bodies) or heads (bags, hair, hats)
                    dh = pos[B][0] - pos[A][0]
                    dd = pos[B][1] - pos[A][1]
                    nh = radius.get(A.name, min_d / 2) + radius.get(B.name, min_d / 2)
                    nd = head_r.get(A.name, 0.2) + head_r.get(B.name, 0.2)
                    if dd.length - nd < dh.length - nh:
                        d, need = dd, nd
                    else:
                        d, need = dh, nh
                    key = (A.name, B.name)
                    if d.length >= need or key not in side:
                        side[key] = d.normalized() if d.length > 1e-4 else Vector((1, 0))
                    if d.length < need:
                        n = side[key]                # keep each fighter on its own side: never push them through
                        d = n * max(0.0, d.dot(n))
                        corr = (need - d.length) / 2
                        raw[A][fr] = raw[A].get(fr, Vector((0, 0))) - n * corr
                        raw[B][fr] = raw[B].get(fr, Vector((0, 0))) + n * corr
        for F in fighters:
            for fr, v in _smooth_corr(raw[F], f0, f1, 7).items():
                F.sep[fr] = F.sep.get(fr, Vector()) + v


# ---------------------------------------------------------------- body capsules and contact
CAPS = {}
# radius caps: tails, capes and skirts are skinned to hips and thighs; the body inside them is much thinner
CAP_MAX = {'Hips': 0.22, 'UpLeg': 0.14, 'Leg': 0.12, 'Spine': 0.24, 'Spine1': 0.24, 'Spine2': 0.24, 'Shoulder': 0.16,
           'Neck': 0.12, 'Head': 0.42, 'Arm': 0.1, 'ForeArm': 0.08, 'Hand': 0.07, 'Foot': 0.1, 'ToeBase': 0.09}
DEFAULT_R = {'ForeArm': 0.065, 'Arm': 0.08, 'Leg': 0.1, 'UpLeg': 0.12, 'Hand': 0.055, 'Spine1': 0.18, 'Neck': 0.08}


def fit_capsules(arm, pct=0.7):
    """One capsule per bone, fitted to the character's own skin (rest pose): vertices are assigned to the bone
    that moves them most; the capsule runs along the bone axis over the span those vertices cover (5th-95th
    percentile), and its radius holds 70 % of them. Stray far vertices (a cat's tail on the hips) are ignored.
    -> {bone: (radius, u0, u1)} with u along the bone (0 = head, 1 = tail)."""
    if arm.name in CAPS:
        return CAPS[arm.name]
    import numpy as np
    inv = arm.matrix_world.inverted()
    bones = arm.data.bones
    data = {b.name: [] for b in bones}
    for ob in arm.children_recursive:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        names = {g.index: g.name for g in ob.vertex_groups}
        mw = inv @ ob.matrix_world
        for v in ob.data.vertices:
            if not v.groups:
                continue
            g = max(v.groups, key=lambda g_: g_.weight)
            bn = names.get(g.group)
            if bn not in data or g.weight < 0.3:
                continue
            bb = bones[bn]
            p = mw @ v.co
            a_, c_ = bb.head_local, bb.tail_local
            ab = c_ - a_
            L2 = max(1e-9, ab.dot(ab))
            u = (p - a_).dot(ab) / L2
            if u < -0.6 or u > 1.6:
                continue
            q = a_ + ab * u
            data[bn].append(((p - q).length, u))
    caps = {}
    for b in bones:
        d = data[b.name]
        if len(d) < 8:
            continue
        dist = np.array([x[0] for x in d]); us = np.array([x[1] for x in d])
        med = np.percentile(dist, 50)
        keep = dist < med * 2.5 + 0.02                       # drop strays (tails, long hair, capes)
        # heads carry boxes, bowls of hair and helmets: fit them to their full outline, not the average
        hp_ = 97 if b.name.endswith('Head') else pct * 100
        r = float(np.percentile(dist if b.name.endswith('Head') else dist[keep], hp_))
        u0, u1 = float(np.percentile(us[keep], 5)), float(np.percentile(us[keep], 95))
        caps[b.name] = (min(r, CAP_MAX.get(b.name[len(PRE):].replace('Left', '').replace('Right', ''), 0.28)) * TUNE['radius_scale'], u0, u1)
    # limbs whose skin is weighted elsewhere still need a capsule (blocks land on forearms)
    for b in bones:
        base = b.name[len(PRE):].replace('Left', '').replace('Right', '')
        if b.name not in caps and base in ('ForeArm', 'Arm', 'Leg', 'UpLeg', 'Hand', 'Spine1', 'Neck'):
            caps[b.name] = (DEFAULT_R.get(base, 0.07), 0.0, 1.0)
    CAPS[arm.name] = caps
    return caps


def _seg_seg(p1, q1, p2, q2):
    """Closest points between segments p1q1 and p2q2."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1.dot(d1), d2.dot(d2), d2.dot(r)
    if a < 1e-9 and e < 1e-9:
        return p1, p2
    if a < 1e-9:
        s, t = 0.0, max(0.0, min(1.0, f / e))
    else:
        c = d1.dot(r)
        if e < 1e-9:
            t, s = 0.0, max(0.0, min(1.0, -c / a))
        else:
            b = d1.dot(d2)
            den = a * e - b * b
            s = max(0.0, min(1.0, (b * f - c * e) / den)) if den > 1e-9 else 0.0
            t = (b * s + f) / e
            if t < 0:
                t, s = 0.0, max(0.0, min(1.0, -c / a))
            elif t > 1:
                t, s = 1.0, max(0.0, min(1.0, (b - c) / a))
    return p1 + d1 * s, p2 + d2 * t


def _limb_chain(limb):
    if 'Hand' in limb:
        sd = limb.replace('Hand', '')
        return {PRE + sd + 'Hand', PRE + sd + 'ForeArm'}
    sd = limb.replace('Foot', '')
    return {PRE + sd + 'Foot', PRE + sd + 'ToeBase', PRE + sd + 'Leg'}


def overlap(A, B, t, skip_a=(), skip_b=()):
    """Deepest capsule overlap between two fighters at time t (final pose incl. hits and spacing):
    (depth m, horizontal unit vector to move A away from B, bone of A, bone of B)."""
    ca, cb = fit_capsules(A.arm), fit_capsules(B.arm)
    pa, pb = fk(A.arm, *A.final_pose(t)), fk(B.arm, *B.final_pose(t))
    best = (0.0, Vector(), None, None)
    for na, (ra, a0, a1) in ca.items():
        if na in skip_a:
            continue
        h_, t_ = pa[na]
        ha, ta = h_.lerp(t_, a0), h_.lerp(t_, a1)
        for nb, (rb, b0, b1) in cb.items():
            g_, s_ = pb[nb]
            hb, tb = g_.lerp(s_, b0), g_.lerp(s_, b1)
            x, y = _seg_seg(ha, ta, hb, tb)
            d = (x - y).length
            pen = ra + rb - d + (0.03 if (na.endswith('Head') or nb.endswith('Head')) else 0.0)   # heads: keep air
            if pen > best[0]:
                v = Vector((x.x - y.x, x.y - y.y, 0))
                if v.length < 1e-4:
                    v = Vector((pa[PRE + 'Hips'][0].x - pb[PRE + 'Hips'][0].x, pa[PRE + 'Hips'][0].y - pb[PRE + 'Hips'][0].y, 0))
                best = (pen, v.normalized() if v.length > 1e-6 else Vector((1, 0, 0)), na, nb)
    return best


def resolve_contacts(fighters, t0, t1, iters=4, margin=None, report=True):
    """Wherever two fighters' bodies overlap (a fist in a face, a shin through a hip, a head through a head),
    push them apart by the overlap plus a hair, smoothed into footwork like separate(). Blows then stop on the
    surface of the body, and blocks stop on the forearms."""
    margin = TUNE['contact_margin'] if margin is None else margin
    f0, f1 = int(t0 * 30), int(t1 * 30)
    for F in fighters:
        if not hasattr(F, 'sep'):
            F.sep = {}
    for it in range(iters):
        raw = {F: {} for F in fighters}
        worst = (0.0, None)
        n = 0
        for fr in range(f0, f1 + 1):
            t = fr / 30.0
            for i, A in enumerate(fighters):
                for B in fighters[i + 1:]:
                    if (A.where(t)[1] - B.where(t)[1]).length > 2.6:
                        continue
                    # a blow's own limb is meant to touch its target around the strike: close_gaps keeps
                    # that contact on the surface, so it is left out here
                    sa, sb = set(), set()
                    for st in A.strikes:
                        if st['target'] is B and abs(t - st['t']) <= 0.1:
                            sa |= _limb_chain(st['limb'])
                    for st in B.strikes:
                        if st['target'] is A and abs(t - st['t']) <= 0.1:
                            sb |= _limb_chain(st['limb'])
                    d, v, na, nb = overlap(A, B, t, sa, sb) if not sb else overlap(B, A, t, sb, sa)
                    if sb:
                        v = -v
                    if d <= 0.002:
                        continue
                    n += 1
                    c = (d + margin) / 2
                    raw[A][fr] = raw[A].get(fr, Vector()) + v * c
                    raw[B][fr] = raw[B].get(fr, Vector()) - v * c
                    if d > worst[0]:
                        worst = (d, (round(t, 2), A.name, na[len(PRE):], B.name, nb[len(PRE):]))
        if report:
            print('CONTACT pass %d: %d overlapping frames, deepest %.3f m %s' % (it + 1, n, worst[0], worst[1]))
        if n == 0:
            break
        for F in fighters:
            for fr, v in _smooth_corr(raw[F], f0, f1, 5).items():
                F.sep[fr] = F.sep.get(fr, Vector()) + v


def strike_gap(A, B, t, limb, want_dir=False):
    """Surface gap (m) between A's striking limb and the nearest part of B at time t: 0 = touching,
    negative = inside, positive = short."""
    ca, cb = fit_capsules(A.arm), fit_capsules(B.arm)
    pa, pb = fk(A.arm, *A.final_pose(t)), fk(B.arm, *B.final_pose(t))
    names = [n for n in (PRE + limb, PRE + limb.replace('Hand', 'ForeArm'), PRE + limb.replace('Foot', 'ToeBase'),
                         PRE + limb.replace('Foot', 'Leg')) if n in ca]
    best, bv = 9.0, Vector((1, 0, 0))
    for na in names:
        ra, a0, a1 = ca[na]
        h_, t_ = pa[na]
        for nb, (rb, b0, b1) in cb.items():
            g_, s_ = pb[nb]
            x, y = _seg_seg(h_.lerp(t_, a0), h_.lerp(t_, a1), g_.lerp(s_, b0), g_.lerp(s_, b1))
            g = (x - y).length - ra - rb
            if g < best:
                best, bv = g, (y - x)
    if want_dir:
        v = Vector((bv.x, bv.y, 0))
        return best, (v.normalized() if v.length > 1e-5 else Vector((1, 0, 0)))
    return best


def close_gaps(fighters, iters=5, want=0.004, tol=0.006, report=True):
    """Every connecting blow must touch the body's surface on its strike frame: measure the gap between the
    striking limb's capsule and the defender, and slide the attacker's move in or out by it. Each step is capped
    and kept only if it actually reduces the error (a step can change the defender's reaction and the next
    blows), otherwise the opposite and half steps are tried."""
    for it in range(iters):
        worst = 0.0
        for F in fighters:
            for st in F.strikes:
                def err():
                    return abs(strike_gap(F, st['target'], st['t'], st['limb']) - want)
                g, gdir = strike_gap(F, st['target'], st['t'], st['limb'], want_dir=True)
                e0 = abs(g - want)
                if e0 > tol:
                    seg = st['seg']
                    base = seg.off.copy()
                    step = max(-0.3, min(0.3, g - want))
                    best = (e0, base)
                    for dv, k in ((gdir, 1.0), (st['dir'], 1.0), (gdir, 0.5), (st['dir'], -1.0), (gdir, -0.5), (gdir, 0.25)):
                        seg.off = base + dv * (step * k)
                        e = err()
                        if e < best[0]:
                            best = (e, seg.off.copy())
                            if e <= tol:
                                break
                    delta = best[1] - base
                    seg.off = best[1]
                    seg._rs_angle = None
                    # moves that continue from this one (guards, reactions) travel with it, up to the next blow
                    for s2 in sorted(F.segs, key=lambda x: x.t):
                        if s2.t <= seg.t:
                            continue
                        if s2.is_attack:
                            break
                        if s2.anchored:
                            s2.off = s2.off + delta
                    e0 = best[0]
                worst = max(worst, e0)
        if report:
            print('GAPS pass %d: worst %.3f m' % (it + 1, worst))
        if worst <= tol:
            break


def finalize_blends(fighters, max_speed=1.6, report=True):
    """After contact solving has moved blows around, re-time every step-in: the root may travel at most
    max_speed (m/s) between the end of the previous move and the start of the attack. If the wind-up is too short
    for that, the attack starts earlier holding its first pose (a set-up step), never later than the previous
    move's first 0.3 s."""
    for F in fighters:
        for s_ in F.segs:
            if s_.auto_advance is not None:
                _fit_advance(F, s_)
    for F in fighters:
        segs = sorted(F.segs, key=lambda s_: s_.t)
        for k, s_ in enumerate(segs):
            if k == 0 or s_.auto_advance is not None:
                continue
            prev = segs[k - 1]
            a = prev.pose(s_.t, F._warp, True)[1]
            b = s_.pose(s_.t, F._warp, True)[1]
            step = Vector((b.x - a.x, b.y - a.y)).length
            need = step / max_speed
            if need <= s_.blend:
                continue
            room = (s_.t_strike - s_.t) * 0.85 if s_.t_strike is not None else 9.0
            if need > room and s_.t_strike is not None:
                # start earlier, holding the first frame (i0 below 0 holds frame 0 in Clip.at)
                earliest = prev.t + 0.3
                extra = min(need - room, max(0.0, s_.t - earliest))
                if extra > 0:
                    s_.i0 -= int(round(extra * 30 * s_.speed))
                    s_.t -= extra
                    room = (s_.t_strike - s_.t) * 0.85
            s_.blend = max(s_.blend, min(need, room))
            if report and need > s_.blend + 0.02:
                print('CHOREO WARN %s %s: step-in %.2f m in %.2f s (%.1f m/s) - stage closer' % (
                    F.name, s_.c.move, step, s_.blend, step / max(0.01, s_.blend)))


DOWN_MOVES = ('fall_back', 'fall_face', 'flip_fall', 'twist_fall')


def fill_gaps(fighters, t_end, idle=('guard', 'bounce')):
    """Nobody ever freezes: wherever a fighter's last move has ended and nothing new starts, keep them in a live
    stance squared up to their opponent (alternating guard / bounce). Fighters lying after a fall stay down."""
    for F in fighters:
        k = 0
        while True:
            segs = sorted(F.segs, key=lambda s_: s_.t)
            gap = None
            for i, s_ in enumerate(segs):
                nxt = segs[i + 1].t if i + 1 < len(segs) else t_end
                # the moment this move stops moving (later moves that started before it ended cover it)
                end = max([x.t1 for x in segs[:i + 1]])
                if s_.c.move in DOWN_MOVES:
                    continue
                if nxt - end > 0.2 and end < t_end - 0.1 and s_ is segs[-1] or (i + 1 < len(segs) and nxt - end > 0.2):
                    gap = (end, nxt)
                    break
            if gap is None or k > 40:
                break
            mv = idle[k % len(idle)]
            F.play(gap[0] - 0.3, mv, blend=0.35)            # long cross-blend: guard and bounce stand differently
            k += 1
    return fighters


def solve(fighters, t0, t1, radius=None, head_r=None, report=True):
    """The whole fight pipeline, in the order that converges: fill gaps, keep bodies apart, put every blow on the
    surface, re-time step-ins and footwork, then bake. Returns the baked actions."""
    fill_gaps(fighters, t1)
    separate(fighters, t0, t1, radius=radius or {}, head_r=head_r or {})
    resolve_contacts(fighters, t0, t1, iters=8, report=report)
    place_strikes(fighters, report=report)
    resolve_contacts(fighters, t0, t1, iters=8, report=report)
    place_strikes(fighters, report=report)
    finalize_blends(fighters, report=report)
    place_strikes(fighters, report=report)
    for F in fighters:
        F.arm.animation_data_create()
    for _ in range(2):                    # mesh spacing and surface contact, alternated until they agree
        mesh_pass(fighters, t0, t1, report=report)
        place_strikes(fighters, report=report)
    mesh_contact(fighters, t0, t1, report=report)   # last word: fists and feet meet the real skin
    return [F.arm.animation_data.action for F in fighters]


def mesh_pass(fighters, t0, t1, iters=None, margin=None, report=True, every=1):
    """Final authority on overlaps: bake, then test the real skinned meshes (qa.mesh_inside_count, ray parity)
    frame by frame; where one body is inside the other, push both apart along the line between them by the depth
    plus a margin, as a smooth correction. Catches what bone capsules cannot (boxes on heads, capes, hair)."""
    import bpy
    import qa
    iters = TUNE['mesh_iters'] if iters is None else iters
    margin = TUNE['mesh_margin'] if margin is None else margin
    sc = bpy.context.scene
    f0, f1 = int(t0 * 30), int(t1 * 30)
    for it in range(iters):
        for F in fighters:
            F.arm.animation_data.action = F.bake(t0, t1)
        raw = {F: {} for F in fighters}
        worst, n = (0.0, None), 0
        for fr in range(f0, f1 + 1, every):
            sc.frame_set(fr + 1)
            dg = bpy.context.evaluated_depsgraph_get()
            for i, A in enumerate(fighters):
                for B in fighters[i + 1:]:
                    pa, pb = A.where(fr / 30.0)[1], B.where(fr / 30.0)[1]
                    if (pa - pb).length > 2.2:
                        continue
                    t_ = fr / 30.0
                    if any(abs(t_ - st['t']) < 0.12 for st in A.strikes + B.strikes
                           if st['target'] in (A, B)):
                        continue                 # the moment of impact belongs to close_gaps (surface contact)
                    n1, d1 = qa.mesh_inside_count(A, B, dg, thresh=0.01, every=3)
                    n2, d2 = qa.mesh_inside_count(B, A, dg, thresh=0.01, every=3)
                    d = max(d1 if n1 > 2 else 0.0, d2 if n2 > 2 else 0.0)
                    if d <= 0.0:
                        continue
                    n += 1
                    v = Vector((pa.x - pb.x, pa.y - pb.y, 0))
                    v = v.normalized() if v.length > 1e-4 else Vector((1, 0, 0))
                    c = (d + margin) / 2
                    for j in range(every):
                        raw[A][fr + j] = raw[A].get(fr + j, Vector()) + v * c
                        raw[B][fr + j] = raw[B].get(fr + j, Vector()) - v * c
                    if d > worst[0]:
                        worst = (d, (round(fr / 30.0, 2), A.name, B.name))
        if report:
            print('MESH pass %d: %d overlapping frames, deepest %.3f m %s' % (it + 1, n, worst[0], worst[1]))
        if n == 0:
            break
        for F in fighters:
            for fr, v in _smooth_corr(raw[F], f0, f1, 4).items():
                F.sep[fr] = F.sep.get(fr, Vector()) + v
    for F in fighters:
        F.arm.animation_data.action = F.bake(t0, t1)


LIMBV = {}


def limb_vertices(arm, limb):
    """Skinned vertices of the striking fist (Hand and fingers, or the far end of the forearm on rigs without hands)
    or foot (Foot and ToeBase): [(mesh object name, vertex index), ...]."""
    key = (arm.name, limb)
    if key in LIMBV:
        return LIMBV[key]
    side = 'Left' if limb.startswith('Left') else 'Right'
    if 'Hand' in limb:
        want = {PRE + side + 'Hand'} | {b.name for b in arm.data.bones if b.name.startswith(PRE + side + 'Hand')}
        if PRE + side + 'Hand' not in arm.data.bones:
            want = {PRE + side + 'ForeArm'}
    else:
        want = {PRE + side + 'Foot', PRE + side + 'ToeBase'}
    out = []
    inv = arm.matrix_world.inverted()
    for ob in arm.children_recursive:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        names = {g.index: g.name for g in ob.vertex_groups}
        mw = inv @ ob.matrix_world
        for v in ob.data.vertices:
            if not v.groups:
                continue
            g = max(v.groups, key=lambda g_: g_.weight)
            bn = names.get(g.group)
            if bn not in want:
                continue
            if bn.endswith('ForeArm'):                      # no hand bone: only the far 40 % of the forearm
                b = arm.data.bones[bn]
                ab = b.tail_local - b.head_local
                if (mw @ v.co - b.head_local).dot(ab) / max(1e-9, ab.dot(ab)) < 0.6:
                    continue
            out.append((ob.name, v.index))
    if len(out) < 6 and 'Hand' in limb and PRE + side + 'ForeArm' in arm.data.bones:   # thinly skinned hands
        LIMBV[key] = []
        keep = LIMBV.pop(key)
        alt = limb.replace('Hand', 'ForeArm')
        b = arm.data.bones[PRE + side + 'ForeArm']
        for ob in arm.children_recursive:
            if ob.type != 'MESH' or ob.hide_render:
                continue
            names = {g.index: g.name for g in ob.vertex_groups}
            mw = inv @ ob.matrix_world
            ab = b.tail_local - b.head_local
            for v in ob.data.vertices:
                if not v.groups:
                    continue
                g = max(v.groups, key=lambda g_: g_.weight)
                if names.get(g.group) != b.name:
                    continue
                if (mw @ v.co - b.head_local).dot(ab) / max(1e-9, ab.dot(ab)) >= 0.75:
                    out.append((ob.name, v.index))
    LIMBV[key] = out
    return out


def mesh_strike_gap(A, st, dg):
    """Signed surface gap between A's striking fist/foot mesh and the target's skin (m): 0 touching, negative
    inside. Measured on the evaluated (posed, skinned) meshes."""
    import bpy
    from mathutils.bvhtree import BVHTree
    T = st['target']
    verts, polys = [], []
    for ob in T.arm.children_recursive:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        base = len(verts)
        verts.extend([ob.matrix_world @ v.co for v in me.vertices])
        polys.extend([[base + i for i in p.vertices] for p in me.polygons])
        ev.to_mesh_clear()
    bvh = BVHTree.FromPolygons(verts, polys)
    best = 9.0
    meshes = {}
    kn = knuckle(A.arm, st['limb'])
    if kn is not None:                                # the skinned contact patch, posed exactly like Blender does
        import bpy as _b
        mats = {pb.name: pb.matrix for pb in A.arm.pose.bones}
        mw = A.arm.matrix_world
        for p0, ws in kn[1]:
            p = mw @ lbs(A.arm, mats, p0, ws)
            hit = bvh.find_nearest(p, 1.0)
            if hit[0] is None:
                continue
            loc, nrm, _, d = hit
            best = min(best, (-1.0 if (p - loc).dot(nrm) < 0 else 1.0) * d)
        return best
    for obn, vi in limb_vertices(A.arm, st['limb']):
        if obn not in meshes:
            ob = bpy.data.objects[obn]
            ev = ob.evaluated_get(dg)
            meshes[obn] = (ob.matrix_world.copy(), [v.co.copy() for v in ev.to_mesh().vertices])
            ev.to_mesh_clear()
        mw, cos = meshes[obn]
        p = mw @ cos[vi]
        hit = bvh.find_nearest(p, 1.0)
        if hit[0] is None:
            continue
        loc, nrm, _, d = hit
        sgn = -1.0 if (p - loc).dot(nrm) < 0 else 1.0
        best = min(best, sgn * d)
    return best


def mesh_contact(fighters, t0, t1, iters=6, press=0.004, tol=0.006, report=True):
    """Make every connecting blow land on the real skin:
      1. bake; at each strike frame cast a ray from the attacker's shoulder (or hip) to the centre of the target
         part and take the first point where it meets the target's skinned mesh: that is where the blow lands
      2. re-place the attacker so the limb reaches it (place_strikes) and bake again
      3. measure fist/foot mesh against the target mesh and nudge the landing point along the blow by the gap."""
    import bpy
    from mathutils.bvhtree import BVHTree
    sc = bpy.context.scene

    def target_bvh(T, dg):
        verts, polys = [], []
        for ob in T.arm.children_recursive:
            if ob.type != 'MESH' or ob.hide_render:
                continue
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            base = len(verts)
            verts.extend([ob.matrix_world @ v.co for v in me.vertices])
            polys.extend([[base + i for i in p.vertices] for p in me.polygons])
            ev.to_mesh_clear()
        return BVHTree.FromPolygons(verts, polys)

    for it in range(iters):
        for F in fighters:
            F.arm.animation_data.action = F.bake(t0, t1)
        for F in fighters:
            for st in F.strikes:
                sc.frame_set(int(round(st['t'] * 30)) + 1)
                dg = bpy.context.evaluated_depsgraph_get()
                bvh = target_bvh(st['target'], dg)
                shr, shp, sloc = F.final_pose(st['t'], strike_ik=False)
                base, _ = F._limb_base(fk(F.arm, shr, shp, sloc), st['limb'])
                c = F._aim_center(st)
                d = c - base
                hit = bvh.ray_cast(base, d.normalized(), d.length + 0.3) if d.length > 1e-4 else (None,)
                if hit[0] is None:                      # aim through the part's centre from slightly higher/lower
                    for dz in (0.08, -0.08, 0.16):
                        c2 = c + Vector((0, 0, dz))
                        d2 = c2 - base
                        hit = bvh.ray_cast(base, d2.normalized(), d2.length + 0.3)
                        if hit[0] is not None:
                            d = d2
                            break
                if hit[0] is not None:
                    st['surface_local'] = F._target_bone_matrix(st).inverted() @ hit[0]
                    st['line'] = d.normalized()
                    st['depth'] = 0.0
                st['_cache_t'] = None
        place_strikes(fighters, report=False)
        for F in fighters:
            F.arm.animation_data.action = F.bake(t0, t1)
        worst, res = 0.0, []
        for F in fighters:
            for st in F.strikes:
                sc.frame_set(int(round(st['t'] * 30)) + 1)
                dg = bpy.context.evaluated_depsgraph_get()
                g = mesh_strike_gap(F, st, dg)
                st['mesh_gap'] = g
                res.append(round(g, 3))
                if g > 5:
                    continue
                worst = max(worst, abs(g + press))
                if abs(g + press) > tol:              # fix a gap by moving the attacker, never the landing point
                    st['reach_adj'] = st.get('reach_adj', 0.0) - max(-0.08, min(0.08, g + press))
        if report:
            print('MESH-CONTACT pass %d: skin gaps %s' % (it + 1, res))
        if worst <= tol:
            break
    for F in fighters:
        F.arm.animation_data.action = F.bake(t0, t1)


def place_strikes(fighters, extend=0.9, iters=4, report=True):
    """Put every attacker where the blow can really land: at the strike frame the shoulder (or hip) must be
    extend x limb length from the landing point (a nearly straight arm or leg), so the strike IK reaches it
    exactly. Moves the attack segment (and the guard/reaction segments that continue from it) horizontally."""
    for it in range(iters):
        worst = 0.0
        for F in fighters:
            for st in F.strikes:
                seg = st['seg']
                shr, shp, sloc = F.final_pose(st['t'], strike_ik=False)
                pts = fk(F.arm, shr, shp, sloc)
                base, L = F._limb_base(pts, st['limb'])
                tip0, _ = F._tip_and_root(pts, st['limb'])
                st_ = dict(st); st_['depth'] = 0.0
                P = F._strike_point(st_)
                v = P - base
                dz = v.z
                vh = Vector((v.x, v.y, 0))
                # the arm (leg) keeps the extension the move has at its strike frame; the IK only swings it, so the
                # attacker stands where that extension meets the landing point (+ the skin-measured correction)
                ext = (tip0 - base).length if knuckle(F.arm, st['limb']) is not None else extend * L
                want = max(0.25 * L, min(1.35 * L, ext + st.get('reach_adj', 0.0)))
                if abs(dz) >= want * 0.97:
                    msg = '%s %s on %s at %.2f s: target %.0f cm %s the %s, out of reach - change height or move' % (
                        F.name, seg.c.move, st['target'].name, st['t'], abs(dz) * 100, 'above' if dz > 0 else 'below',
                        'shoulder' if 'Hand' in st['limb'] else 'hip')
                    if msg not in getattr(F, 'design_errors', []):
                        F.design_errors = getattr(F, 'design_errors', []) + [msg]
                        print('CHOREO ERROR', msg)
                    dh_new = 0.15
                else:
                    dh_new = math.sqrt(want * want - dz * dz)
                if vh.length < 1e-4:
                    continue
                shift = vh.length - dh_new
                # bodies must not overlap at the strike: if standing there would sink any other part of the
                # attacker into the target, stand back and let the lean / IK make up the reach
                ca_, cb_ = fit_capsules(F.arm), fit_capsules(st['target'].arm)
                chain_ = _limb_chain(st['limb'])
                tp_ = fk(st['target'].arm, *F._target_pose(st))
                for _k in range(8):
                    test = vh.normalized() * shift
                    pa_ = fk(F.arm, shr, shp + Vector((test.x, test.y, 0)), sloc)
                    deep_ = 0.0
                    for na_, (ra_, a0_, a1_) in ca_.items():
                        if na_ in chain_ or na_.endswith(('Shoulder', 'Arm', 'ForeArm', 'Hand')) and 'Hand' in st['limb']:
                            continue
                        if 'Foot' in st['limb'] and na_.endswith(('UpLeg', 'Hips')):   # the kicking hip leads in
                            continue
                        h1, t1_ = pa_[na_]
                        for nb_, (rb_, b0_, b1_) in cb_.items():
                            if nb_.endswith(('Arm', 'ForeArm', 'Hand')):              # guards may be brushed
                                continue
                            h2, t2_ = tp_[nb_]
                            x_, y_ = _seg_seg(h1.lerp(t1_, a0_), h1.lerp(t1_, a1_), h2.lerp(t2_, b0_), h2.lerp(t2_, b1_))
                            pen_ = ra_ + rb_ - (x_ - y_).length
                            if na_.endswith('Head') or nb_.endswith('Head'):
                                pen_ -= 0.07                 # heads (fur, ears, hair) may pass close at a punch
                            deep_ = max(deep_, pen_)
                    if deep_ <= 0.005:
                        break
                    shift -= deep_ + 0.01
                delta = vh.normalized() * shift
                worst = max(worst, abs(shift))
                if abs(shift) < 0.004:
                    continue
                seg.off = seg.off + Vector((delta.x, delta.y, 0))
                seg._rs_angle = None
                st['_cache_t'] = None
                if st.get('surface') is not None:
                    pass                                   # the target did not move: the landing point stays
                for s2 in sorted(F.segs, key=lambda x: x.t):
                    if s2.t <= seg.t:
                        continue
                    if s2.is_attack:
                        break
                    if s2.anchored:
                        s2.off = s2.off + Vector((delta.x, delta.y, 0))
        if report:
            print('PLACE pass %d: worst shift %.3f m' % (it + 1, worst))
        if worst < 0.005:
            break


# ---------------------------------------------------------------- the real fist / foot: skinned contact points
KNUCKLE = {}


def knuckle(arm, limb):
    """The striking point on the MESH: the fist's front (the vertex furthest from the shoulder among the vertices
    around the hand) or the foot's toe / ball (furthest forward and low among the foot vertices), kept with its skin
    weights so it can be posed exactly as Blender will deform it (linear blend skinning). Also returns the
    cluster of vertices within 6 cm of it (the contact patch). Works whatever the skinning (stubby arms whose
    hands are weighted to the upper arm, paws, shoes)."""
    key = (arm.name, limb)
    if key in KNUCKLE:
        return KNUCKLE[key]
    side = 'Left' if limb.startswith('Left') else 'Right'
    B = arm.data.bones
    inv = arm.matrix_world.inverted()
    if 'Hand' in limb:
        end = B.get(PRE + side + 'Hand') or B.get(PRE + side + 'ForeArm')
        centre = (end.head_local + end.tail_local) / 2 if end.name.endswith('Hand') else end.tail_local
        root = B[PRE + side + 'Arm'].head_local
        radius = max(0.07, (end.length if end.name.endswith('Hand') else 0.0) + 0.06)
    else:
        f = B.get(PRE + side + 'Foot')
        t_ = B.get(PRE + side + 'ToeBase')
        centre = t_.head_local if t_ else f.tail_local
        root = B[PRE + side + 'UpLeg'].head_local
        radius = 0.12
    cand = []
    for ob in arm.children_recursive:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        names = {g.index: g.name for g in ob.vertex_groups}
        mw = inv @ ob.matrix_world
        for v in ob.data.vertices:
            p = mw @ v.co
            if (p - centre).length > radius:
                continue
            ws = [(names[g.group], g.weight) for g in v.groups if names.get(g.group) in B and g.weight > 0.0]
            if not ws:
                continue
            cand.append((p, ws))
    if not cand:
        KNUCKLE[key] = None
        return None
    if 'Hand' in limb:
        score = lambda c: (c[0] - root).length
    else:
        score = lambda c: -c[0].y - 0.5 * c[0].z           # forward (-Y) and low: the ball / toes
    main = max(cand, key=score)
    patch = [c for c in cand if (c[0] - main[0]).length < 0.06]
    KNUCKLE[key] = (main, patch)
    return KNUCKLE[key]


def lbs(arm, mats, rest_p, weights):
    """Where a rest-pose vertex goes under the pose (armature space), exactly as the Armature modifier deforms it."""
    acc, ws = Vector(), 0.0
    for bn, w in weights:
        if bn not in mats:
            continue
        b = arm.data.bones[bn]
        acc += (mats[bn] @ (b.matrix_local.inverted() @ rest_p)) * w
        ws += w
    return acc / ws if ws > 0 else rest_p.copy()


def ccd_reach(arm, hr, hp, loc, chain, rest_p, weights, target, iters=10, tol=0.003):
    """Cyclic coordinate descent: turn each bone of the chain (tip first) about its head so the skinned contact
    point swings toward the target; joint limits after every step. Handles any skinning and any chain."""
    loc = dict(loc)
    orig = dict(loc)
    cap = {'Spine1': 0.21, 'Spine2': 0.21, 'Spine': 0.15, 'LeftShoulder': 0.25, 'RightShoulder': 0.25}
    for _ in range(iters):
        for bn in reversed(chain):
            fk(arm, hr, hp, loc)
            mats = dict(fk.mats)
            tip = lbs(arm, mats, rest_p, weights)
            if (tip - target).length < tol:
                return loc
            head = mats[bn].translation
            v1, v2 = tip - head, target - head
            if v1.length < 1e-4 or v2.length < 1e-4:
                continue
            q = v1.rotation_difference(v2)
            q = Quaternion().slerp(q, 0.85)                       # damped: smoother, no overshoot
            b = arm.data.bones[bn]
            P = mats[bn].to_3x3()
            newP = q.to_matrix() @ P
            par = mats[b.parent.name].to_3x3() if b.parent else Matrix.Identity(3)
            rel = (b.parent.matrix_local.to_3x3().inverted() @ b.matrix_local.to_3x3()) if b.parent else b.matrix_local.to_3x3()
            loc[bn] = ((par @ rel).inverted() @ newP).to_quaternion()
            short = bn[len(PRE):]
            if short in cap and bn in orig:            # a lean, not a fold: at most ~12-14 deg per torso joint
                q0 = orig[bn]
                q1 = loc[bn] if loc[bn].dot(q0) >= 0 else -loc[bn]
                dq = q0.rotation_difference(q1)
                if dq.angle > cap[short]:
                    loc[bn] = q0.slerp(q1, cap[short] / dq.angle)
            loc = limit_pose(arm, loc)
    return loc


def tip_world(arm, limb, frame):
    """World position of the striking point (knuckle / ball of the foot, on the skin) at `frame`, from the baked
    action, deformed exactly as the Armature modifier does."""
    import bpy
    bpy.context.scene.frame_set(frame)
    kn = knuckle(arm, limb)
    mats = {pb.name: pb.matrix.copy() for pb in arm.pose.bones}
    return arm.matrix_world @ lbs(arm, mats, kn[0][0], kn[0][1])


def strike_time(seg):
    """Scene time of a played segment's strike frame (the clip's refined strike index)."""
    return seg.t + seg.c.strike / 30.0 / seg.speed
