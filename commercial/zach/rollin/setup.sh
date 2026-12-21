#!/bin/bash
# Prepare a fresh machine to build and render sets of Dead Man Rollin' from the repo alone. Idempotent.
#   ./setup.sh SET [SET...]      sets: stage street shop ride
# Leaves: Blender 4.2.3, the Rocketbox avatars those sets name, Poly Haven assets, $ZW/tex + $ZW/fonts,
# $ZW/rvw/set_<SET>.blend (rebuilt when any source is newer).
set -e
HERE=$(cd "$(dirname "$0")" && pwd); FILM="$HERE/../film"; FILM2="$HERE/../film2"; export ZW=${ZW:-/root/zach_work}
mkdir -p "$ZW/rvw" "$ZW/ph" "$ZW/tex" "$ZW/fonts"
B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
export ROCKETBOX=${ROCKETBOX:-/home/user/microsoft/microsoft-rocketbox}
if [ ! -x "$B" ]; then
  mkdir -p /opt/blender && (cd /opt/blender && curl -sSL -o b.tar.xz https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf b.tar.xz && rm b.tar.xz)
fi
python3 -c "import PIL, numpy" 2>/dev/null || pip install -q pillow numpy
cp -u "$FILM"/assets/tex/*.png "$ZW/tex/"; cp -u "$FILM2"/assets/tex/*.png "$ZW/tex/" 2>/dev/null || true
cp -u "$FILM"/assets/fonts/*.ttf "$ZW/fonts/"

# Rocketbox avatars (MIT): Zach plus whoever the requested sets name
AVS="Male_Adult_06"
for s in "$@"; do AVS="$AVS $(grep -o "\(Male\|Female\)_Adult_[0-9][0-9]\|\(Medical\|Business\|Security\|Construction\|Military\)_\(Male\|Female\)_[0-9][0-9]" "$HERE/rv_$s.py" | sort -u | tr '\n' ' ')"; done
if [ ! -d "$ROCKETBOX/.git" ]; then
  mkdir -p "$(dirname "$ROCKETBOX")"
  git clone -q --filter=blob:none --no-checkout https://github.com/microsoft/microsoft-rocketbox "$ROCKETBOX"
  git -C "$ROCKETBOX" sparse-checkout init --no-cone
  git -C "$ROCKETBOX" sparse-checkout set /README.md
  git -C "$ROCKETBOX" checkout -q
fi
for av in $(echo $AVS | tr ' ' '\n' | sort -u); do
  case $av in Medical_*|Business_*|Security_*|Construction_*|Military_*) g=Professions;; *) g=Adults;; esac
  [ -d "$ROCKETBOX/Assets/Avatars/$g/$av" ] || git -C "$ROCKETBOX" sparse-checkout add "/Assets/Avatars/$g/$av/"
done

# Poly Haven (CC0)
PHY="$HERE/../../tools/polyhaven.py"
python3 "$PHY" "$ZW/ph" tex asphalt_02 2k > /dev/null
python3 "$PHY" "$ZW/ph" hdri cobblestone_street_night 2k > /dev/null
python3 "$PHY" "$ZW/ph" hdri qwantani_night_puresky 2k > /dev/null

# build each set (again when any source is newer than its .blend)
for s in "$@"; do
  out="$ZW/rvw/set_$s.blend"
  if [ ! -f "$out" ] || [ -n "$(find "$HERE"/*.py "$FILM"/*.py "$HERE"/../*.py "$HERE"/../film3/f3kit.py -newer "$out" 2>/dev/null)" ]; then
    "$B" -b --factory-startup -P "$HERE/build.py" -- $s "$out" > "$ZW/rvw/build_$s.log" 2>&1 || true
    grep -q SAVED "$ZW/rvw/build_$s.log" || { echo "build of $s failed"; tail -20 "$ZW/rvw/build_$s.log"; exit 1; }
    echo "built $s"
  fi
done
echo SETUP-OK
