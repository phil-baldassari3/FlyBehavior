#!/usr/bin/python3

"""Usage:

./record_copulation_assay.py <lens position> <path/to/save/directory>
"""

import sys
import pirecord


def main():

    #parsing command line arguments
    if len(sys.argv) < 3:
        print("Usage: ./record_copulation_assay.py <lens position> <path/to/save/directory>")
        sys.exit(1)
    lens_pos = float(sys.argv[1])
    savepath = str(sys.argv[2])

    #run recordings and processing
    pirecord.record_and_process_videos(savepath, lens_pos)



if __name__ == "__main__":
    main()





