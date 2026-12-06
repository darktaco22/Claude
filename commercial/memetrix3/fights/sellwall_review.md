# Fight review: sellwall.py

## Pass 1 (strictness 1): 14 issues
- issues: {'pop': 11, 'slide': 1, 'floor': 1, 'overlap': 1}
- strike gaps (m): [-0.004, -0.004]
- worst frames [8, 73, 89, 125, 217]: `pass1_worst.jpg`
- remedies for the next pass:
  - feet step sooner (0.13 m)
  - longer blend into hook (hips jump)
  - longer blend into sword_b (hips jump)
  - more spacing: mesh passes 4, mesh margin 0.025, capsules x1.05
  - smooth LeftToeBase in hook (+1 frame), blend >= 0.22 s
  - smooth RightForeArm in getup_back (+1 frame), blend >= 0.22 s
  - smooth RightHand in sword_b (+1 frame), blend >= 0.22 s
  - smooth RightToeBase in run (+1 frame), blend >= 0.22 s
  - soles 0.01 m higher

## Pass 2 (strictness 2): 32 issues
- issues: {'pop': 24, 'slide': 1, 'floor': 1, 'overlap': 1, 'facing': 5}
- strike gaps (m): [0.15, 0.012]
- worst frames [8, 73, 89, 127, 137, 216]: `pass2_worst.jpg`
- remedies for the next pass:
  - feet step sooner (0.10 m)
  - lie_back now tracks the opponent
  - longer blend into fall_back (hips jump)
  - longer blend into hook (hips jump)
  - longer blend into sword_b (hips jump)
  - more spacing: mesh passes 5, mesh margin 0.035, capsules x1.10
  - smooth LeftLeg in guard (+1 frame), blend >= 0.22 s
  - smooth LeftToeBase in fall_back (+1 frame), blend >= 0.22 s
  - smooth LeftToeBase in hook (+1 frame), blend >= 0.22 s
  - smooth LeftUpLeg in guard (+1 frame), blend >= 0.22 s
  - smooth RightForeArm in getup_back (+1 frame), blend >= 0.22 s
  - smooth RightForeArm in haymaker (+1 frame), blend >= 0.22 s
  - smooth RightHand in haymaker (+1 frame), blend >= 0.22 s
  - smooth RightHand in sword_b (+1 frame), blend >= 0.22 s
  - smooth RightHandIndex3 in guard (+1 frame), blend >= 0.22 s
  - smooth RightToeBase in run (+1 frame), blend >= 0.22 s
  - soles 0.02 m higher

## Pass 3 (strictness 3): 40 issues
- issues: {'pop': 30, 'floor': 5, 'overlap': 1, 'facing': 4}
- strike gaps (m): [0.159, 0.047]
- worst frames [8, 77, 89, 127, 137, 166, 217]: `pass3_worst.jpg`

Final knobs: `{"smooth": {"run/RightToeBase": 2.0, "hook/LeftToeBase": 2.0, "sword_b/RightHand": 2.0, "getup_back/RightForeArm": 2.0, "guard/LeftUpLeg": 1.0, "guard/LeftLeg": 1.0, "haymaker/RightHand": 1.0, "haymaker/RightForeArm": 1.0, "fall_back/LeftToeBase": 1.0, "guard/RightHandIndex3": 1.0}, "blend_min": {"run": 0.22, "hook": 0.3, "sword_b": 0.3, "getup_back": 0.22, "guard": 0.22, "haymaker": 0.22, "fall_back": 0.3}, "travel": {}, "step_at": 0.1, "ground_margin": 0.02, "contact_margin": 0.008, "mesh_margin": 0.035, "mesh_iters": 5, "radius_scale": 1.1}`
