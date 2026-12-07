from ultralytics import YOLO
import pandas as pd
import os


def _find_box_midpoint(bounding_box_tensor):
    """
    Helper function that takes in a YOLO dectection bounding box from
    result.boxes.xyxy and outputs a midpoint coordinate

    :param bounding_box_tensor: tensor of bounding box coordinates ([x1, y1, x2, y2])
    :type bounding_box_tensor: torch.float32

    :returns: x and y coordinate for midpoint
    :rtype: float, float
    """

    #grab box coordinates
    x1 = float(bounding_box_tensor[0])
    y1 = float(bounding_box_tensor[1])
    x2 = float(bounding_box_tensor[2])
    y2 = float(bounding_box_tensor[3])

    #compute midpoint coordinates
    x_mid = (x1 + x2) / 2
    y_mid = (y1 + y2) / 2

    return x_mid, y_mid

class box:
    def __init__(self,frame, x1, y1, x2, y2, conf):
        self.frame = frame
        self.x1 = x1
        self.x2 = x2
        self.y1 = y1
        self.y2 = y2
        self.conf = conf
        self.midx = (x1+x2)/2
        self.midy = (y1+y2)/2

def make_box(frame_num, frame_bbox, frame_confidence):
    ...
    return mybox

def _process_detection_data(frame_num, frame_bboxes, frame_confidences):
    """
    Helper function loops throught he detections for a frame and outputs the
    necessary detection data as lists (element per detection)

    :param frame_num: the current frame number
    :param frame_bboxes: tensor of bounding box coordinates for all detection in the frame
    :param frame_confidences: tensor of confidence scores for all detection in the frame

    :type frame_num: int
    :type frame_bboxes: torch.float32
    :type frame_confidences: torch.float32

    :returns: lists of frame number, midpoint x coordinates, midpoint y coordinates, and confidences scores. 
    These lists will be the same length, one element for each detection
    :rtype: list, list, list, list
    """

    #setting empty lists to append data to
    mid_xs = []
    mid_ys = []
    confs = []
    bounding_boxes = []

    #iterate through detections
    for idx in range(len(frame_bboxes)):
        bbox = frame_bboxes[idx]
        conf = float(frame_confidences[idx])
        #convert bounding box to midpoint
        x, y = _find_box_midpoint(bbox)
        #append data to lists
        mid_xs.append(x)
        mid_ys.append(y)
        confs.append(conf)

        x1 = float(bbox[0])
        y1 = float(bbox[1])
        x2 = float(bbox[2])
        y2 = float(bbox[3])
        d = {"x1":x1, "y1":y1, "x2":x2, "y2":y2}
        bounding_boxes.append(d)

    #create list of frame number the same length at frame_bboxes
    frame_ls = [frame_num for i in range(len(frame_bboxes))]

    return frame_ls, mid_xs, mid_ys, confs, bounding_boxes




def run_detection_model(model_file, video, save_video=False, computing_device="mps"):
    """
    Function runs a single class YOLO detection model on a video and stores detection
    data in a dataframe with the columns: "y", "x", "frame", "confidence". Note that
    bounding box coordinates output from the detection model are converted to midpoints.
    Note that the YOLO model is run with a minimum confidence of 0.05 to avoid too many 
    spurrious detections while still allowing low confidence detections to be saved. 
    Minimum iou is also lowered to 0.25 to prevent duplicate detections

    :param model_file: path to pretrained model file (.pt)
    :param video: path to video file to run detection model on
    :param save_video: (optional, default=False) Do you want to save an output video with annotated detections?
    :param computing_device: (optional, default="mps") What device should the model run on? Default is Apple Metal GPU

    :type model_file: str
    :type video: str
    :type save_video: bool
    :type computing_device: str

    :returns: Dataframe of detections
    :rtype: pandas.DataFrame
    """

    #create empty lists to store data
    ys = []
    xs = []
    boxes_ls = []
    frames = []
    confs = []

    #load model
    model = YOLO(model_file)

    #run model on video
    results = model.predict(source=video, stream=True, save=save_video, conf=0.05, iou=0.001, end2end=False, device=computing_device)

    #iterating through results
    for idx, r in enumerate(results):

        #grab frame number, boxes, and confidences
        frame = idx + 1
        bboxes = r.boxes.xyxy
        confidences = r.boxes.conf

        #add detection data to lists (if detections exist in current frame)
        if len(bboxes) != 0:
            frame_nums, frame_xs, frame_ys, frame_confs, boxes = _process_detection_data(frame, bboxes, confidences)
            frames += frame_nums
            xs += frame_xs
            ys += frame_ys
            confs += frame_confs
            boxes_ls += boxes

        else:
            continue

    #create results df
    df_dict = {"y":ys, "x":xs, "frame":frames, "confidence":confs, "bounding_box":boxes_ls}
    df = pd.DataFrame(df_dict)

    return df

def run2(...):
    boxes = []
    for idx, r in enumerate(results):
        boxes += make_boxes(idx, r))
    return boxestodf(boxes)

def boxtodict(box):
    return {"x1": box.x1 ...}

def boxesdicttodf(boxesdicts):
    return pd.DataFrame(boxesdicts)

def boxestodf(boxes):
    dicts = [vars(box) for box in boxes]

    for box in boxes:
        boxdict = vars(box)
        
    return pd.DataFrame(dicts)


def save_raw_detections(detection_df, output_name):
    """
    Function takes in the dataframe made by `run_detection_model()` and saves it
    as a csv file of a given name

    :param detection_df: dataframe of detections with the columns: "y", "x", "frame", and "confidence"
    :param output_name: name of output csv (do not include ".csv")

    :type detection_df: pandas.DataFrame
    :type output_name: str

    :returns: None
    """

    detection_df.to_csv(f"{output_name}.csv", index=False)








os.chdir("/Users/philipbaldassari/Desktop/yolo_test")
detection_data = run_detection_model(
    "/Users/philipbaldassari/Desktop/yolo_test/best.pt",
    "/Users/philipbaldassari/Desktop/yolo_test/test_video.mov",
    save_video=True
)


save_raw_detections(detection_data, "detection_test")

