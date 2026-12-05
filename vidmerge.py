#!/usr/bin/python3

"""
Module for merging 30fps and 1fps videos into a single 1fps video and for naming Raspberry Pi recording files
"""

import cv2
import os
from datetime import datetime




def merge_videos(continuous_video, timelapse_video, final_output):
    """
    Function uses OpenCV to stream through the 30-min 30 fps video and grab every 30th frame (1 fps)
    and prepend these frames to the 11.5-hr 1 fps video to output a 12-hr 1 fps video.

    :param continuous_video: path to 30-min video
    :param timelapse_video: path to 11.5-hr video
    :param final_output: name or path to output video, include the file extension

    :type continuous_video: str
    :type timelapse_video: str
    :type final_output: str
    """

    #open final output video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    vid_out = cv2.VideoWriter(final_output, fourcc, 30.0, (1296, 1296))


    #opening 30-min video and iterate through video frames
    cap_continuous = cv2.VideoCapture(continuous_video)
    if not cap_continuous.isOpened():
        raise FileNotFoundError(f"Could not open {continuous_video}")

    frame_counter = 0
    while cap_continuous.isOpened():
        ret, frame  = cap_continuous.read()
        if not ret:
            break
        if (frame_counter % 30) == 0:
            #add frame to new video
            vid_out.write(frame)
        frame_counter += 1
    cap_continuous.release()


    #opening 11.5-hr video and iterate through video frames
    cap_timelapse = cv2.VideoCapture(timelapse_video)
    if not cap_timelapse.isOpened():
            raise FileNotFoundError(f"Could not open {timelapse_video}")

    while cap_timelapse.isOpened():
        ret, frame  = cap_timelapse.read()
        if not ret:
            break
        #add frame to new video
        vid_out.write(frame)
    cap_timelapse.release()


    vid_out.release()



def get_timestamp():
    """
    Function uses the datetime module to return a timestamp string to be used
    in the filename for an output video file. The format is "M-D-Y_H.M.S"

    :returns: timestamp string
    :rtype: str
    """

    timestamp = datetime.now().strftime("%x_%X").replace("/", "-").replace(":", ".")

    return timestamp



def get_output_video_names(path_to_save_dir):
    """
    Function uses the get_timestamp() function to return a timestamp string to be 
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

    #get timestamp for filenames
    timestr = get_timestamp()

    #generate output file paths
    out_30min = os.path.join(path_to_save_dir, f"{timestr}_30min_continous.mp4")
    out_raw = os.path.join(path_to_save_dir, "raw_timelapse_videos", f"{timestr}_11.5hr_timelaspe.h264")
    out_12hr = os.path.join(path_to_save_dir, f"{timestr}_12hr_timelapse.mp4")

    return out_30min, out_raw, out_12hr

