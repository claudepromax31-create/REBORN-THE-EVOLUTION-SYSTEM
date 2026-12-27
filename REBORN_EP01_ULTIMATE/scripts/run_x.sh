#!/bin/bash
# usage: run_x.sh "command string"  -- runs command under a private Xvfb display with software GL
cd /workspace/chats/3a8aa068a3e1a9530870bd85
source _tools/env.sh
export PATH=$R/usr/bin:$PATH
mkdir -p /tmp/.X11-unix 2>/dev/null
S=/workspace/chats/3a8aa068a3e1a9530870bd85
D=$(( (BASHPID % 400) + 100 ))
export CMDLINE="$1"
export RB_DISPLAY=:$D
exec unshare -rm bash -c '
mount -t overlay overlay -o lowerdir=/usr/bin,upperdir='$S'/_tools/ovl/upper,workdir='$S'/_tools/ovl/work /usr/bin || { echo OVERLAY_FAIL; exit 3; }
rm -f /tmp/.X'$D'-lock /tmp/.X11-unix/X'$D' 2>/dev/null
Xvfb '$RB_DISPLAY' -screen 0 1920x1080x24 -nolisten tcp -xkbdir '$R'/usr/share/X11/xkb > '$S'/_tools/xvfb_$D.log 2>&1 &
XP=$!
sleep 3
DISPLAY='$RB_DISPLAY' LIBGL_ALWAYS_SOFTWARE=1 LIBGL_ALWAYS_INDIRECT=0 bash -c "$CMDLINE"
RC=$?
kill $XP 2>/dev/null
rm -f /tmp/.X'$D'-lock /tmp/.X11-unix/X'$D' 2>/dev/null
exit $RC
'
