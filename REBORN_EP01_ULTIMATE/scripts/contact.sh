#!/bin/bash
# builds out/contact_sheet.jpg from frames_all + final video
cd /workspace/chats/3a8aa068a3e1a9530870bd85
U=REBORN_EP01_ULTIMATE
FF=/opt/freebuff/ffmpeg/bin/ffmpeg
mkdir -p /tmp/cs; rm -f /tmp/cs/*.jpg; i=0
for f in 30 75 120 170 235 300 345 395 430 465 520 560 598 626 655 688 715 750 790 832 875 915 960 990 1012; do
  i=$((i+1)); cp $U/frames_all/$(printf %04d $f).jpg /tmp/cs/$(printf %03d $i).jpg
done
$FF -y -v error -framerate 1 -i /tmp/cs/%03d.jpg -vf "scale=480:270,tile=5x5:padding=4:margin=4:color=black" -frames:v 1 -q:v 3 $U/out/contact_sheet.jpg
