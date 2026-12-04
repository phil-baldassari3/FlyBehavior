#!/usr/bin/python3

"""Usage:

./record_copulation_assay.py <lens position> <path/to/save/directory>
"""

from picamera2 import Picamera2
from libcamera import controls
import cv2
import os, sys
from datetime import datetime
import pycam2_lib


def main():

    #parsing command line arguments
    if len(sys.argv) < 3:
        print("Usage: ./record_copulation_assay.py <lens position> <path/to/save/directory>")
        sys.exit(1)
    lens_pos = float(sys.argv[1])
    savepath = str(sys.argv[2])

    #run recordings and processing
    pycam2_lib.record_and_process_videos(savepath, lens_pos)






if __name__ == "__main__":
    main()





