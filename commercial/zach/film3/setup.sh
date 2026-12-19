#!/bin/bash
# Prepare a fresh machine to build and render sets of film 3 from the repo alone. Idempotent.
#   ./setup.sh SET [SET...]      e.g. ./setup.sh gamer arena
# Leaves: Blender 4.2.3, the Rocketbox avatars those sets name, Poly Haven assets, $ZW/tex + $ZW/tex3 + $ZW/fonts,
# $ZW/f3w/set_<SET>.blend (rebuilt when any source is newer).
set -e
HERE=$(cd "$(dirname "$0")" && pwd); FILM="$HERE/../film"; FILM2="$HERE/../film2"; export ZW=${ZW:-/root/zach_work}
mkdir -p "$ZW/f3w" "$ZW/ph"
B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
export ROCKETBOX=${ROCKETBOX:-/home/user/microsoft/microsoft-rocketbox}
if [ ! -x "$B" ]; then
  mkdir -p /opt/blender && (cd /opt/blender && curl -sSL -o b.tar.xz https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf b.tar.xz && rm b.tar.xz)
fi
python3 -c "import PIL, numpy" 2>/dev/null || pip install -q pillow numpy

# fonts and film 1/2 textures are committed; film 3's are generated (gfx3.py) plus the committed bed still for the studio
mkdir -p "$ZW/tex" "$ZW/tex3" "$ZW/fonts"
cp -u "$FILM"/assets/tex/*.png "$ZW/tex/"; cp -u "$FILM2"/assets/tex/*.png "$ZW/tex/"; cp -u "$FILM2"/assets/tex/*.json "$ZW/tex/" 2>/dev/null || true
cp -u "$FILM"/assets/fonts/*.ttf "$ZW/fonts/"
[ -f "$ZW/tex3/f3_count_9.png" ] && [ ! "$HERE/gfx3.py" -nt "$ZW/tex3/f3_count_9.png" ] || python3 "$HERE/gfx3.py" "$ZW/fonts" "$ZW/tex3" > /dev/null
cp -u "$HERE"/assets/tex3/*.png "$ZW/tex3/" 2>/dev/null || true

srcs() { echo "$HERE/f3_$1.py"; [ "$1" = history ] && echo "$FILM2/f2_history.py $FILM2/look.py"; true; }

# Rocketbox avatars (MIT): Zach plus whoever the requested sets name
AVS="Male_Adult_06"
for s in "$@"; do AVS="$AVS $(cat $(srcs $s) | grep -o "\(Male\|Female\)_\(Adult\|Child\)_[0-9][0-9]\|\(Medical\|Business\|Security\|Construction\|Military\)_\(Male\|Female\)_[0-9][0-9]" | sort -u | tr '\n' ' ')"; done
if [ ! -d "$ROCKETBOX/.git" ]; then
  mkdir -p "$(dirname "$ROCKETBOX")"
  git clone -q --filter=blob:none --no-checkout https://github.com/microsoft/microsoft-rocketbox "$ROCKETBOX"
  git -C "$ROCKETBOX" sparse-checkout init --no-cone
  git -C "$ROCKETBOX" sparse-checkout set /README.md
  git -C "$ROCKETBOX" checkout -q
fi
for av in $(echo $AVS | tr ' ' '\n' | sort -u); do
  case $av in *_Child_*) g=Children;; Medical_*|Business_*|Security_*|Construction_*|Military_*) g=Professions;; *) g=Adults;; esac
  [ -d "$ROCKETBOX/Assets/Avatars/$g/$av" ] || git -C "$ROCKETBOX" sparse-checkout add "/Assets/Avatars/$g/$av/"
done

# Poly Haven (CC0) models and HDRIs the requested sets name
for s in "$@"; do
  for m in carved_wooden_elephant; do
    cat $(srcs $s) | grep -q "'$m'" && python3 "$HERE/../../tools/polyhaven.py" "$ZW/ph" model $m 1k > /dev/null
  done
  for h in approaching_storm qwantani_night_puresky the_sky_is_on_fire qwantani_sunrise_puresky small_harbour_sunset; do
    cat $(srcs $s) | grep -q "'$h'" && python3 "$HERE/../../tools/polyhaven.py" "$ZW/ph" hdri $h 2k > /dev/null
  done
done

# build each set (again when any source is newer than its .blend)
for s in "$@"; do
  out="$ZW/f3w/set_$s.blend"
  if [ ! -f "$out" ] || [ -n "$(find "$HERE"/*.py "$FILM"/*.py "$FILM2"/f2_history.py "$HERE"/../*.py -newer "$out" 2>/dev/null)" ]; then
    "$B" -b --factory-startup -P "$HERE/build.py" -- $s "$out" > "$ZW/f3w/build_$s.log" 2>&1 || true
    grep -q SAVED "$ZW/f3w/build_$s.log" || { echo "build of $s failed"; tail -20 "$ZW/f3w/build_$s.log"; exit 1; }
    echo "built $s"
  fi
done
echo SETUP-OK
