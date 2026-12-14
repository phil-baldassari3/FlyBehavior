#!/usr/bin/env python

"""
Python module that takes in a dataframe of Yolo detections from the 
`run_detector` function in the `detector` module links these detections
into behavior bouts given certain thresholds.

`annotate_behavior_bouts`: function links detections using `trackpy` and
returns a dataframe of detections with an additional 'boutID' column
indicating which detections are part of which bout. The function also
returns a dataframe detailing summary data for each behavior bout including
bout duration and bout latency in units of frames

`annotate_video_with_bouts`: function takes the first dataframe output from
`annotate_behavior_bouts` and annotates the input video with a label on each
detected behavioral bout to output an annotated mp4 video file
"""

import trackpy as tp #type: ignore[import-untyped]
import pandas as pd
import cv2


### Helper Functions ###
def _ID_bouts(track_df: pd.DataFrame) -> pd.DataFrame:
    """
    Helper function that takes in a dataframe of behavior bout trajectories linked
    with trackpy (contains a 'particle' column) and reIDs each particle so that 
    bouts are counted from 1 to # of bouts. Returns a the same dataframe with an added
    'boutID' columns

    :param track_df: Dataframe of linked detections returned from `tp.link` and `tp.filter_stubs`

    :returns: same input dataframe with an addition 'boutID' columns of re-numbered IDs
    """

    #list of particles
    part_col = track_df["particle"].to_list()
    unique_particles = list(set(part_col))
    sorted_particles = sorted(unique_particles)

    #generate dictionary of particle:ID (IDs are 1-based)
    IDs = {}
    for idx, p in enumerate(sorted_particles):
        IDs[p] = idx + 1

    #added ID column
    track_df["boutID"] = track_df["particle"].map(IDs)

    return track_df


def _find_bout_starts_and_ends(bout_track_df: pd.DataFrame) -> dict[int, list[int]]:
    """
    Helper function takes in a track dataframe with a 'boutID' column from the `_ID_bouts`
    function and finds the first and last frame for each boutID. This function is used in
    the `_summarize_bouts` function to return a dictionary of {boutID:[first_frame, last_frame]}

    :param bout_track_df: dataframe from the `_ID_bouts` function of bout tracks with renumbered boutIDs

    :returns: dictionary of boutID keys and 2 item lists for first and last frame as values: {boutID:[first_frame, last_frame]}
    """

    #set empty dictionary to fill with {boutID:[first_frame, last_frame]}
    bouts_dict: dict[int, list[int]] = {}

    #iterate through frame and boutID columns at the same time
    for frame, id in zip(bout_track_df["frame"], bout_track_df["boutID"]):
        #if id already in dictionary, update last frame
        if id in bouts_dict.keys():
            bouts_dict[id][-1] = frame
        #if id not in dictionary add it
        else:
            bouts_dict[id] = [frame, frame]

    return bouts_dict


def _find_bout_duration(start_frame: int, end_frame: int) -> int:
    """
    Helper function used in the `_summarize_bouts` function to calculate the
    duration of a bout in number of frames. There is a +1 added to the end-start 
    calculation since bout frames are inclusive at both ends

    :param start_frame: first frame where a bout is detected
    :param end_frame: last frame where a bout is detected

    :returns: duration of bout in number of frames
    """

    #frames are inclusive at both ends, so duration needs a +1
    dur = end_frame - start_frame + 1

    return dur


def _find_bout_latency(start_frame: int) -> int:
    """
    Helper function used in the `_summarize_bouts` function to calculate the
    latency of a bout in number of frames, i.e. how long it took from the begining 
    of the video for the bout to begin. The - 1 is because frames are 1-base counted

    :param start_frame: first frame where a bout is detected

    :returns: latency of bout in number of frames
    """ 

    #frames are 1-based
    lat = start_frame - 1

    return lat


def _summarize_bouts(bout_track_df: pd.DataFrame) -> pd.DataFrame:
    """
    Helper function takes in a track dataframe with a 'boutID' column from the `_ID_bouts`
    function and, using the `_find_bout_starts_and_ends`, `_find_bout_duration`, and
    `_find_bout_latency` functions, enerates a dataframe with the columns: 'BoutID', 
    'StartFrame', 'EndFrame', 'FrameDuration', and 'FrameLatency' with a row for each
    behavior bout

    :param bout_track_df: dataframe from the `_ID_bouts` function of bout tracks with renumbered boutIDs

    :returns: dataframe for summary data for each behavior bout
    """

    #find start and end frame for each bout
    bout_starts_ends_dict = _find_bout_starts_and_ends(bout_track_df)

    #set empty list to fill with a dictionary for each bout
    list_of_summary_dicts = []

    #iterate through bouts starts and ends and compute duration and latency
    for boutid, frame_list in bout_starts_ends_dict.items():

        #unpack start and end frames
        start = frame_list[0]
        end = frame_list[1]

        #add data for current bout's dict
        bout_summary_dict = {
            "BoutID": boutid,
            "StartFrame": start,
            "EndFrame": end,
            "FrameDuration": _find_bout_duration(start, end),
            "FrameLatency": _find_bout_latency(start)
        }
       
        #append dict to list of dicts
        list_of_summary_dicts.append(bout_summary_dict)

    #return final bout summary dataframe
    summ_df = pd.DataFrame(list_of_summary_dicts)

    return summ_df


