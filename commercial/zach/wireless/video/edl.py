"""Edit decision list for the "Wireless Drip" video (Wireless_Drip_3.m4a, 199.2 s, 16:9, 24 fps).

The grid was measured on the drum stem (TREATMENT.md): 129.58 BPM, clap on beat 3, first downbeat at 0.129 s.
Cuts land on beats: B(n) is beat n from that downbeat. Shot 1 starts at 0. Frames are 1-based (frame = round(t*24)+1).

Sections (bars of 4 beats):  0-7 intro (no drums), 8-15 hook 1, 16-39 verse 1 (sung rap), 40-47 hook 2 (no drums),
48-62 verse 2 (flat rap), 63-71 its drumless half, 72-82 bridge, 83-91 verse 3, 92-94 hook, 95-98 drumless break,
99-106 final hook, 107 tail.

Each shot: id, set, start beat, camera (a cine.py shot dict; 'look_at'/'cam_at' may name a point of the set,
see the set module's POINTS), action keys for the set (strings the set module reads), picture note.
Subjects: 'zach' (seated, feet = the chair root on the floor), 'bust'.
"""
import math

FPS = 24
DURATION = 199.2
N_FRAMES = math.ceil(DURATION * FPS)
BPM = 129.58
BEAT = 60.0 / BPM
T0 = 0.129


def B(n):
    return T0 + n * BEAT


def frame_of(t):
    return int(round(t * FPS)) + 1


Z = 'zach'


def c(size='MS', bearing=20, angle='eye', move='static', amount=0.0, lens=50, fstop=2.0, frame='left', **kw):
    d = dict(subject=kw.pop('subject', Z), size=size, bearing=bearing, angle=angle, move=move, amount=amount,
             lens=lens, fstop=fstop, frame=frame)
    d.update(kw)
    return d


def ins(look, cam, lens=100, fstop=2.8, look1=None, cam1=None, **kw):
    """Insert shot: camera at a named/absolute point looking at another (macro passes, details)."""
    d = dict(subject=kw.pop('subject', Z), look_at=look, cam_at=cam, lens=lens, fstop=fstop, frame=kw.pop('frame', 'center'))
    if look1 is not None:
        d['look_at1'] = look1
    if cam1 is not None:
        d['cam_at1'] = cam1
    d.update(kw)
    return d


