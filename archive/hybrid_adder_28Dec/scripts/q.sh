#!/bin/bash
# q.sh <queuefile> [jobs]; line: tag top file T DELAY_0 util [stop|full]
# recipe chosen by env R: 1 = as in the 25 Dec study, 2 = optimise at the slow corner
xargs -P${2:-4} -L1 bash -c './go2.sh $0 $1 $2 $3 "${4/_/ }" $5 ${6/full/}' < $1