def _convert_bout_df_to_perframe_dict(bout_tracks_df: pd.DataFrame) -> dict[int,list[tuple[float,float,int]]]:
    """
    Helper function takes in the linked tracks dataframe from `annotate_behavior_bouts` 
    and generates a dictionary where the keys are the frame numbers and the values are 
    lists of (x,y,boutID) tuples for each detection's coordinate. This is so the bouts
    can be plotted onto a video in the `annotate_video_with_bouts` function.

    :param bout_tracks_df: first returned dataframe from `annotate_behavior_bouts` function

    :returns: dictionary of {frame:[(x,y,boutID)]}
    """

    #find max frame number
    last_frame = max(bout_tracks_df["frame"].to_list())

    #making empty dictionary
    frame_dict: dict[int,list[tuple[float,float,int]]] = {i:[] for i in range(1,last_frame+1)}

    #iterate through dataframe and fill in dictionary
    for row in bout_tracks_df.itertuples():
        if isinstance(row.frame, int) and isinstance(row.x, float) and isinstance(row.y, float) and isinstance(row.boutID, int):
            frame_dict[row.frame].append((row.x, row.y, row.boutID))
        else:
            raise TypeError("at least one element of row is incorrent type")

    return frame_dict




### Module Function ###
def annotate_behavior_bouts(detection_df: pd.DataFrame, search_radius: int, linking_memory: int, min_bout_length: int, conf_threshold: float=0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Function takes in a dataframe of behavior detections returned from the `run_detector` function in the `detector` module
    and links the detections together into bouts using `trackpy` using search_radius, linking_memory, and min_bout_length
    parameters defined below. You are also able to filter out detections below a given YOLO confidence score before linking, 
    the default is 0 for no filtering. The function returns 2 dataframes. The first is a dataframe of coordinates for each 
    behavior detection with an additional boutID column that givens an ID number to each behavior bout. The second is a dataframe 
    with summary data for each behavior bout including bout duration and bout latency in untis of frames.

    :param detection_df: dataframe with the columns 'frame', 'x1', 'y1', 'x2', 'y2', 'conf', 'x', 'y' and a row for each behavior detection
    :param search_radius: maximum distance in pixels for a detection to move and still be linked from frame to frame
    :param linking_memory: maximum number of frames for a detection to disappear and reappear and still be linked with the same particle number
    :param min_bout_length: minimum number of frames for a bout to be kept, below this duration, bouts will be filtered as they are too short
    :param conf_threshold: (default=0) YOLO confidence threshold below which to filter out detections before linking

    :returns: 
    1) dataframe with columns 'y', 'x', 'frame', 'particle', 'boutID' and a row for each behavior detection 
    2) dataframe with columns 'BoutID', 'StartFrame', 'EndFrame', 'FrameDuration', 'FrameLatency' and a row for each bout
    """

    #filter for confidences above given threshold
    filtered_detection_df = detection_df[detection_df["conf"] >= conf_threshold]

    #select required columns only in correct order for trackpy
    df_for_trackpy = filtered_detection_df[["y", "x", "frame"]]

    #link and filter
    linked_df = tp.link(df_for_trackpy, search_radius, memory=linking_memory)
    filtered_df = tp.filter_stubs(linked_df, threshold=min_bout_length)

    #generate output dataframes
    bout_tracks_df = _ID_bouts(filtered_df)
    bout_summary_df = _summarize_bouts(bout_tracks_df)

    return bout_tracks_df, bout_summary_df




def annotate_video_with_bouts(input_video: str, bout_tracks_df: pd.DataFrame, output_video: str):
    """
    Function outputs an output video with copulation bouts marked.
    
    :param input_video: path to video to be annotated
    :param bout_tracks_df: first returned dataframe from `annotate_behavior_bouts` function
    :param output_video: path to save annotated output video (use .mp4)
    """

    #setting annotation color in BGR
    RED = (0,0,255)

    print("Generating annotated video...")

    #convert linked dataframe into a dictionary of {frame:[(coordinates)]}
    framedictionary = _convert_bout_df_to_perframe_dict(bout_tracks_df)

    #opening input video
    vid_in = cv2.VideoCapture(input_video)
    if not vid_in.isOpened():
        raise FileNotFoundError(f"Could not open {input_video}")
    #find input video fps and size
    fps = vid_in.get(cv2.CAP_PROP_FPS)
    width = int(vid_in.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(vid_in.get(cv2.CAP_PROP_FRAME_HEIGHT))

    #open output video writer
    fourcc = cv2.VideoWriter.fourcc(*'mp4v')
    vid_out = cv2.VideoWriter(output_video, fourcc, fps, (width, height))

    #iterate through input video and output annotated frames
    frame_counter = 0
    while vid_in.isOpened():
        ret, frame  = vid_in.read()
        if not ret:
            break
        frame_counter += 1

        #add annotations to frame
        for x, y, id in framedictionary[frame_counter]:
            cv2.circle(frame, (int(x), int(y)), radius=5, color=RED, thickness=-1)
            cv2.putText(frame, str(id), (int(x)+7, int(y)+7), cv2.FONT_HERSHEY_SIMPLEX, 1, RED, 1, cv2.LINE_AA)

        #add frame to new video
        vid_out.write(frame)

    vid_in.release()
    vid_out.release()












#testing
if __name__ == "__main__":
    def main():
        input_df = pd.read_csv("/Users/philipbaldassari/Desktop/yolo_test/detecttest2.csv")
        tdf, sdf = annotate_behavior_bouts(input_df, 50, 300, 150, conf_threshold=0.5)
        print(tdf)
        print(sdf)


        annotate_video_with_bouts("/Users/philipbaldassari/Desktop/yolo_test/test_video.mov", tdf, "/Users/philipbaldassari/Desktop/yolo_test/ann_test_video.mp4")

    main()



