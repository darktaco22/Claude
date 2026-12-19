#!/bin/bash
# Prepare a fresh machine to build and render sets of the Zach film from the repo alone. Idempotent.
#   ./setup.sh SET [SET...]      e.g. ./setup.sh hotel coin
# Leaves: Blender 4.2.3, Rocketbox avatars for those sets, Poly Haven assets, $ZW/tex + $ZW/fonts, $ZW/film/set_<SET>.blend
set -e
HERE=$(cd "$(dirname "$0")" && pwd); export ZW=${ZW:-/root/zach_work}; mkdir -p "$ZW/film" "$ZW/ph"
B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
export ROCKETBOX=${ROCKETBOX:-/home/user/microsoft/microsoft-rocketbox}
if [ ! -x "$B" ]; then
  mkdir -p /opt/blender && (cd /opt/blender && curl -sSL -o b.tar.xz https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf b.tar.xz && rm b.tar.xz)
fi
python3 -c "import PIL, numpy" 2>/dev/null || pip install -q pillow numpy

# generated textures and fonts are committed (assets/); copy them where the build looks
mkdir -p "$ZW/tex" "$ZW/fonts"; cp -u "$HERE"/assets/tex/*.png "$ZW/tex/"; cp -u "$HERE"/assets/fonts/*.ttf "$ZW/fonts/"

# Rocketbox avatars (MIT): Zach plus whoever the requested sets name
AVS="Male_Adult_06"
for s in "$@"; do AVS="$AVS $(grep -o "\(Male\|Female\)_Adult_[0-9][0-9]\|\(Medical\|Business\)_\(Male\|Female\)_[0-9][0-9]" "$HERE/set_$s.py" | sort -u | tr '\n' ' ')"; done
if [ ! -d "$ROCKETBOX/.git" ]; then
  mkdir -p "$(dirname "$ROCKETBOX")"
  git clone -q --filter=blob:none --no-checkout https://github.com/microsoft/microsoft-rocketbox "$ROCKETBOX"
  git -C "$ROCKETBOX" sparse-checkout init --no-cone
  git -C "$ROCKETBOX" sparse-checkout set /README.md
  git -C "$ROCKETBOX" checkout -q
fi
for av in $(echo $AVS | tr ' ' '\n' | sort -u); do
  case $av in Medical_*|Business_*) g=Professions;; *) g=Adults;; esac
  [ -d "$ROCKETBOX/Assets/Avatars/$g/$av" ] || git -C "$ROCKETBOX" sparse-checkout add "/Assets/Avatars/$g/$av/"
done

# Poly Haven (CC0) models and HDRIs the requested sets name
for s in "$@"; do
  for m in ClassicNightstand_01 carved_wooden_elephant decorative_book_set_01 dining_chair_02 industrial_microscope \
           metal_office_desk modern_coffee_table_01 potted_plant_01 potted_plant_02 sofa_03 street_lamp_01 throw_pillows_01; do
    grep -q "'$m'" "$HERE/set_$s.py" && python3 "$HERE/../../tools/polyhaven.py" "$ZW/ph" model $m 1k > /dev/null
  done
  for h in photo_studio_loft_hall wide_street_01; do
    grep -q "'$h'" "$HERE/set_$s.py" && python3 "$HERE/../../tools/polyhaven.py" "$ZW/ph" hdri $h 2k > /dev/null
  done
done

# build each set (again when any source is newer than its .blend)
for s in "$@"; do
  out="$ZW/film/set_$s.blend"
  if [ ! -f "$out" ] || [ -n "$(find "$HERE"/*.py "$HERE"/../*.py -newer "$out" 2>/dev/null)" ]; then
    "$B" -b --factory-startup -P "$HERE/build.py" -- $s "$out" > "$ZW/film/build_$s.log" 2>&1 || true
    grep -q SAVED "$ZW/film/build_$s.log" || { echo "build of $s failed"; tail -20 "$ZW/film/build_$s.log"; exit 1; }
    echo "built $s"
  fi
done
echo SETUP-OK
