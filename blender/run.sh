#!/bin/bash
# usage: run.sh script.py args...   (uses the project-local Blender profile)
export BLENDER_USER_RESOURCES="D:/MyEdits/new-york-trip/blender/userdir"
s=$1; shift
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python-exit-code 1 -P "$s" -- "$@" 2>&1 | grep -vE "INFO|Creating relevant|Fra:|^\s*$|Saved:|HIPEW"
