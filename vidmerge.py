#!/usr/bin/env python

"""
Module with single function `merge_videos` for merging 30fps and 1fps videos into a single 1fps video.
"""

import cv2


def merge_videos(continuous_video, timelapse_video, final_output):
    """
    Function uses OpenCV to stream through a 30 fps video and grab every 30th frame (1 fps)
    and prepend these frames to 1 fps video to output a combined 1 fps video.

    :param continuous_video: path to 30 fps video
    :param timelapse_video: path to 1 fps video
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




