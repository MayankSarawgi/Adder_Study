#!/bin/bash
cd /home/user/w; until [ $(ls runs | wc -l) -lt 2 ]; do sleep 2; done; exec xargs -a qE -P4 -L1 ./one.sh
