#!/usr/bin/python3

"""
Module for video recording with picamera2 on Raspberry Pi.
Currently the `record_and_process_videos` function is hardcoded to record a 30min, 30 fps video followed by a 11.5hr, 1fps video
"""

from picamera2 import Picamera2
from libcamera import controls
import vidmerge


def record_video(cam_obj, dur, fps, lens_position, output_name):
    """
    Function uses Picamera2 to record a video with a given duration, framerate, and lens focus.
    The image size is hard-coded to be a square of the largest possible size (1296x1296) for the 
    Raspberry Pi Camera Module 3 and hardcoded to record at 30 fps.

    :param cam_obj: instance of Picamera2()
    :param dur: duration of recording in seconds
    :param fps: recording framerate in frames per second
    :param lens_position: value used to set lens focus, units of diopters = 1/distance in meters
    :param output_name: name of output video, include path if not saving to current directory, include the file extension

    :type cam_obj: Picamera2
    :type dur: float
    :type fps: float
    :type lens_position: float
    :type output_name: str
    """

    #configure video
    vid_config = cam_obj.create_video_configuration(main={"size":(1296, 1296)}, controls={"FrameRate":fps})
    cam_obj.configure(vid_config)

    #set camera controls
    cam_obj.set_controls({"AfMode":controls.AfModeEnum.Manual, "LensPosition":lens_position})

    #record video
    cam_obj.start_and_record_video(output_name, duration=dur)




def record_and_process_videos(save_path, lp):
    """
    Function records a 30-min, 30fps video and saves it to the save_path directory
    then records a 11.5-hr, 1fps timelapse and saves it to the save_path/raw_timelapse_videos
    directory. Finally, the function takes every 30th frame from the 30-min video and prepends them to
    the timelapse video to output a final 12-hr, 1fps timelapse saved to the save_path directory. Note
    that if the save_path directory does not exist yet, it will be created.

    :param save_path: path to directory you want to save videos inside
    :param lp: value used to set lens focus, units of diopters = 1/distance in meters

    :type save_path: str
    :type lp: float
    """

    #initializing Picamera2 object
    picam = Picamera2()

    #get output names
    name_30, name_inter, name_12 = vidmerge.get_output_video_names(save_path)

    #record 30-min video
    record_video(picam, 1800, 30, lp, name_30)

    #record raw timelaspe
    record_video(picam, 41400, 1, lp, name_inter)

    #output final 12 hour timelapse
    vidmerge.merge_videos(name_30, name_inter, name_12)

    #turn off camera
    picam.close()
