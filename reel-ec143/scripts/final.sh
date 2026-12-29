#!/bin/bash
# junta: render do HyperFrames + áudio
W=$1; OUT=$2
ffmpeg -v error -y -i $W/render.mp4 -i $W/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -preset medium -maxrate 14M -bufsize 28M -profile:v high -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $OUT
