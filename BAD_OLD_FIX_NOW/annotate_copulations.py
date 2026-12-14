import trackpy as tp
import cv2
import pandas as pd
import os


def _load_detection_data(csvfile):
    """
    Helper function loads in the detections csv file created by the `save_raw_detections()`
    function of detect_copulations.py as a dataframe

    :param csvfile: path to csv file of detection data
    :type csvfile: str

    :returns: dataframe of detections with the columns: "y", "x", "frame", and "confidence"
    :rtype: pandas.DataFrame
    """

    df = pd.read_csv(csvfile)

    return df


def _filter_by_confidence(detection_df, min_conf):
    """
    Helper function filters the detection dataframe to only keep 
    detections above a given confidence score

    :param detection_df: dataframe of detections with the columns: "y", "x", "frame", and "confidence"
    :param min_conf: minimum confidence score for detections to be kept. Scores range from 0.05-1

    :type detection_df: pandas.DataFrame
    :type min_conf: float

    :returns: filtered detection dataframe
    :rtype: pandas.DataFrame
    """

    filtered_df = detection_df[detection_df["confidence"] >= min_conf]

    return filtered_df

def reID_df(track_df):

    #list of particles
    part_col = track_df["particle"].to_list()
    unique_particles = list(set(part_col))
    sorted_particles = sorted(unique_particles)

    #generate dictionary of particle:ID
    IDs = {}
    for idx, p in enumerate(sorted_particles):
        IDs[p] = idx

    #added ID column
    track_df["ID"] = track_df["particle"].map(IDs)

    return track_df


# def _generate_list_of_BGR_colors(num_colors):
#     """
#     Helper function generates a list of BGR colors, one for each particle ID for video annotation

#     :param num_colors: number of particle IDs, used to make unique colors
#     :type num_colors: int

#     :returns: list of tuples of BGR colors
#     :rtype: list
#     """

#     #setting first color
#     current_color = [0,0,0]

#     #calculating color value increment based on how many IDs there are
#     color_increment = int((255*3) / num_colors)

#     #creating two color lists that will be concatted later to scramble every other color
#     color_list1 = []
#     color_list2 = []

#     #iterating through IDs and incrementing color values
#     for i in range(num_colors):
#         color_change_idx = i % 3
#         if i % 2 == 0:
#             current_color[color_change_idx] += color_increment
#             color_list1.append(tuple(current_color))
#         else:
#             current_color[color_change_idx] += color_increment
#             color_list2.append(tuple(current_color))

#     #combining lists
#     color_list = color_list1 + color_list2

#     return color_list



def _convert_linked_df_to_perframe_dict(linked_df):
    """
    Helper function takes in the linked dataframe and generates a dictionary
    where the keys are the frame numbers and the values are lists of (x,y,particle) tuples
    for each detection's coordinate and the color they should be plotted with in the video.

    :param linked_df: linked dataframe from `link_detections()` function
    :type linked_df: pandas.DataFrame

    :returns: dictionary of {frame:[(x,y,particle)]}
    :rtype: dict
    """

    #find max frame number
    last_frame = max(linked_df["frame"].to_list())

    #making empty dictionary
    frame_dict = {i:[] for i in range(1,last_frame+1)}

    #iterate through dataframe and fill in dictionary
    for row in linked_df.itertuples():
        frame_dict[row.frame].append((row.x, row.y, row.ID))

    return frame_dict


# def WITH_COLOR_convert_linked_df_to_perframe_dict(linked_df):
#     """
#     Helper function takes in the linked dataframe and generates a dictionary
#     where the keys are the frame numbers and the values are lists of (x,y,(BGR)) tuples
#     for each detection's coordinate and the color they should be plotted with in the video.

#     :param linked_df: linked dataframe from `link_detections()` function
#     :type linked_df: pandas.DataFrame

#     :returns: dictionary of {frame:[(x,y,(BGR color))]}
#     :rtype: dict
#     """

#     #find max frame number
#     last_frame = max(linked_df["frame"].to_list())

#     #find number of unique particles
#     particles = set(linked_df["particle"].to_list())
#     num_particles = len(particles)

#     #create list of unique BGR colors
#     BGR_list = _generate_list_of_BGR_colors(num_particles)

#     #create a particle:color dictionary
#     BGR_dict = {}
#     for idx, part in enumerate(particles):
#         BGR_dict[part] = BGR_list[idx]

#     #making empty dictionary
#     frame_dict = {i:[] for i in range(1,last_frame+1)}

#     #iterate through dataframe and fill in dictionary
#     for row in linked_df.itertuples():
#         frame_dict[row.frame].append((row.x, row.y, BGR_dict[row.particle]))

#     return frame_dict



def link_detections(detection_df, linking_memory, min_bout_length):
    """
    Function that takes in copulation detections and links them into copulation bouts.
    This function will take in the dectection dataframe and add a "particle" column
    which marks each copulation detection with a bout ID. Note that the "confidence"
    column is now removed.

    :param detection_df: dataframe of detections with the columns: "y", "x", "frame", and "confidence"
    :param linking_memory: number of frames a detection can disappear for and still be linked when reappearing
    :param min_bout_length: minumum number of frames of linked detections to be considered a bout and kept

    :type detection_df: pandas.DataFrame
    :type linking_memory: int
    :type min_bout_length: int

    :returns: dataframe of detection linked into bouts
    :rtype: pandas.DataFrame
    """

    #select required columns only
    detection_df = detection_df[["y", "x", "frame"]]

    #link and filter
    linked_detections = tp.link(detection_df, 50, memory=linking_memory)
    filtered_linked_detections = tp.filter_stubs(linked_detections, threshold=min_bout_length)

    IDed_linked_detections = reID_df(filtered_linked_detections)

    return IDed_linked_detections


def save_linked_detections(linked_df, output_name):
    """
    Function takes in the dataframe made by `run_detection_model()` and saves it
    as a csv file of a given name

    :param linked_df: dataframe of linked detections with the columns: "y", "x", "frame", and "particle"
    :param output_name: name of output csv (do not include ".csv")

    :type linked_df: pandas.DataFrame
    :type output_name: str

    :returns: None
    """

    linked_df.to_csv(f"{output_name}.csv", index=False)



def generate_annotated_video(input_video, linked_df, output_video):
    """
    Function outputs an output video with copulation bouts marked.

    :param input_video: path to video to be annotated
    :param linked_df: dataframe from `link_detections()` function
    :param output_video: path to save annotated output video (use .mp4)

    :type input_video: str
    :type linked_df: pandas.DataFrame
    :type output_video: str

    :returns: None
    """

    #setting annotation color in BGR
    RED = (0,0,255)

    print("Generating annotated video...")

    #convert linked dataframe into a dictionary of {frame:[(coordinates)]}
    framedictionary = _convert_linked_df_to_perframe_dict(linked_df)

    #open output video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    vid_out = cv2.VideoWriter(output_video, fourcc, 60.0, (1920, 1080))

    #opening input video
    vid_in = cv2.VideoCapture(input_video)
    if not vid_in.isOpened():
        raise FileNotFoundError(f"Could not open {input_video}")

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





os.chdir("/Users/philipbaldassari/Desktop/yolo_test")
detections = _load_detection_data("detection_test.csv")
filtered_detections = _filter_by_confidence(detections, 0.5)
linked_bouts = link_detections(filtered_detections, 300, 150)
save_linked_detections(linked_bouts, "linking_test")
generate_annotated_video("test_video.mov", linked_bouts, "annotated_video_test.mp4")


