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
# ---- the long version
L['glitch'] = dict(L['mall'], amb='241a66', key='6ab0ff', rim='ff2f6e', fill='6a2cff', haze=('7a2a9a', 95, .93), hazes=((-60, '070b30'), (-15, '151a6a'), (12, '4a2492'), (38, 'b0387a'), (75, 'ff7a6a')), sky=('ff7a6a', 'c8407a', '5a2a9a'), glow=1.0)
L['dead'] = dict(L['glitch'], amb='1a1450', key='5a78ff', rim='ff2f6e', fill='3a2cc0', kf=.45, haze=('1c1656', 70, .95), hazes=((-60, '03040f'), (-15, '0a0b30'), (12, '1a1450'), (38, '3a1a5a'), (75, '7a2a5a')), sky=('7a2a5a', '3a1a5a', '12103a'), glow=.9)
L['hope'] = dict(L['mall'], amb='2a2a7e', key='b8ffb0', rim='ffb04a', fill='3aff9a', kf=.5, haze=('3a7ac0', 105, .9), hazes=((-60, '0a3f4c'), (-15, '1a8a7e'), (12, '4a78c8'), (38, 'ffb07a'), (75, 'ffe08a')), edge='4aff9a')
L['arc2'] = dict(L['war'], amb='4a4a9a', key='fff0c8', rim='ff8a5a', haze=('c8dcff', 150, .8), sky=('3a90e8', '8ad0ff', 'ffe9b8'))
L['bat'] = dict(L['war'], amb='2a5c80', key='ffe8b0', rim='3dffa0', fill='ff7a3a', kf=.5, ink='0a1a28', haze=('5ad0a8', 75, .88), sky=('0a2a3a', '1a5a5a', '5ad0a8'), near=10, emhaze=.3, edge='ff8a3a', win=.0)
L['dune'] = dict(L['war'], amb='7a3a7a', key='ffe6b0', rim='ff5a7a', fill='6a9aff', kf=.45, ink='3a1230', haze=('ffb07a', 150, .9), sky=('4a4ab0', 'ff7a8a', 'ffd07a'), edge='ff5a3c')
L['coast'] = dict(L['war'], amb='3a4aa8', key='fff4d0', rim='ff8a5a', fill='5fd4ff', kf=.55, haze=('bfe6ff', 260, .85), sky=('1f6fe0', '6ac0ff', 'fff0d0'))
L['front'] = dict(L['war'], amb='4c3a74', key='ffc088', rim='ff5a3a', fill='8490ff', kf=.60, ink='1a0c20', haze=('d8785a', 70, .93), sky=('3a2a6a', 'c8506a', 'ffae5a'), near=6, emhaze=.3, edge='ff4a2a')
L['hop'] = dict(L['war'], amb='5a5ac0', key='fffbe8', rim='ff8ac0', fill='6ad8ff', kf=.6, ink='2a1a5c', haze=('bfe0ff', 90, .88), sky=('2a78f0', '78c8ff', 'e8f8ff'), near=8, emhaze=.2)
L['ink'] = dict(L['war'], amb='5a2636', key='ffe0bc', rim='ff3a24', fill='e07a70', kf=.60, ink='0c0408', haze=('e8503a', 75, .92), sky=('b81e1a', 'e84a2a', 'ffb06a'), near=7, emhaze=.06, edge='ff3a24', glow=1.0)
L['moon'] = dict(L['war'], amb='2a2468', key='ffd0a0', rim='ff8a3a', fill='5a5aff', kf=.55, ink='0d0828', haze=('6a4ac0', 110, .9), sky=('0d0b3a', '3a2490', 'b04a9a'), near=12, emhaze=.05, edge='ff6a3a', glow=1.05)
L['jungle'] = dict(L['war'], amb='3a5a7a', key='fff0b0', rim='ffb04a', fill='5affc0', kf=.6, ink='0c2018', haze=('ffe09a', 62, .92), sky=('2a9aa0', 'a8e0a0', 'fff0b0'), near=6, emhaze=.2, edge='ffb04a')
L['ember'] = dict(L['war'], amb='4a3478', key='ffd09a', rim='ff5a1e', fill='b070ff', kf=.68, ink='140824', haze=('c8502a', 80, .9), sky=('1a0f3a', '6a2a5a', 'ff7a3a'), near=8, emhaze=.15, edge='ff6a1e', glow=1.1)

L['maw'] = dict(L['net'], amb='3a0f3a', key='ff8ac0', rim='3dff7a', fill='ff2f6e', haze=('ff2f6e', 58, .97), sky=('ff2f6e', '7a0f4a', 'ff2f6e'))
