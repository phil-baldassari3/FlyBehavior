#!/usr/bin/env python

"""
Quick script for going through the copulation_assay_experiment_log.xlsx table
and grabbing paths to the 12hr timelapses for the following classes:

1) mel to mel
2) sim to sim
3) hybrid to mel
4) hybrid to sim
5) mel to sim
6) sim to mel
"""

import pandas as pd
import re
import os



def get_video_path(video_name: str, pinumber: int) -> str:
    """
    Function returns the absolute path to the given video filename using the number of the pi it is saved on
    """

    base_path = "/Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/pi{pinum}/copulation_assays_pi{pinum}/"

    full_path = base_path.format(pinum=str(pinumber)) + video_name

    return full_path


def group_videos_by_cross(metadata_df: pd.DataFrame):
    """
    Function walks through metadata dataframe, finds the file paths for each 12hr video, and groups them by species cross
    """

    #setting empty lists  in a dict to group each path
    groups = {
        "melanogaster_melanogaster":[],
        "simulans_simulans":[],
        "hybrid_melanogaster":[],
        "hybrid_simulans":[],
        "melanogaster_simulans":[],
        "simulans_melanogaster":[]
    }


    #iterate through df
    for row in metadata_df.itertuples():
        cross_string = row.Female_Species + "_" + row.Male_Species
        #if re.search(r"no (fe)?males", cross_string):
        if "no males" in cross_string or "no females" in cross_string:
            continue
        pi = row.Raspberry_Pi
        vid = row.Filename_12hr
        vid_path = get_video_path(vid, pi)
        #append video path to dictionary
        groups[cross_string].append(vid_path)

    #make table for group counts and write files that list out the paths in each group
    with open("assay_cross_counts.csv", "w") as tbl:
        tbl.write("assay_cross,number_of_videos\n")
        
        for k,v in groups.items():
            tbl.write(f"{k},{len(v)}\n")

            with open(k + ".txt", "w") as pths:
                pths.write("\n".join(v) + "\n")






    



os.chdir("/Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos")

metadf = pd.read_excel("/Users/philipbaldassari/Desktop/Phadnis_Lab/mating_behavior/copulation_assay_videos/copulation_assay_experiment_log.xlsx")

group_videos_by_cross(metadf)