BU = 'bust'
# id, set, beat, camera, action, note
_CUTS = [
    # ---------------- intro: the relic (no drums)
    ('r1', 'relic', 0, ins('bust_face', 'r_ews0', 50, 5.6, cam1='r_ews1', subject=BU), 'light_rise', 'Darkness; a top light rises on the stone bust, slow push'),
    ('r2', 'relic', 8, ins('bust_lips', 'r_lips0', 100, 2.8, cam1='r_lips1', subject=BU), '', 'ECU lips, slow lateral dolly'),
    ('r3', 'relic', 16, ins('bust_chip', 'r_chip0', 100, 3.2, cam1='r_chip1', subject=BU), '', 'Shades and the crystal chip at the temple, slow push'),
    ('r4', 'relic', 24, ins('bust_chain', 'r_chain0', 90, 3.5, look1='bust_pendant', cam1='r_chain1', subject=BU), '', 'Down the stone chain to the crystal 22'),
    ('r5', 'relic', 28, ins('bust_face', 'r_prof0', 85, 4.0, cam1='r_prof1', subject=BU), 'glint', '"I just think it and it\'s mine": profile, light sweeps, crystals glint'),
    # ---------------- hook 1 (drums): one bar per shot
    ('r6', 'relic', 32, ins('bust_face', 'r_tq0', 65, 4.0, cam1='r_tq1', subject=BU), '', 'MCU three-quarter, low'),
    ('r7', 'relic', 36, ins('bust_cheek', 'r_cheek0', 100, 2.8, cam1='r_cheek1', subject=BU), '', 'ECU cheek crystals'),
    ('r8', 'relic', 40, ins('bust_face', 'r_low0', 35, 5.6, cam1='r_low1', subject=BU), '', 'Low hero angle on the bust'),
    ('r9', 'relic', 44, ins('bust_chain', 'r_links0', 100, 2.8, look1='bust_chain1', cam1='r_links1', subject=BU), '', 'Macro crawl along the links'),
    ('r10', 'relic', 48, ins('bust_face', 'r_front0', 85, 5.6, cam1='r_front1', subject=BU), '', 'Dead centre, symmetrical push'),
    ('r11', 'relic', 52, ins('bust_chip', 'r_temple0', 100, 2.8, cam1='r_temple1', subject=BU), '', 'ECU the temple crystal'),
    ('r12', 'relic', 56, ins('bust_shoulder', 'r_back0', 50, 4.0, cam1='r_back1', subject=BU), '', 'Behind three-quarter, shoulder crystals rim lit'),
    ('r13', 'relic', 60, ins('bust_face', 'r_pull0', 50, 5.6, cam1='r_pull1', subject=BU), 'warm', 'Pull back; the light turns gold'),
    # ---------------- verse 1: GOLD HOUR (half-sung rap)
    ('v1', 'terrace', 64, c('WS', 150, 'eye', 'push', 0.12, 35, 2.0, 'right'), '', '"Woke up with a chip in my brain": Zach by the sheer curtains, morning sea light'),
    ('v2', 'terrace', 66, ins('pendant', 'pend_cam', 100, 2.0, cam1='pend_cam1'), '', '"Patient twenty-two": ECU the iced 22, sea sparkle behind'),
    ('v3', 'terrace', 70, ins('chain', 'chain_cam', 85, 2.0, cam1='chain_cam1'), '', '"Ice on my neck, it\'s a lake": the tennis chain against the sea'),
    ('v4', 'terrace', 72, c('WS', 200, 'eye', 'arc', 14, 28, 4.0, 'right'), '', 'Wide from behind: Zach facing the sea, sun low'),
    ('v5', 'terrace', 74, ins('chain', 'chain_low_cam', 100, 2.0, cam1='chain_low_cam1', frame='middle'), '', '"Diamonds on the wrist look like rain": the stones catch the sun, macro'),
    ('v6', 'terrace', 76, c('MCU', 55, 'eye', 'push', 0.1, 65, 1.8, 'left'), '', 'MCU by the window, curtain light on his face'),
    ('v7', 'terrace', 78, ins('wheel', 'wheel_cam', 50, 2.0, cam1='wheel_cam1'), 'roll', '"Candy on the chair, switchin\' lanes": the spoked wheel turning, glow ring'),
    ('v8', 'terrace', 80, c('MS', 80, 'low', 'track', 0.0, 35, 2.4, 'left'), 'roll', 'Tracking low beside the chair along the balustrade'),
    ('v9', 'terrace', 82, ins('sky_jet', 'sky_cam', 50, 8.0), 'jet', '"Mind on remote, it\'s a plane": a jet crosses the sunset sky'),
    ('v10', 'terrace', 84, c('MCU', -30, 'low', 'static', 0, 65, 2.0, 'right'), 'look_up', 'MCU, he looks up at it'),
    ('v11', 'terrace', 86, ins('door_view', 'door_cam', 28, 5.6, cam1='door_cam1'), 'out_terrace', '"A whole \'nother frame": through the doorway, Zach framed on the terrace'),
    ('v12', 'golf', 89, c('EWS', 30, 'high', 'static', 0, 35, 8.0, 'right'), '', '"They said I wouldn\'t last": the fairway at sunset, Zach tiny on the green'),
    ('v13', 'golf', 91, c('MS', -40, 'low', 'arc', 12, 40, 2.4, 'left'), '', 'MS low on the green'),
    ('v14', 'terrace', 94, c('WS', 10, 'worm', 'push', 0.18, 24, 4.0, 'center'), '', '"A-L-S tried, I remain": hero low angle, sun flare behind his head'),
    ('v15', 'terrace', 98, c('MCU', 90, 'eye', 'static', 0, 85, 2.0, 'left'), '', 'Profile MCU against the sea'),
    ('v16', 'terrace', 102, ins('fire', 'fire_cam', 85, 2.0, frame='middle'), 'dusk', '"Turned it to a flame": the fire bowl, flames'),
    ('v17', 'terrace', 104, ins('pendant', 'pend_fire_cam', 100, 2.0), 'dusk', 'The 22 sparkles, flame bokeh'),
    ('v18', 'terrace', 106, c('MS', -45, 'eye', 'arc', 20, 50, 2.0, 'right'), 'dusk', 'MS by the fire, arc'),
    ('v19', 'terrace', 110, ins('coin', 'coin_cam', 100, 2.0, frame='middle'), 'coin_spin', '"D-M-R, the coin made a wave": the coin spins on the marble'),
    ('v20', 'terrace', 112, ins('coin', 'coin_cam2', 50, 2.0, frame='low_right', focus=('rack', 'coin', Z, 0.2, 0.8)), 'coin_spin', 'Rack from the coin to Zach'),
    ('v21', 'terrace', 114, c('EWS', 160, 'high', 'crane', -10, 24, 8.0, 'right'), 'dusk', 'Wide dusk, the sea glowing'),
    ('v22', 'golf', 118, ins('ball', 'ball_cam', 35, 4.0, look1='cup', cam1='ball_cam1'), 'putt', '"Never touch a thing, runnin\' the game": the ball rolls on its own into the cup'),
    ('v23', 'golf', 122, c('MCU', 25, 'eye', 'push', 0.1, 75, 2.0, 'right'), '', 'MCU on the green, half a grin'),
    ('v24', 'terrace', 126, ins('tablet', 'tablet_cam', 65, 2.4), 'live', '"Whole world watchin\'": the tablet on his chair, LIVE and the count climbing'),
    ('v25', 'terrace', 130, c('CU', 15, 'eye', 'push', 0.12, 100, 2.0, 'center'), 'live', 'CU, the screen reflected in his shades'),
    ('v26', 'terrace', 134, ins('tablet', 'tablet_cam2', 100, 2.8), 'texts', '"Text the gang with my brain": messages appear by themselves'),
    ('v27', 'golf', 138, c('WS', 120, 'eye', 'static', 0, 50, 5.6, 'left'), '', 'Silhouette on the green against the sun'),
    ('v28', 'terrace', 141, ins('zach_head', 'bird_cam', 24, 8.0, cam1='bird_cam1'), 'dusk', '"Waitin\' on the fall": straight down over the cliff terrace'),
    ('v29', 'terrace', 145, c('WS', 170, 'low', 'static', 0, 35, 4.0, 'left'), 'dusk', 'Sun touches the horizon'),
    ('v30', 'terrace', 149, c('WS', -25, 'eye', 'pull', 0.25, 28, 4.0, 'right'), 'lights_on', '"Think it and it\'s done": every terrace light comes on at once'),
    ('v31', 'terrace', 153, c('MCU', 30, 'eye', 'push', 0.12, 75, 2.0, 'left'), 'night', 'MCU in the lamp light'),
    ('v32', 'terrace', 156, c('CU', 0, 'eye', 'push', 0.2, 100, 2.0, 'center'), 'night', 'The sunset in his shades; the drums drop'),
    # ---------------- hook 2: the relic (no drums), the cracks spread
    ('h1', 'relic', 160, ins('bust_cheek', 'r_cheek0', 100, 2.8, cam1='r_cheek1', subject=BU), 'erode', 'ECU cheek, cracks spreading, crystal growing'),
    ('h2', 'relic', 168, ins('bust_face', 'r_arc0', 65, 4.0, cam1='r_arc1', subject=BU), 'erode warm', 'MCU arc, warm light'),
    ('h3', 'relic', 176, ins('bust_shoulder', 'r_sh0', 100, 2.8, cam1='r_sh1', subject=BU), 'erode', 'Macro shoulder crystals'),
    ('h4', 'relic', 184, ins('bust_face', 'r_wide0', 40, 5.6, cam1='r_wide1', subject=BU), 'erode flare', '"It\'s mine": wide, a flare at the word'),
    # ---------------- verse 2: MONO (flat rap)
    ('m1', 'house', 192, ins('palm_top', 'palm_cam', 18, 8.0), '', 'Palms against the sun, worm\'s-eye'),
    ('m2', 'house', 194, c('WS', 20, 'worm', 'static', 0, 20, 8.0, 'right'), '', '"Woke up in the future": the concrete house, Zach on the balcony'),
    ('m3', 'house', 196, c('MCU', 40, 'eye', 'push', 0.1, 75, 2.8, 'left'), '', 'MCU, half his face in hard shadow'),
    ('m4', 'house', 198, ins('wall_shadow', 'wall_cam', 35, 8.0), 'palm_sway', 'Palm shadows sweep the concrete'),
    ('m5', 'house', 200, ins('monitor', 'mon_cam', 50, 2.8), 'cursor', '"Moved the cursor with my mind": the big screen, the cursor moving'),
    ('m6', 'house', 202, c('MCU', 90, 'eye', 'static', 0, 85, 2.0, 'right', interior=True), 'cursor', 'Profile lit by the screen'),
    ('m7', 'house', 204, ins('monitor', 'mon_cam2', 100, 2.8), 'cursor', 'ECU the cursor clicks'),
    ('m8', 'house', 206, c('WS', 180, 'eye', 'static', 0, 28, 5.6, 'center', interior=True), '', 'Silhouette against the blown-out window'),
    ('m9', 'house', 210, ins('screens', 'screens_cam', 35, 4.0, cam1='screens_cam1'), 'streams', '"Every stream is a statement": a wall of screens'),
    ('m10', 'house', 212, c('CU', -10, 'eye', 'static', 0, 100, 2.0, 'center', interior=True), 'streams', 'CU, the screens in his shades'),
    ('m11', 'house', 214, ins('stairs', 'stairs_cam', 20, 5.6), '', 'Low wide on the floating stair'),
    ('m12', 'house', 217, ins('stairs_top', 'stairs_cam2', 24, 5.6, cam1='stairs_cam3'), '', '"No stairs in the basement": looking up the stair into the light'),
    ('m13', 'house', 221, c('WS', 60, 'low', 'arc', 16, 28, 5.6, 'right', drive=True), '', 'Zach beside the GT car on the drive'),
    ('m14', 'house', 225, ins('car_rear', 'car_cam0', 85, 4.0, cam1='car_cam1', frame='middle'), '', '"Pullin\' up a spaceship": macro pass over the rear haunch'),
    ('m15', 'house', 227, ins('car_light', 'car_cam2', 100, 2.8, cam1='car_cam3'), '', 'Macro on the headlight'),
    ('m16', 'house', 229, ins('wheels', 'wheels_cam', 24, 5.6), '', 'Chair wheel and car wheel, side by side'),
    ('m17', 'house', 231, c('WS', -20, 'worm', 'push', 0.15, 20, 8.0, 'left', drive=True), '', 'Low wide, sun flare over the car'),
    ('m18', 'house', 233, c('CU', 10, 'high', 'static', 0, 100, 2.8, 'center', look_offset=(0, -0.06, -0.24), drive=True), '', '"Ice on my neck": the Cuban in hard sun'),
    ('m19', 'house', 235, ins('cuban', 'cuban_cam', 100, 2.8, cam1='cuban_cam1', frame='middle'), '', 'The Cuban links, hard sun'),
    ('m20', 'house', 237, c('CU', 25, 'low', 'push', 0.1, 85, 2.8, 'left', drive=True), '', 'CU, the sun blows out behind his head'),
    ('m21', 'house', 241, ins('car_go', 'car_go_cam', 50, 5.6), 'car_away', '"Every hater told me no": the car pulls away down the drive'),
    ('m22', 'house', 245, ins('sun', 'sun_cam', 85, 8.0), 'bird', 'A bird crosses the sun'),
    ('m23', 'house', 247, c('MS', -35, 'eye', 'static', 0, 50, 2.8, 'right', drive=True), '', 'MS, unbothered'),
    ('m24', 'house', 249, ins('hands', 'hands_cam', 85, 2.8), '', '"I don\'t lift a finger": his still hands'),
    ('m25', 'house', 252, ins('road', 'aerial_cam0', 35, 11.0, cam1='aerial_cam1'), 'aerial', 'Aerial: the switchback road, the car climbing'),
    ('m26', 'house', 260, c('MCU', 120, 'eye', 'push', 0.15, 65, 2.0, 'left', interior=True), 'cursor', '"Brain on the computer": the screen glow, slow push'),
    ('m27', 'house', 266, ins('monitor', 'mon_cam2', 100, 2.8), 'typing', '"Talkin\' through the screen": text types itself'),
    ('m28', 'house', 270, c('WS', 160, 'low', 'static', 0, 28, 8.0, 'right'), 'birds', 'Balcony silhouette, birds wheel'),
    ('m29', 'house', 274, ins('sky', 'sky_cam', 35, 8.0), 'purple', '"Purple in the clouds": the clouds turn purple'),
    ('m30', 'house', 278, c('MCU', -20, 'low', 'crane', 20, 50, 2.8, 'right'), 'purple', 'He looks up; tilt into the sky'),
    ('m31', 'house', 282, ins('sky', 'sky_cam2', 24, 8.0, cam1='sky_cam3'), 'purple birds', '"My mind still fly": birds fly into the light, crane up'),
    # ---------------- bridge: ORBIT
    ('o1', 'orbit', 288, ins('zach_head', 'orb_ews0', 24, 11.0, cam1='orb_ews1'), '', '"Take me where the stars live": Earth\'s edge, purple nebula, the chair adrift'),
    ('o2', 'orbit', 297, c('MS', 30, 'eye', 'arc', 25, 50, 2.8, 'left'), '', '"I don\'t need a body there": MS floating, slow arc'),
    ('o3', 'orbit', 305, c('CU', -25, 'eye', 'push', 0.1, 85, 2.0, 'right'), '', 'CU, Earthlight on his face'),
    ('o4', 'orbit', 313, c('WS', 150, 'high', 'arc', 30, 35, 5.6, 'center'), 'spin', '"Floatin\' in the purple air": wide through the nebula'),
    ('o5', 'orbit', 321, c('MCU', 10, 'eye', 'push', 0.15, 75, 2.0, 'left'), 'smile', '"Tell my people I\'ma be okay": a soft smile'),
    ('o6', 'orbit', 329, c('MS', 40, 'eye', 'pull', 6.0, 35, 11.0, 'center', ease='in'), '', '"A little far away": pull back until he is a speck'),
    # ---------------- verse 3: everything intercut
    ('x1', 'house', 332, c('MCU', 30, 'eye', 'push', 0.12, 75, 2.8, 'left'), '', '"Locked in the zone": MONO push'),
    ('x2', 'terrace', 334, c('CU', -20, 'eye', 'static', 0, 85, 2.0, 'right'), 'night', 'Terrace at night, CU'),
    ('x3', 'terrace', 336, ins('tablet', 'tablet_cam', 65, 2.4), 'call', '"Still on the phone": a call connects on the tablet'),
    ('x4', 'house', 338, ins('hands', 'hands_cam', 85, 2.8), '', 'Still hands'),
    ('x5', 'terrace', 340, c('CU', 70, 'eye', 'push', 0.12, 100, 2.0, 'left'), 'night chip', '"Glow on my dome": the chip glows at his temple'),
    ('x6', 'house', 342, c('MCU', 90, 'eye', 'static', 0, 85, 2.0, 'right', interior=True), 'cursor', 'Screen glow, profile'),
    ('x7', 'orbit', 344, c('WS', 20, 'low', 'push', 0.15, 28, 5.6, 'center'), '', '"Take the chair to the stars": the chair against Earth'),
    ('x8', 'orbit', 346, c('MS', -15, 'worm', 'static', 0, 24, 5.6, 'right'), '', '"Stars to the throne": worm\'s-eye, throne'),
    ('x9', 'golf', 348, c('WS', -60, 'low', 'arc', 15, 28, 5.6, 'left'), '', '"Mind on remote": low wide on the green'),
    ('x10', 'relic', 350, ins('bust_cheek', 'r_cheek0', 100, 2.8, cam1='r_cheek1', subject=BU), 'eroded', 'The crystals'),
    ('x11', 'house', 352, ins('palm_top', 'palm_cam', 18, 8.0), 'bird', '"Scared of the unknown": palms, a bird'),
    ('x12', 'house', 354, ins('car_rear', 'car_cam1', 85, 4.0, cam1='car_cam0', frame='middle'), '', 'Car macro'),
    ('x13', 'orbit', 356, ins('earth', 'earth_cam', 35, 11.0), '', '"Long way from home": Earth'),
    ('x14', 'terrace', 358, c('WS', 200, 'eye', 'static', 0, 28, 4.0, 'right'), '', 'Terrace at sunset'),
    ('x15', 'orbit', 360, c('CU', 35, 'eye', 'push', 0.1, 85, 2.0, 'left'), '', '"Long way from home": CU in orbit'),
    ('x16', 'relic', 362, ins('bust_face', 'r_wide0', 40, 5.6, cam1='r_wide1', subject=BU), 'eroded', 'Relic wide'),
    # ---------------- hook with drums
    ('f1', 'orbit', 366, ins('bust_face', 'orb_bust0', 50, 4.0, cam1='orb_bust1', subject=BU), 'bust', '"Wireless": the bust floats in orbit'),
    ('f2', 'terrace', 370, c('MCU', 35, 'eye', 'push', 0.12, 75, 2.0, 'left'), '', 'Gold hour MCU'),
    ('f3', 'house', 372, c('MCU', -35, 'eye', 'push', 0.12, 75, 2.8, 'right', drive=True), '', 'Mono MCU'),
    ('f4', 'orbit', 374, c('MS', 60, 'eye', 'arc', 15, 50, 2.8, 'left'), '', 'Orbit MS'),
    ('f5', 'relic', 376, ins('bust_lips', 'r_lips0', 100, 2.8, cam1='r_lips1', subject=BU), 'eroded', 'Stone lips'),
    # ---------------- drumless break: Zach and his relic in orbit
    ('f6', 'orbit', 380, ins('bust_face', 'orb_bust2', 65, 4.0, cam1='orb_bust3', subject=BU), 'bust', 'The bust in orbit, crystals glowing, slow arc'),
    ('f7', 'orbit', 388, c('WS', 120, 'eye', 'arc', 20, 35, 5.6, 'right'), 'bust', 'Zach and his monument side by side above Earth'),
    ('f8', 'orbit', 394, ins('bust_chip', 'orb_chip', 100, 2.8, subject=BU), 'bust flare', '"It\'s mine": the crystal flares white'),
    # ---------------- final hook: the drop, two beats a shot
    ('g1', 'terrace', 396, c('WS', 10, 'worm', 'push', 0.2, 24, 4.0, 'center'), '', 'Hero low angle, gold'),
    ('g2', 'house', 398, ins('palm_top', 'palm_cam', 18, 8.0), '', 'Palms'),
    ('g3', 'orbit', 400, c('MS', -30, 'eye', 'push', 0.15, 50, 2.8, 'right'), '', 'Orbit'),
    ('g4', 'relic', 402, ins('bust_chip', 'r_temple0', 100, 2.8, cam1='r_temple1', subject=BU), 'eroded', 'Temple crystal'),
    ('g5', 'golf', 404, c('MS', 30, 'low', 'arc', 15, 40, 2.4, 'right'), '', 'Golf'),
    ('g6', 'house', 406, ins('car_light', 'car_cam2', 100, 2.8, cam1='car_cam3'), '', 'Headlight'),
    ('g7', 'terrace', 408, ins('wheel', 'wheel_cam', 50, 2.0, cam1='wheel_cam1'), 'roll', 'Wheel glow'),
    ('g8', 'house', 410, c('CU', 25, 'low', 'push', 0.1, 85, 2.8, 'left', drive=True), '', 'Mono CU'),
    ('g9', 'orbit', 412, ins('earth', 'earth_cam', 35, 11.0), '', 'Earth'),
    ('g10', 'terrace', 414, ins('pendant', 'pend_cam', 100, 2.0, cam1='pend_cam1', frame='middle'), '', 'The 22'),
    ('g11', 'house', 416, c('WS', -20, 'worm', 'push', 0.15, 20, 8.0, 'left', drive=True), '', 'Car and chair, low'),
    ('g12', 'relic', 418, ins('bust_face', 'r_tq0', 65, 4.0, cam1='r_tq1', subject=BU), 'eroded', 'The bust'),
    ('g13', 'terrace', 420, c('MCU', 30, 'eye', 'push', 0.12, 75, 2.0, 'left'), 'night', 'Terrace night'),
    ('g14', 'orbit', 422, c('MS', 40, 'eye', 'pull', 4.0, 35, 11.0, 'center', ease='in'), '', 'Pull away into space'),
    ('g15', 'relic', 426, ins('bust_face', 'r_ews0', 50, 5.6, cam1='r_ews1', subject=BU), 'eroded fade', 'Last look at the relic; light fades; end card'),
]

SHOTS = []
for i, (sid, set_, beat, cam, act, note) in enumerate(_CUTS):
    t0 = 0.0 if i == 0 else B(beat)
    t1 = B(_CUTS[i + 1][2]) if i + 1 < len(_CUTS) else DURATION
    SHOTS.append(dict(id=sid, set=set_, t0=t0, t1=t1, f0=frame_of(t0), f1=frame_of(t1) - 1 if i + 1 < len(_CUTS) else N_FRAMES,
                      cam=cam, act=set(act.split()), note=note, beat=beat))


def shots_of(set_name):
    return [s for s in SHOTS if s['set'] == set_name]


def frames_of(set_name):
    out = []
    for s in shots_of(set_name):
        out += list(range(s['f0'], s['f1'] + 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    n = Counter()
    for s in SHOTS:
        n[s['set']] += s['f1'] - s['f0'] + 1
        assert s['f1'] >= s['f0'], s['id']
    print(len(SHOTS), 'shots', sum(n.values()), 'frames of', N_FRAMES, dict(n))
    assert SHOTS[-1]['f1'] == N_FRAMES and all(SHOTS[i + 1]['f0'] == SHOTS[i]['f1'] + 1 for i in range(len(SHOTS) - 1))
