#!/bin/bash
pkill -f "render_queue.sh"
pkill -f "rb_render.py"
pkill -f "_tools/run_x.sh"
pkill -f "\-b REBORN_EP01_ULTIMATE/out/blend"
sleep 2
pkill -9 -f "blender -b REBORN_EP01_ULTIMATE"
pkill -9 Xvfb
exit 0
