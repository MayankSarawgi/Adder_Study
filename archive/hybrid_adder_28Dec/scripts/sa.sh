#!/bin/bash
# line: start T secs seed out top temp
xargs -P4 -L1 ./opt/pfx sa < $1 >> sa.log
