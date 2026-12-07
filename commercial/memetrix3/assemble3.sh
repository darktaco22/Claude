#!/bin/bash
# Assemble THE MEMETRIX III from the render-worker branches. Run in a fresh session (needs ~1.5 GB of disk), on a
# claude/mx3-r* branch:   cd commercial/memetrix3 && ./assemble3.sh
#
# 1. frames: frames3/ from every claude/mx3-r* branch, oldest branch head first, so the newest render of a frame wins
# 2. sounds: fetch_assets.py sound (Oculus Audio Pack, CC BY 4.0) into $W/ext3
# 3. the 2D parts: cards3.py (title, closing, post-credits) straight into the frames root
# 4. finish3.py with every sequence (refuses to run if any film frame is missing)
# 5. contact sheets per sequence + the mp4 in 90 MB parts, committed to this branch under final/ and pushed
set -e
cd "$(dirname "$0")"
TOP=$(git rev-parse --show-toplevel)
BR=$(git branch --show-current)
case "$BR" in claude/mx3-r*) ;; *) echo "on branch '$BR', not claude/mx3-rN: run git checkout -b claude/mx3-rN first"; exit 1;; esac
export W=${W:-$HOME/mx_work}
ROOT=${ROOT:-$HOME/mx3_frames}
OUT=${OUT:-$HOME/mx3_out}
mkdir -p "$W" "$ROOT" "$OUT"

echo "== frames"
for b in $(git ls-remote --heads origin 'claude/mx3-r*' | awk '{print $2}' | sed 's#refs/heads/##'); do
  for i in 1 2 3 4; do git fetch -q --depth=1 origin "$b" && break; sleep $((2**i)); done
  echo "$(git log -1 --format=%ct FETCH_HEAD) $b $(git rev-parse FETCH_HEAD)"
done | sort -n > "$OUT/branches.txt"
while read -r ts b sha; do
  if git cat-file -e "$sha:commercial/memetrix3/frames3" 2>/dev/null; then
    git -C "$TOP" archive "$sha:commercial/memetrix3/frames3" | tar -x -C "$ROOT"
    echo "  frames from $b"
  fi
done < "$OUT/branches.txt"
# frames rendered in the main session (sword 152-303, stairfight) sit on claude/mx3-bundle under frames3/; that
# branch also holds the big scene bundles, so fetch it without blobs and let archive pull only the frames it reads
git fetch -q --depth=1 --filter=blob:none origin claude/mx3-bundle
BSHA=$(git rev-parse FETCH_HEAD)
if git cat-file -e "$BSHA:frames3" 2>/dev/null; then
  nfill=0
  for s in $(git ls-tree --full-tree --name-only "$BSHA:frames3"); do     # (--full-tree: we run from a subdirectory)
    mkdir -p "$ROOT/$s"
    for f in $(git ls-tree --full-tree --name-only "$BSHA:frames3/$s"); do
      if [ ! -f "$ROOT/$s/$f" ]; then git cat-file blob "$BSHA:frames3/$s/$f" > "$ROOT/$s/$f"; nfill=$((nfill+1)); fi
    done
  done
  echo "  $nfill gap frames from claude/mx3-bundle"
fi
for d in "$ROOT"/*/; do echo "  $(basename "$d"): $(ls "$d" | wc -l)"; done

echo "== sounds"
python3 -c "import soundfile" 2>/dev/null || pip install -q soundfile      # finish3 reads the voice wavs with it
python3 fetch_assets.py sound

echo "== 2D parts"
python3 cards3.py "$ROOT" title closing postcredits

echo "== finish"
WITH_COLD=1 WITH_URSA=1 WITH_SHRINE=1 WITH_CAPIT=1 WITH_DOGFIGHT=1 WITH_SELLWALL=1 WITH_DESERT=1 WITH_END=1 \
  python3 finish3.py "$ROOT" "$OUT/memetrix3.mp4"

echo "== deliver"
D=final
rm -rf "$D/sheets" "$D"/memetrix3.mp4.part* && mkdir -p "$D/sheets"     # (final/qc/ is kept: it holds the QC report)
python3 - "$ROOT" "$D/sheets" <<'EOF'
import json, os, sys
from PIL import Image, ImageDraw
root, out = sys.argv[1:3]
for name in sorted(os.listdir(root)):
    fs = sorted(os.listdir(os.path.join(root, name)))
    if not fs:
        continue
    picks = fs[::max(1, len(fs) // 24)][:24]
    w, h, cols = 320, 180, 6
    sheet = Image.new('RGB', (w * cols, h * ((len(picks) + cols - 1) // cols)))
    for i, f in enumerate(picks):
        im = Image.open(os.path.join(root, name, f)).convert('RGB').resize((w, h))
        ImageDraw.Draw(im).text((4, 4), f, fill=(255, 255, 0))
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(os.path.join(out, name + '.jpg'), quality=80)
EOF
cp "$OUT/branches.txt" "$D/"
(cd "$OUT" && sha256sum memetrix3.mp4 > memetrix3.mp4.sha256 && rm -f memetrix3.mp4.part* && split -b 90m -d memetrix3.mp4 memetrix3.mp4.part)
cp "$OUT"/memetrix3.mp4.part* "$OUT/memetrix3.mp4.sha256" "$D/"
git add -f "$D"
git commit -q -m "mx3 final: memetrix3.mp4 ($(du -h "$OUT/memetrix3.mp4" | cut -f1)) in parts + contact sheets"
for i in 1 2 3 4; do git push -q -u origin "HEAD:$BR" && break; sleep $((2**i)); done
echo "ASSEMBLY-DONE $(git rev-parse --short HEAD) $(du -h "$OUT/memetrix3.mp4" | cut -f1)"
