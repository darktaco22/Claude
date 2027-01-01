"""Approved looks (the user: "This is the style I want for when he's in the internet dimension."). develop(path, L['name'], seed, focus=...) then finish()."""
L = dict(
    street=dict(amb='2c2270', key='37c8ff', rim='ff2f8e', fill='b02cff', kf=.5, ink='0d0828', haze=('5a2f9a', 45, .9), sky=('120a3a', '3b1f86', 'c23a9a'), win=1.0, edge='6a5cff', near=5),
    leap=dict(amb='5a3a9a', key='ffe2b0', rim='ff6a3c', fill='3f9bff', kf=.55, ink='2a1248', haze=('f0a08c', 150, .9), sky=('5f6fd0', 'e88fb0', 'ffd08a'), edge='ff5a3c'),
    # the Imagine concourse: cold light from the code, hot pink from behind, air that goes from deep blue below to peach under the dome
    mall=dict(amb='33277e', key='8fe0ff', rim='ff3f9a', fill='8a3cff', kf=.55, ink='0d0828', haze=('b04ac0', 105, .92), hazes=((-60, '0a1f5c'), (-15, '2a3fae'), (12, '9a48c8'), (38, 'ff7aa8'), (75, 'ffc98a')),
              sky=('ffd9a0', 'ff9a8a', 'e060b0'), win=1.0, edge='6a5cff', near=16, emhaze=.42, setlines=.9, linefar=70, ca=2.6, crisp=.92))
L['ledge'] = dict(L['leap'], haze=('e58a9c', 210, .93), near=12)
L['net'] = dict(amb='2c2270', key='8fe0ff', rim='ff3f9a', fill='8a3cff', kf=.6, ink='0d0828', haze=('49e6ff', 62, .97), sky=('49e6ff', '2a50e0', '49e6ff'), win=1.0, near=4, emhaze=.72, setlines=.8, linefar=40, ca=2, crisp=.95, glow=1.25)
# looking into a game: the same paint and ink, daylight inside the hole, the mall's violet round it
L['arcadia'] = dict(L['mall'], amb='5a4a9a', key='fff0c8', rim='ff8a5a', fill='5fb0ff', kf=.55, hazes=((-60, '2a3fae'), (-5, '9a78c8'), (6, 'f0c8a0'), (30, 'ffd9a0')), haze=('f0c8a0', 130, .8), near=12, ink='1c1040', emhaze=.25, glow=1.05)
# the battlefield inside the game: bright noon, violet shade; 'storm' is the same place with the net open above it
L['war'] = dict(amb='4a3a9a', key='fff2c8', rim='ff9a4a', fill='5fb4ff', kf=.55, ink='1c1040', haze=('b9c8ff', 190, .8), sky=('1f5fe0', '5fb0ff', 'dff2ff'), win=.0, edge='ff8a4a', near=14, emhaze=.1, setlines=.9, linefar=60, ca=2.4, crisp=.9, glow=1.0)
L['storm'] = dict(L['war'], kf=.75, glow=1.2, sky=('0a0630', '1e1268', '4a24a8'), amb='3d308e', key='8fe0ff', rim='ff3f9a', fill='8a3cff', haze=('7a4ad0', 120, .85), edge='6a5cff', emhaze=.55)
