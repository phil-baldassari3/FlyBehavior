#!/usr/bin/python3

"""Usage:

./merge_30min_rawtimelapse.py <30min video> <11.5hr timelapse>
"""

import cv2
import os, sys
from record_copulation_assay import merge_videos


def check_names(vid30min, timelapse):
    """
    Function checks the names of the input videos and makes sure their timestamps match.
    Returns a boolean value for whether the teimstamps match

    :param vid30min: path to 30 min video
    :param timelapse: path to raw timelapse video

    :returns: True if timestamps match and False if they do not
    """

    #getting timestamps
    basename_30min = vid30min.split("/")[-1].replace("_30min_continous.mp4", "")
    basename_timelapse = timelapse.split("/")[-1].replace("_11.5hr_timelaspe.h264", "")

    #check if timestamps are the same
    if basename_30min == basename_timelapse:
        same_experiment = True
    else:
        same_experiment = False

    return same_experiment


def get_final_output_path(vid30min):
    """
    Function generates the video merged output video path. The final output filename is
    the {timestamp}_12hr_timelapse.mp4 and is saved to the same directory as the 30 min video.

    :param vid30min: path to 30 min video

    :returns: path of merged output video
    """

    #get name
    basename = vid30min.split("/")[-1].replace("_30min_continous", "_12hr_timelapse")

    #get path to save to
    savepath = "/".join(vid30min.split("/")[:-1])

    #make final path
    final_path = os.path.join(savepath, basename)

    return final_path



def main():
    """
    Main function that merges the given 30 min video and 11.5 hour timelaspe using the 
    `merge_videos` function from record_copulation_assay.py. The merged final output video
    will be saved int he same directory as the 30 min video
    """

    #parsing command line arguments
    if len(sys.argv) != 3:
        print("Usage: ./merge_30min_rawtimelapse.py <30min video> <11.5hr timelapse>")
        sys.exit(1)
    
    vid30 = sys.argv[1]
    rawtimelapse = sys.argv[2]

    #checking if videos are from same experiment
    shall_we_proceed = check_names(vid30, rawtimelapse)
    if not shall_we_proceed:
        print("ERROR: Videos are not from same experiment!")
        sys.exit(1)

    #getting final output path
    merged_vid_path = get_final_output_path(vid30)

    #merging videos
    print(f"merging {vid30}\nand {rawtimelapse}\nand saving to {merged_vid_path}...")
    merge_videos(vid30, rawtimelapse, merged_vid_path)
    print("Done!")


if __name__ == "__main__":
    main()
