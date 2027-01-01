#!/bin/bash
export PATH=/home/user/ll314/bin:$HOME/.nix-profile/bin:$PATH LD_LIBRARY_PATH=$(cat /home/user/.ll_ldpath2) PDK_ROOT=/home/user/pdk_dl/x/share/pdk PYTHONPATH=/home/user/ll314/lib/python3.14/site-packages
cd /home/user/w; exec /home/user/ll314/bin/python one3.py "$@" > runs/$1.log 2>&1
