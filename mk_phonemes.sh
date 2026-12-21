#!/bin/bash

mkdir -p phonemes
NOTES=(A B C D E F G)
for semi in $(seq 0 6)
do
    note="${NOTES[$semi]}"
    pitch=$(calc -p "2^(((${semi}*2)-8)/12)")
    for len in $(seq 9)
    do
	tempo=$(calc -p "(14-${len})/10")
	ffmpeg -loglevel warning -ss 6.502 -to 10.740 -i raw_audio/creak1.mp3 -af "rubberband=pitch=${pitch}, rubberband=tempo=${tempo}" -vn -y "phonemes/1_C${note}${len}.wav"
    done
done

for semi in $(seq 0 6)
do
    note="${NOTES[$semi]}"
    pitch=$(calc -p "2^(((${semi}*2)-8)/12)")
    for len in $(seq 9)
    do
	tempo=$(calc -p "(14-${len})/10")
	ffmpeg -loglevel warning -ss 1.410 -to 3.138 -i raw_audio/creak2.mp3 -af "rubberband=pitch=${pitch}, rubberband=tempo=${tempo}" -vn -y "phonemes/2_C${note}${len}.wav"
    done
done

VOLUMES=(pp p mp f ff)
for vol in $(seq 0 4)
do
    dyn="${VOLUMES[$vol]}"
    volume=$(calc -p "(10+(${vol}-1))/10")
    for len in $(seq 9)
    do
	end=$(calc -p "10+(1.2*${len})")
	ffmpeg -loglevel warning -ss 10 -to "$end" -i raw_audio/rustle1.mp3 -af "volume=${volume}" -vn -y "phonemes/1_R${dyn}${len}.wav"
    done
done

for vol in $(seq 0 4)
do
    dyn="${VOLUMES[$vol]}"
    volume=$(calc -p "(10+(${vol}-3))/10")
    for len in $(seq 9)
    do
	end=$(calc -p "36+(0.8*${len})")
	ffmpeg -loglevel warning -ss 36 -to "$end" -i raw_audio/rustle2.mp3 -af "volume=${volume}" -vn -y "phonemes/2_R${dyn}${len}.wav"
    done
done

ffmpeg -loglevel warning -f lavfi -i "anullsrc=r=48000:cl=stereo" -t 0.25 phonemes/gap.wav
