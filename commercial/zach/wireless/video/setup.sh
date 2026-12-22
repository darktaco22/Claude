#!/bin/bash
# Prepare a fresh machine to build and render sets of the Wireless Drip video from the repo alone. Idempotent.
#   ./setup.sh SET [SET...]      sets: relic terrace golf house orbit
# Leaves: Blender 4.2.3, Zach's Rocketbox avatar, the Poly Haven assets, $ZW/fonts, $ZW/wdw/set_<SET>.blend (rebuilt
# when any source is newer).
set -e
HERE=$(cd "$(dirname "$0")" && pwd); ZACH=$(cd "$HERE/../.." && pwd); FILM="$ZACH/film"; export ZW=${ZW:-/root/zach_work}
mkdir -p "$ZW/wdw" "$ZW/ph" "$ZW/tex" "$ZW/fonts"
B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
export ROCKETBOX=${ROCKETBOX:-/home/user/microsoft/microsoft-rocketbox}
if [ ! -x "$B" ]; then
  mkdir -p /opt/blender && (cd /opt/blender && curl -sSL -o b.tar.xz https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf b.tar.xz && rm b.tar.xz)
fi
python3 -c "import PIL, numpy, scipy" 2>/dev/null || pip install -q pillow numpy scipy
cp -u "$FILM"/assets/tex/*.png "$ZW/tex/" 2>/dev/null || true
cp -u "$FILM"/assets/fonts/*.ttf "$ZW/fonts/"
AV=Male_Adult_06
if [ ! -d "$ROCKETBOX/.git" ]; then
  mkdir -p "$(dirname "$ROCKETBOX")"
  git clone -q --filter=blob:none --no-checkout https://github.com/microsoft/microsoft-rocketbox "$ROCKETBOX"
  git -C "$ROCKETBOX" sparse-checkout init --no-cone
  git -C "$ROCKETBOX" sparse-checkout set /README.md
  git -C "$ROCKETBOX" checkout -q
fi
[ -d "$ROCKETBOX/Assets/Avatars/Adults/$AV" ] || git -C "$ROCKETBOX" sparse-checkout add "/Assets/Avatars/Adults/$AV/"
# Poly Haven (CC0)
PHY="$ZACH/../tools/polyhaven.py"
for h in venice_sunset sunset_fairway red_hill_curve golden_gate_hills; do python3 "$PHY" "$ZW/ph" hdri $h 8k > /dev/null; done
for m in stone_fire_pit potted_plant_01 potted_plant_02 brass_vase_03 modern_arm_chair_01 coffee_table_round_01 \
         ceramic_vase_01 modern_coffee_table_01 sofa_03; do python3 "$PHY" "$ZW/ph" model $m 1k > /dev/null; done
for t in concrete_wall_006 concrete_floor_worn_001 asphalt_02; do python3 "$PHY" "$ZW/ph" tex $t 2k > /dev/null; done
# build each set (again when any source is newer than its .blend)
for s in "$@"; do
  out="$ZW/wdw/set_$s.blend"
  if [ ! -f "$out" ] || [ -n "$(find "$HERE"/*.py "$FILM"/common.py "$ZACH"/*.py -newer "$out" 2>/dev/null)" ]; then
    "$B" -b --factory-startup -P "$HERE/build.py" -- $s "$out" > "$ZW/wdw/build_$s.log" 2>&1 || true
    grep -q SAVED "$ZW/wdw/build_$s.log" || { echo "build of $s failed"; tail -20 "$ZW/wdw/build_$s.log"; exit 1; }
    echo "built $s"
  fi
done
echo SETUP-OK
