# Fight review: sellwall.py

## Pass 1 (strictness 1): 9 issues
- issues: {'pop': 8, 'slide': 1}
- strike gaps (m): [-0.002, 0.001]
- worst frames [8, 68, 96, 120, 257]: `pass1_worst.jpg`
- remedies for the next pass:
  - feet step sooner (0.13 m)
  - less root travel in hook for anon (no foot IK): x0.80
  - longer blend into block_high (hips jump)
  - longer blend into hook (hips jump)
  - smooth LeftToeBase in block_high (+1 frame), blend >= 0.22 s
  - smooth LeftToeBase in hook (+1 frame), blend >= 0.22 s
  - smooth LeftToeBase in sword_b (+1 frame), blend >= 0.22 s
  - smooth RightForeArm in getup_back (+1 frame), blend >= 0.22 s
  - smooth RightToeBase in run (+1 frame), blend >= 0.22 s

## Pass 2 (strictness 2): 8 issues
- issues: {'pop': 8}
- strike gaps (m): [-0.001, 0.002]
- worst frames [8, 68, 96, 120, 257]: `pass2_worst.jpg`
- remedies for the next pass:
  - longer blend into block_high (hips jump)
  - longer blend into hook (hips jump)
  - smooth LeftToeBase in block_high (+1 frame), blend >= 0.22 s
  - smooth LeftToeBase in hook (+1 frame), blend >= 0.22 s
  - smooth LeftToeBase in sword_b (+1 frame), blend >= 0.22 s
  - smooth RightForeArm in getup_back (+1 frame), blend >= 0.22 s
  - smooth RightToeBase in run (+1 frame), blend >= 0.22 s

## Pass 3 (strictness 3): 13 issues
- issues: {'pop': 11, 'floor': 2}
- strike gaps (m): [-0.001, 0.002]
- worst frames [8, 68, 96, 111, 120, 168, 257]: `pass3_worst.jpg`

Final knobs: `{"smooth": {"run/RightToeBase": 2.0, "block_high/LeftToeBase": 2.0, "sword_b/LeftToeBase": 2.0, "hook/LeftToeBase": 2.0, "getup_back/RightForeArm": 2.0}, "blend_min": {"run": 0.22, "block_high": 0.3, "sword_b": 0.22, "hook": 0.3, "getup_back": 0.22}, "travel": {"hook": 0.8}, "step_at": 0.13, "ground_margin": 0.0, "contact_margin": 0.008, "mesh_margin": 0.015, "mesh_iters": 3, "radius_scale": 1.0}`
