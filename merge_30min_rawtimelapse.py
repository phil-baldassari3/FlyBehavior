#!/usr/bin/env python

"""
Program for merging a 30 fps video to a 1 fps video and outputting a final
combined 1 fps video.

Usage:

./merge_30min_rawtimelapse.py <30fps video> <1fps timelapse>
"""

import os, sys
import vidmerge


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
    `merge_videos` function from my `vidmerge` module. The merged final output video
    will be saved in the same directory as the 30 fps video
    """

    #parsing command line arguments
    if len(sys.argv) != 3:
        print("Usage: ./merge_30min_rawtimelapse.py <30fps video> <1fps timelapse>")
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
    vidmerge.merge_videos(vid30, rawtimelapse, merged_vid_path)
    print("Done!")


if __name__ == "__main__":
    main()
