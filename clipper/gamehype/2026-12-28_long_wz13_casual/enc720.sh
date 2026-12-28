#!/bin/bash
# enc720.sh in.mp4 out.mp4
set -e
ffmpeg -v error -y -i "$1" -vf scale=1280:720:flags=lanczos -c:v libx264 -preset medium -b:v 3500k -pass 1 -passlogfile /tmp/claude-0/p_$$ -an -f mp4 /dev/null
ffmpeg -v error -y -i "$1" -vf scale=1280:720:flags=lanczos -c:v libx264 -preset medium -b:v 3500k -pass 2 -passlogfile /tmp/claude-0/p_$$ -af loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$2"
