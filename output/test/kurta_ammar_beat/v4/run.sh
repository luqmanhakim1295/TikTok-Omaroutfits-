#!/bin/bash
S=/tmp/claude-0/s/774047991975/scratchpad/ka
mk() { # name clip start outlen speed
  d=$(python3 -c "print(round($4*$5+0.05,3))")
  ffmpeg -y -loglevel error -ss $3 -t $d -i $S/raw/$2 -an -vf "setpts=PTS/$5,minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -t $4 -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p $S/slow/$1.mp4 && echo done $1
}
mk s0 IMG_1055.MOV 0.0 2.984 0.5 &
mk s1 IMG_1050.MOV 13.3 2.033 0.6 &
mk s2 IMG_1044.MOV 1.35 2.650 0.6 &
mk s3 IMG_1050.MOV 14.9 2.733 0.6 &
wait
mk s4 IMG_1054.MOV 24.0 1.967 0.6 &
mk s5 IMG_1050.MOV 44.9 2.017 0.6 &
mk s6 IMG_1050.MOV 24.6 2.000 0.6 &
mk s7 IMG_1050.MOV 5.5 3.217 0.5 &
wait
echo ALL
