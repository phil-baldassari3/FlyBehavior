#!/usr/bin/env python

"""
Python module that uses YOLO26 to run a single class detection model on
a input video and output the detection data as a dataframe
"""

from ultralytics import YOLO
from typing import Annotated, Any
import torch
import pandas as pd


### Classes ###
class Box:
    def __init__(self, frame, bbox, conf):
        """
        Class for a object that contains all the data to represent a Yolo detection

        Attributes:
            frame (int): number of frame the detect was made in (note these are 1-based)
            x1 (float): the first x coordinate of the bounding box
            y1 (float): the first y coordinate of the bounding box
            x2 (float): the second x coordinate of the bounding box
            y2 (float): the second y coordinate of the bounding box
            conf (float): the dection's Yolo confidence score
            x (float): the midpoint between the bbox x coordinates
            y (float): the midpoint between the bbox y coordinates
        """

        self.frame = frame
        self.x1 = float(bbox[0])
        self.y1 = float(bbox[1])
        self.x2 = float(bbox[2])
        self.y2 = float(bbox[3])
        self.conf = conf
        self.x = (self.x1 + self.x2) / 2
        self.y = (self.y1 + self.y2) / 2


### Helper Functions ###
def _make_boxes(frame: int, frame_bboxes: Annotated[torch.Tensor, torch.float32], frame_confs: Annotated[torch.Tensor, torch.float32]) -> list[Box]:
    """
    Helper function takes in a frame number, bounding box data from that frame,
    and confidence score data for that frame and outputs a list of `Box` types
    that each represent a detection made in the input frame. If no detections 
    are present the function returns an empty list.

    :param frame: the current frame number
    :param frame_bboxes: tensor of bounding box data for all detections in the frame
    :param frame_confs: tensor of detection confidence scores for the frame

    :returns: list of `Box` objects
    """

    #set empty list for frame's detections to go into as Box objects
    frame_detections: list[Box] = []

    #iterate through frame's detections and grab data
    for idx in range(len(frame_bboxes)):
        bbox_data = frame_bboxes[idx]
        conf_score = float(frame_confs[idx])

        #create Box object for detection
        box_obj: Box = Box(frame, bbox_data, conf_score)

        #append Box to list
        frame_detections.append(box_obj)

    return frame_detections


def _make_df(list_of_boxes: list[Box]) -> pd.DataFrame:
    """
    Helper function takes a list of `Box` objects and returns a pandas dataframe
    of all the detections in the list. The column names are the attributes of the
    `Box` class and each row is a detection

    :param list_of_boxes: list of `Box` objects, one for each detection

    :returns: dataframe of detections with the columns: frame, x1, y1, x2, y2, conf, x, and y
    """

    #unpack each Box into a list of dictionarys
    list_of_dicts: list[dict[str,Any]] = [vars(b) for b in list_of_boxes]

    #convert to df
    df = pd.DataFrame(list_of_dicts)

    #sort by frame number just in case
    df.sort_values(by="frame", inplace=True)

    return df






### Module Function ###
def run_detector(model_file: str, video: str, conf_threshold: float, iou_threshold: float, save_yolo_video: bool=False, computing_device: str="mps") -> pd.DataFrame:
    """
    Function runs a given YOLO26 single class detection model on an input video and returns
    a dataframe of detections per frame.

    :param model_file: path to pretrained model file (.pt)
    :param video: path to video file to run detection model on
    :param save_yolo_video: (optional, default=False) Do you want to save an output video with annotated detections?
    :param computing_device: (optional, default="mps") What device should the model run on? Default is Apple Metal GPU

    :returns: dataframe with the columns 'frame', 'x1', 'y1', 'x2', 'y2', 'conf', 'x', 'y' and a row for each behavior detection (see `detector.Box` docstring for column definitions)
    """

    #set empty list for dections to go into as Box objects
    all_detections: list[Box] = []

    #run model on video
    model = YOLO(model_file)
    results: Any = model.predict(
        source=video,
        stream=True,
        save=save_yolo_video,
        conf=conf_threshold,
        iou=iou_threshold,
        end2end=False, #older head that still uses a post-processing nms step to remove overlaping detections
        device=computing_device
        )

    #iterating through results per frame
    for idx, r in enumerate(results):

        #grab frame number, boxes, and confidences
        frame = idx + 1
        bboxes: Any = r.boxes.xyxy
        confidences: Any = r.boxes.conf

        #parse detections
        frame_boxes: list[Box] = _make_boxes(frame, bboxes, confidences)

        #append detections to master list
        all_detections += frame_boxes

    #convert list of Boxes to dataframe
    detections_df: pd.DataFrame = _make_df(all_detections)

    return detections_df




#test
if __name__ == "__main__":
    def main():
        df = run_detector(
            "/Users/philipbaldassari/Desktop/yolo_test/best.pt",
            "/Users/philipbaldassari/Desktop/yolo_test/test_video.mov",
            0.05, 0.001
            )

        df.to_csv("detecttest2.csv", index=False)

    main()