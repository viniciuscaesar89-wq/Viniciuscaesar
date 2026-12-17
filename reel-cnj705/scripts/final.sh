#!/bin/bash
# junta: render do HyperFrames + pessoa recortada por cima nas janelas de "texto atrás" + granulação + áudio
W=$1; OUT=$2
ffmpeg -v error -y -i $W/render.mp4 -i $W/proj/assets/base.mp4 -i $W/bmask.mp4 -i $W/mix.wav \
 -filter_complex "[0:v]format=gbrp,setsar=1[r];[1:v]format=gbrp,setsar=1[b];[2:v]format=gray,lutyuv=y=clip((val-16)*255/219\,0\,255),format=gbrp,setsar=1[m];[r][b][m]maskedmerge,noise=alls=3:allf=t,format=yuv420p[v]" \
 -map "[v]" -map 3:a -c:v libx264 -crf 20 -preset slow -maxrate 14M -bufsize 28M -profile:v high -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $OUT
