From an Upwork Job Request:

Create a script/app to:
1. Search a specified folder on an external drive to group all the files in that folder, including all its sub-folders, by their file extension.  
2. Move all the found files into newly created folders whose name will be the file extension preceded by the text "dot", a space, then the file extension name.  For example, all found excel spreadsheets would be in a folder named "dot xlsx".  
3. Please append a number (1, 2, 3, ..." at the end of a file name if there are duplicate found files with identical names so they can be put into the same folder.
4. If a file does not have an extension then it would be moved into a folder named "Miscellaneous".  
5. All resulting empty folders would be moved to a folder named "Empty Folders".


This script is writen in Python.
The operating system requirement was not defined by the user, but they suggested the need for MacOS scripting, so it has been developed to run on Windows and Linux systems with python, handled in section PLATFORM HANDLING.
MacOS support is included in the functions, but I am not able to test MacOS functionality, so I can no verify it.

NOTE: In order to mount remote file systems this script needs to be run as 'sudo' or administrator.


This script does not strictly 'move' files, but copies them, preserving metadata, to a new location defined as a seperate network drive location for data preservation purposes. The copy destination should not be nested in the original source file directory.
After running and verify the efficacy of the file copy/consolidation the user should manually delete the original source directory and files if that is their wish.


This script mounts network drives in MOUNT FUNCTIONS to two defined network drive locations: INPUT and OUTPUT as defined in the CONFIGURATION section.
INPUT_SHARE is the path to the network location and file directory share of the original files to be copied.
INPUT_MOUNT is the LETTER drive in Windows or the /mnt/FOLDER location mount point in Linux systems.
OUTPUT_SHARE is the path to the network location and file directory share target destination where the target files are intended to reside.
OUTPUT_SHARE is the LETTER drive in Windows or the /mnt/FOLDER location mount point in Linux systems.

If using Windows, the network password/share will be the user's credentials which should not be necessary.
If using a password restricted network share on Linux, the username/credentials should be supplied for authentication.

In FILE PROCESSING there are functions for directory walking, defining extensions (and thus file folder names as per request), identifying the unique path of each file as to enable dupicate files to be named with a numeric 'file(NUMBER).extension' format according to the desired naming convention.

This script does not do #5: More clarification would be needed as to if the folder "Empty Folders" is a NEW folder at the target destination such as the extension folders, or if the objective is to 'clean up' the original location.


This code was written in part with AI tools. This code has been code reviewed, verified, tested, and evaluated as functional on Windows and Linux systems by me personally.
