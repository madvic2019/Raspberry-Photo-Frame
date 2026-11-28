#!/bin/bash

export DISPLAY=:0
xset dpms force on s off
xset dpms 20000 20000 20000
pgrep 'FrameGeo'
if [ $? != 0 ]
then
source $HOME/Raspberry-Photo-Frame/venv/bin/activate
python3 $HOME/Raspberry-Photo-Frame/FrameGeo.py --config-file $HOME/.photo-frame --geouser madvic --dir-check 360 --waittime 20 --weather-time 0 --logfile /mnt/frododata/temp/FrameTest.log /mnt/frodomedia/photo/Fotos

fi

