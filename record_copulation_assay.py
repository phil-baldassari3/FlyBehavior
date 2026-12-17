#!/usr/bin/env python

"""
Program to record videos for a copulation assay for a given lens position (focus)
and path to directory in which to save the output video files. This assay records
a 30-min video at 30fps followed by a 11.5-hr timelapse at 1fps. These videos are
then stiched together to save a 12-hr timlapse at 1fps.

Usage:
./record_copulation_assay.py <lens position> <path/to/save/directory>
"""

import os
import sys
from datetime import datetime
from picamera2 import Picamera2
import pirecord
import vidmerge


def get_output_video_names(path_to_save_dir):
    """
    Function uses the `datetime` module to return a timestamp string to be 
    used in the filename for the output video files. The format is "M-D-Y_H.M.S" 
    The function then returns path names for the 30-min, raw 11.5-hr, and 
    the final 12-hr video. Note that this function will create the directory for
    the path you input if it does not already exist and will also create a subdiretory
    called "raw_timelapse_videos" (unless it already exists) to save the 
    11.5-hr timelapse video inside.

    :param path_to_save_dir: path to directory you want to save videos inside
    :type path_to_save_dir: str

    :returns: path names for the 30-min, raw 11.5-hr, and the final 12-hr video
    :rtype: (str, str, str)
    """

    #create directories if they dont already exist
    os.makedirs(os.path.join(path_to_save_dir, "raw_timelapse_videos"), exist_ok=True)

    #get timestamp for filenames formatted: "M-D-Y_H.M.S"
    timestr = datetime.now().strftime("%x_%X").replace("/", "-").replace(":", ".")

    #generate output file paths
    out_30min = os.path.join(path_to_save_dir, f"{timestr}_30min_continous.mp4")
    out_raw = os.path.join(path_to_save_dir, "raw_timelapse_videos", f"{timestr}_11.5hr_timelaspe.h264")
    out_12hr = os.path.join(path_to_save_dir, f"{timestr}_12hr_timelapse.mp4")

    return out_30min, out_raw, out_12hr


def record_and_process_videos(save_path, lp):
    """
    Function will open a Picamera2 object to record a 30-min, 30fps video saved to the save_path 
    directory then record a 11.5-hr, 1fps timelapse saved it to the save_path/raw_timelapse_videos
    directory. Videos are recorded using the `record_video` function from my `pirecord` module. 
    Finally, the function takes every 30th frame from the 30-min video and prepends them to
    the timelapse video to output a final 12-hr, 1fps timelapse saved to the save_path 
    directory using the `merge_videos` function from my `vidmerge` module. Note that if the 
    save_path directory does not exist yet, it will be created. Videos will be named with the 
    date and time at the start of the 30-min recording.

    :param save_path: path to directory you want to save videos inside
    :param lp: value used to set lens focus, units of diopters = 1/distance in meters

    :type save_path: str
    :type lp: float
    """

    #initializing Picamera2 object
    picam = Picamera2()

    #get output names
    name_30, name_11, name_12 = get_output_video_names(save_path)

    #record 30-min video
    pirecord.record_video(picam, 1800, 30, lp, name_30)

    #record raw timelaspe
    pirecord.record_video(picam, 41400, 1, lp, name_11)

    #output final 12 hour timelapse
    vidmerge.merge_videos(name_30, name_11, name_12)

    #turn off camera
    picam.close()









def main():

    #parsing command line arguments
    if len(sys.argv) < 3:
        print("Usage: ./record_copulation_assay.py <lens position> <path/to/save/directory>")
        sys.exit(1)
    lens_pos = float(sys.argv[1])
    savepath = str(sys.argv[2])

    #run recordings and processing
    record_and_process_videos(savepath, lens_pos)



if __name__ == "__main__":
    main()





