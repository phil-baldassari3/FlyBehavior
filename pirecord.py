#!/usr/bin/env python

"""
Module for video recording with picamera2 on Raspberry Pi given a Picamera2 object,
a video duration, a framerate, a lens position (focus) and an output video file path
"""

from picamera2 import Picamera2
from libcamera import controls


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


