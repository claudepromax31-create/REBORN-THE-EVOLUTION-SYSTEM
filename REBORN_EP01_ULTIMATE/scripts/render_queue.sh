#!/bin/bash
# usage: render_queue.sh <worker-name> "S16 S02 ..."
cd /workspace/chats/3a8aa068a3e1a9530870bd85
source _tools/env.sh
U=REBORN_EP01_ULTIMATE
name=$1; shift
for shot in $1; do
  echo "[$(date +%H:%M:%S)] WORKER $name START $shot" >> $U/out/logs/render_queue.log
  rm -f $U/out/logs/r_$shot.log
  timeout 3600 _tools/run_x.sh "$BLENDER -b $U/out/blend/$shot.blend -P $U/src/rb_render.py -- $shot $U/frames/$shot all" > $U/out/logs/r_$shot.log 2>&1
  echo "[$(date +%H:%M:%S)] WORKER $name END $shot rc=$? frames=$(ls $U/frames/$shot/*.jpg 2>/dev/null | wc -l)" >> $U/out/logs/render_queue.log
done
echo "[$(date +%H:%M:%S)] WORKER $name ALLDONE" >> $U/out/logs/render_queue.log
