#!/bin/bash
# contact.sh <mp4> <out.png> <t1> <t2> ...  : frames from the FINAL video -> contact sheet
mp4=$1; out=$2; shift 2; d=$(mktemp -d -p /tmp/claude-0/s/466858583335/scratchpad/fx); i=0
for t in "$@"; do ffmpeg -loglevel error -y -ss $t -i "$mp4" -frames:v 1 $d/f$(printf %02d $i).png; i=$((i+1)); done
python3 /home/user/mushtari-videos/trader/posts/2027-01-forex/src/sheet.py "$out" $d/f*.png; rm -rf $d
