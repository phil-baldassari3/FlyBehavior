#!/usr/bin/env bash
### Script to rsync videos from each Raspberry Pi to my computer

rsync -av rpi-0@10.120.38.220:/home/rpi-0/Desktop/copulation_assays_pi0 /Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/pi0
#rsync -av rpi-1@10.120.39.111:/home/rpi-1/Desktop/copulation_assays_pi1 /Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/pi1
rsync -av rpi-1@10.120.38.230:/home/rpi-1/Desktop/copulation_assays_pi1 /Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/pi1
rsync -av rpi-2@10.120.39.110:/home/rpi-2/Desktop/copulation_assays_pi2 /Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/pi2
rsync -av rpi-3@10.120.38.39:/home/rpi-3/Desktop/copulation_assays_pi3 /Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/pi3
rsync -av rpi-4@10.120.39.106:/home/rpi-4/Desktop/copulation_assays_pi4 /Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/pi4
#rsync -av rpi-5@10.120.39.105:/home/rpi-5/Desktop/copulation_assays_pi5 /Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/pi5
rsync -av rpi-5@10.120.38.227:/home/rpi-5/Desktop/copulation_assays_pi5 /Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/pi5
