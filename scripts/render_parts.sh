#!/bin/bash
# Render a project in parts so a pause or crash only loses the part in progress; finished parts are skipped on re-run.
# usage: bash scripts/render_parts.sh <name> [parts=4]   (from the studio folder)
# Writes out/<name>_parts/partN.mp4 (muted), then out/<name>.mp4 with the mixed audio public/audio/<name>.wav.
set -e
NAME=$1; PARTS=${2:-4}
TOTAL=$(node -e "const p=require('./projects/$NAME/final.json');console.log(Math.round(p.shots.shots.reduce((a,x)=>a+x.frames,0)*(p.outFps??30)/30))")
[ "$TOTAL" -gt 0 ] 2>/dev/null || { echo "could not read the frame count"; exit 1; }
D=out/${NAME}_parts; mkdir -p $D; : > $D/list.txt
for ((k=0; k<PARTS; k++)); do
  a=$((TOTAL*k/PARTS)); b=$((TOTAL*(k+1)/PARTS-1))
  echo "file 'part$k.mp4'" >> $D/list.txt
  if [ -f $D/part$k.mp4 ]; then echo "PART $k done already ($a-$b)"; continue; fi
  echo "PART $k start ($a-$b)"
  npx remotion render src/index.ts Final $D/part$k.tmp.mp4 --props=projects/$NAME/final.json --gl=angle --crf=18 \
    --concurrency=2 --timeout=180000 --muted --frames=$a-$b > $D/part$k.log 2>&1
  mv $D/part$k.tmp.mp4 $D/part$k.mp4; echo "PART $k finished"
done
ffmpeg -y -loglevel error -f concat -safe 0 -i $D/list.txt -i public/audio/$NAME.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k out/$NAME.mp4
echo "DONE out/$NAME.mp4"
