#!/bin/bash
# Fresh machine -> ready to render the Meme Royale video from the repo alone. Idempotent. Leaves Blender 4.2.3 and $MRV/lib/chars.blend.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); COM=$(cd "$HERE/../.." && pwd); export MRV=${MRV:-/root/mrv}
B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
if [ ! -x "$B" ]; then
  mkdir -p /opt/blender && (cd /opt/blender && curl -sSL -o b.tar.xz https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf b.tar.xz && rm b.tar.xz)
fi
"$B" -b --version > /dev/null 2>&1 || (apt-get update -qq; apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 libice6) > /dev/null 2>&1 || true
"$B" -b --version | head -1
python3 -c "import PIL, numpy, scipy, OpenEXR" 2>/dev/null || pip install -q pillow numpy scipy OpenEXR || pip install -q --break-system-packages pillow numpy scipy OpenEXR
mkdir -p "$MRV/lib"
[ -s "$MRV/lib/chars.blend" ] || (cd "$COM" && "$B" -b --factory-startup -P tools/assets.py -- build comeback/models noobpro/models/units.json "$MRV/lib/chars.blend" > "$MRV/lib/build.log" 2>&1)
[ -s "$MRV/lib/chars.blend" ] || { tail -20 "$MRV/lib/build.log"; exit 1; }
echo SETUP-OK
