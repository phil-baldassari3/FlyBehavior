#!/usr/bin/env python

"""
Program that recursively iterates through a given directory and finds filenames that
match a given search term (exact matches). It generates a .sh script to move these files
to a given directory and outputs this script to stdout so you can redirect it to a file.
This script can then be used to move all files to this directory.

Usage:
./make_mover_script.py <search term> <directory to search> <directory to move to> > script.sh

Example output line:
mv -n <path to file with search match> <directory to move to>
"""

import os
import sys
from collections.abc import Iterator
from typing import TextIO


def _list_files_to_move(search_dir: str, search_str: str) -> Iterator[str]:
    """
    Helper function finds every file in a given directory that contains a given string
    and returns an iterator of these files' paths. This function also searches for files 
    through subdirectories in the search directory.

    :param search_dir: absolute path of the directory you want to search for files in
    :param search_str: string contained in filenames you want to search for

    :returns: iterator of paths for each file in the directory matching the search
    """

    #walk through directory
    for root, dir, files in os.walk(search_dir):
        #iterate through files
        for f in files:
            #search for filenames containing search string
            if search_str in f:
                found_path = os.path.join(root, f)
                yield found_path


def _make_mv_command(outconn: TextIO, file_path: str, mv_path: str) -> None:
    """
    Helper function takes in a file path and a path to a directory you want
    to move the file to and writes the following mv command string to an open 
    file connection or stdout:
    mv -n <file_path> <mv_path>

    :param outconn: open file connection (or stdout) to write to
    :param file_path: absolute path of a file you want to write a mv command for
    :param mv_path: path to the directory you want to move file to
    """

    outconn.write("mv -n ")
    outconn.write(file_path)
    outconn.write(" ")
    outconn.write(mv_path)
    outconn.write("\n")


def _write_mover_script(outconn: TextIO, file_paths: Iterator[str], mv_path: str):
    """
    Helper function that writes a bash script to move all found files to another directory.

    :param outconn: open file connection (or stdout) to write to
    :param file_paths: iterator of files you want the output script to move
    :param mv_path: path to the directory you want to move file to
    """

    #create file and write shebang
    outconn.write("#!/usr/bin/env bash\n")

    #write mv command for each file
    for f in file_paths:
        _make_mv_command(outconn, f, mv_path)




def main(search_term: str, search_path: str, trash_path: str) -> None:
    """
    This main function searches for every file in the search_path (and sub directories)
    that contains the search_term and outputs a bash script to stdout that can move each 
    file to a given trash_path directory
    """

    #create trash directory
    os.makedirs(trash_path, exist_ok=True)

    #search for files
    files_to_mv_iter = _list_files_to_move(search_path, search_term)

    #write mover script
    _write_mover_script(sys.stdout, files_to_mv_iter, trash_path)






### RUNNING PROGRAM FROM COMMAND LINE ###

if len(sys.argv[1:]) != 3:
    sys.exit("ERROR: Incorrect arguments passed.\nUSAGE:\n./make_mover_script.py <search term> <directory to search> <directory to move to> > script.sh")

main(sys.argv[1], sys.argv[2], sys.argv[3])


